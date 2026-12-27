#!/usr/bin/env python3
"""Audit a Krea 2 LoRA dataset before pre-caching and training.

Supports:
- --mode t2i  (single images dir with paired .txt captions or --captions-dir)
- --mode edit (paired targets/, control_1/, optional control_2/ with identical stems)

Checks:
- Readability, RGB/sRGB mode, EXIF/ICC metadata presence
- Dimensions divisible by 16 px (Qwen-Image VAE f8 x patch_size 2)
- DaSiWa TrainFlow >= 2048 px pre-flight edge limit
- Low-resolution warnings and extreme aspect ratios
- Exact byte duplicates (SHA-256) and perceptual near-duplicates (64-bit dHash)
- Missing captions, orphaned .txt files, edit stem mismatches
- Markdown code fences inside .txt, invalid raw JSON, Booru-tag soup heuristic,
  legacy quality buzzwords, trigger consistency & placement
- Token budget: exact via transformers AutoTokenizer if --tokenizer-path is given,
  otherwise conservative estimate vs 500 safe cap and 512 hard limit
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    print(
        "ERROR: Pillow is required. Install with: pip install Pillow",
        file=sys.stderr,
    )
    sys.exit(2)

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}

QUALITY_BUZZWORDS = {
    "masterpiece",
    "best quality",
    "absurdres",
    "highres",
    "ultra detailed",
    "ultra-detailed",
    "highly detailed",
    "8k",
    "4k",
    "photorealistic",
    "hyperrealistic",
    "score_9",
    "score_8_up",
    "score_7_up",
    "source_anime",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def dhash64(img: Image.Image) -> int:
    gray = img.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
    pixels = list(gray.getdata())
    bits = 0
    for row in range(8):
        offset = row * 9
        for col in range(8):
            bits = (bits << 1) | (1 if pixels[offset + col] > pixels[offset + col + 1] else 0)
    return bits


def hamming_distance(a: int, b: int) -> int:
    return (a ^ b).bit_count()


def load_tokenizer(tokenizer_path: str | None):
    if not tokenizer_path:
        return None
    try:
        from transformers import AutoTokenizer  # type: ignore

        return AutoTokenizer.from_pretrained(tokenizer_path, trust_remote_code=False)
    except Exception as exc:
        print(
            f"WARN: Could not load tokenizer '{tokenizer_path}' ({exc}); using conservative estimate.",
            file=sys.stderr,
        )
        return None


def count_tokens(text: str, tokenizer) -> tuple[int, str]:
    if not text.strip():
        return 0, "exact" if tokenizer is not None else "estimated"
    if tokenizer is not None:
        ids = tokenizer.encode(text, add_special_tokens=False)
        return len(ids), "exact"
    words = len(text.split())
    chars = len(text)
    # Conservative heuristic covering punctuation, underscores, quotes, and JSON overhead
    est = math.ceil(max(words * 1.35, chars / 3.5))
    return est, "estimated"


def is_booru_like(text: str) -> tuple[bool, float]:
    stripped = text.strip()
    if not stripped or stripped.startswith("{"):
        return False, 0.0
    parts = [p.strip() for p in stripped.split(",") if p.strip()]
    if len(parts) < 5:
        return False, 0.0
    short_parts = sum(1 for p in parts if len(p.split()) <= 3)
    underscores = len(re.findall(r"\b[a-z0-9]+_[a-z0-9_]+\b", stripped))
    sentences = len(re.findall(r"[.!?](\s|$)", stripped))
    ratio = short_parts / len(parts)
    looks_like_tags = (ratio >= 0.78 and sentences <= 1) or (
        ratio >= 0.65 and underscores >= 4 and sentences <= 1
    )
    return looks_like_tags, round(ratio, 2)


def find_buzzwords(text: str) -> list[str]:
    lower = text.lower()
    hits = []
    for kw in sorted(QUALITY_BUZZWORDS):
        if re.search(rf"(?<!\w){re.escape(kw)}(?!\w)", lower):
            hits.append(kw)
    return hits


def inspect_image(
    path: Path,
    multiple: int,
    max_edge_warn: int,
    min_edge_warn: int,
    max_aspect: float,
) -> tuple[list[dict], dict | None]:
    issues: list[dict] = []
    try:
        with Image.open(path) as img:
            w, h = img.size
            mode = img.mode
            had_exif = bool(img.getexif())
            had_icc = bool(img.info.get("icc_profile"))
            phash = dhash64(img)
    except Exception as exc:
        issues.append(
            {
                "severity": "ERROR",
                "code": "unreadable_image",
                "file": str(path),
                "message": f"Cannot decode image: {exc}",
            }
        )
        return issues, None

    if mode != "RGB":
        issues.append(
            {
                "severity": "WARN",
                "code": "non_rgb_mode",
                "file": str(path),
                "message": f"Image mode is {mode}; convert to sRGB RGB.",
            }
        )
    if had_exif or had_icc:
        issues.append(
            {
                "severity": "WARN",
                "code": "residual_metadata",
                "file": str(path),
                "message": f"Metadata present (EXIF={had_exif}, ICC={had_icc}); strip before training.",
            }
        )
    if w % multiple != 0 or h % multiple != 0:
        issues.append(
            {
                "severity": "ERROR",
                "code": "not_multiple_of_16",
                "file": str(path),
                "message": f"Size {w}x{h} is not divisible by {multiple}px.",
            }
        )
    if max(w, h) >= max_edge_warn:
        issues.append(
            {
                "severity": "WARN",
                "code": "exceeds_dasiwa_2048",
                "file": str(path),
                "message": f"Size {w}x{h} >= {max_edge_warn}px (DaSiWa TrainFlow pre-flight rejects >=2048px).",
            }
        )
    if min(w, h) < min_edge_warn:
        issues.append(
            {
                "severity": "WARN",
                "code": "low_resolution",
                "file": str(path),
                "message": f"Size {w}x{h} has short edge < {min_edge_warn}px.",
            }
        )
    aspect = max(w, h) / max(1, min(w, h))
    if aspect > max_aspect:
        issues.append(
            {
                "severity": "WARN",
                "code": "extreme_aspect_ratio",
                "file": str(path),
                "message": f"Aspect ratio {aspect:.2f}:1 exceeds {max_aspect:.2f}:1.",
            }
        )

    meta = {
        "file": str(path),
        "stem": path.stem,
        "width": w,
        "height": h,
        "mp": round((w * h) / 1_000_000.0, 3),
        "mode": mode,
        "sha256": sha256_file(path),
        "dhash": phash,
    }
    return issues, meta


def inspect_caption(
    txt_path: Path,
    trigger: str | None,
    tokenizer,
    safe_token_cap: int,
    hard_token_cap: int,
    lora_type: str,
) -> tuple[list[dict], dict]:
    issues: list[dict] = []
    text = txt_path.read_text(encoding="utf-8", errors="replace")
    stripped = text.strip()

    if not stripped:
        issues.append(
            {
                "severity": "ERROR",
                "code": "empty_caption",
                "file": str(txt_path),
                "message": "Caption file is empty.",
            }
        )
        return issues, {"file": str(txt_path), "tokens": 0, "bucket": "empty"}

    if "```" in stripped:
        issues.append(
            {
                "severity": "ERROR",
                "code": "markdown_fence_in_caption",
                "file": str(txt_path),
                "message": "Remove Markdown code fences from .txt caption.",
            }
        )

    is_json = False
    if stripped.startswith("{") or stripped.startswith("["):
        try:
            json.loads(stripped)
            is_json = True
            issues.append(
                {
                    "severity": "INFO",
                    "code": "json_caption",
                    "file": str(txt_path),
                    "message": "Valid raw JSON detected. Note Qwen3-VL parses JSON as plain text (no native bbox control).",
                }
            )
        except json.JSONDecodeError as exc:
            issues.append(
                {
                    "severity": "ERROR",
                    "code": "invalid_json_caption",
                    "file": str(txt_path),
                    "message": f"Caption starts with JSON delimiter but failed to parse: {exc}",
                }
            )

    tokens, token_mode = count_tokens(stripped, tokenizer)
    if tokens > hard_token_cap:
        issues.append(
            {
                "severity": "ERROR",
                "code": "exceeds_512_tokens",
                "file": str(txt_path),
                "message": f"Caption length {tokens} ({token_mode}) exceeds hard {hard_token_cap}-token limit.",
            }
        )
    elif tokens > safe_token_cap:
        issues.append(
            {
                "severity": "ERROR",
                "code": "exceeds_safe_token_cap",
                "file": str(txt_path),
                "message": f"Caption length {tokens} ({token_mode}) exceeds conservative {safe_token_cap}-token cap.",
            }
        )
    elif tokens > 350:
        issues.append(
            {
                "severity": "WARN",
                "code": "long_caption",
                "file": str(txt_path),
                "message": f"Caption length {tokens} ({token_mode}) > 350 tokens; keep core details at start.",
            }
        )

    if tokens < 40:
        bucket = "short_lt40"
    elif tokens <= 180:
        bucket = "medium_40_180"
    elif tokens <= 350:
        bucket = "detailed_181_350"
    elif tokens <= safe_token_cap:
        bucket = "very_long_351_500"
    else:
        bucket = "over_cap"

    if trigger:
        if trigger not in stripped:
            issues.append(
                {
                    "severity": "WARN",
                    "code": "missing_trigger",
                    "file": str(txt_path),
                    "message": f"Trigger token '{trigger}' not found in caption (local trainers require it in every .txt).",
                }
            )
        else:
            pos = stripped.find(trigger)
            if pos > 120:
                issues.append(
                    {
                        "severity": "WARN",
                        "code": "late_trigger",
                        "file": str(txt_path),
                        "message": f"Trigger token '{trigger}' appears late (char {pos}); move it near the beginning.",
                    }
                )

    if not is_json:
        booru_flag, short_ratio = is_booru_like(stripped)
        if booru_flag:
            issues.append(
                {
                    "severity": "WARN",
                    "code": "booru_tag_style",
                    "file": str(txt_path),
                    "message": f"Caption looks like Booru tag soup (short-clause ratio {short_ratio}); rewrite as natural prose.",
                }
            )

    buzz = find_buzzwords(stripped)
    if buzz:
        issues.append(
            {
                "severity": "WARN",
                "code": "quality_buzzwords",
                "file": str(txt_path),
                "message": f"Legacy quality tags found: {', '.join(buzz)}. Remove filler tags.",
            }
        )

    if lora_type == "edit":
        lower = stripped.lower()
        if not any(k in lower for k in ("preserve", "keep", "unchanged", "maintain", "same ")):
            issues.append(
                {
                    "severity": "WARN",
                    "code": "edit_missing_preservation_clause",
                    "file": str(txt_path),
                    "message": "Edit caption lacks explicit preservation language (e.g. 'preserve face, pose, lighting, background unchanged').",
                }
            )

    stats = {
        "file": str(txt_path),
        "tokens": tokens,
        "token_mode": token_mode,
        "bucket": bucket,
        "is_json": is_json,
    }
    return issues, stats


def check_duplicates(metas: list[dict], near_dup_hamming: int) -> list[dict]:
    issues: list[dict] = []
    seen_sha: dict[str, str] = {}
    for m in metas:
        sha = m["sha256"]
        if sha in seen_sha:
            issues.append(
                {
                    "severity": "ERROR",
                    "code": "exact_duplicate_image",
                    "file": m["file"],
                    "message": f"Exact byte duplicate of {seen_sha[sha]}.",
                }
            )
        else:
            seen_sha[sha] = m["file"]

    for i in range(len(metas)):
        for j in range(i + 1, len(metas)):
            if metas[i]["sha256"] == metas[j]["sha256"]:
                continue
            dist = hamming_distance(metas[i]["dhash"], metas[j]["dhash"])
            if dist <= near_dup_hamming:
                issues.append(
                    {
                        "severity": "WARN",
                        "code": "near_duplicate_image",
                        "file": metas[j]["file"],
                        "message": f"Possible near-duplicate of {metas[i]['file']} (dHash distance {dist}).",
                    }
                )
    return issues


def list_images_by_stem(directory: Path) -> dict[str, Path]:
    mapping: dict[str, Path] = {}
    for p in sorted(directory.iterdir()):
        if p.is_file() and p.suffix.lower() in IMAGE_EXTS:
            mapping[p.stem] = p
    return mapping


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Audit a Krea 2 LoRA dataset before pre-caching.")
    p.add_argument("--mode", choices=("t2i", "edit"), default="t2i")
    p.add_argument("--images-dir", type=Path, help="Image folder (t2i mode).")
    p.add_argument(
        "--captions-dir",
        type=Path,
        default=None,
        help="Optional separate captions folder (defaults to images-dir / targets-dir).",
    )
    p.add_argument("--targets-dir", type=Path, help="targets/ folder (edit mode).")
    p.add_argument("--control1-dir", type=Path, help="control_1/ folder (edit mode).")
    p.add_argument(
        "--control2-dir", type=Path, default=None, help="Optional control_2/ folder (edit mode)."
    )
    p.add_argument(
        "--lora-type",
        choices=("character", "style", "pose", "edit"),
        default="character",
    )
    p.add_argument("--trigger", default=None, help="Expected trigger token in every .txt file.")
    p.add_argument(
        "--tokenizer-path",
        default=None,
        help="Optional local Hugging Face path to Qwen3-VL-4B-Instruct for exact token counts.",
    )
    p.add_argument("--multiple", type=int, default=16)
    p.add_argument("--safe-token-cap", type=int, default=500)
    p.add_argument("--hard-token-cap", type=int, default=512)
    p.add_argument("--max-edge-warn", type=int, default=2048)
    p.add_argument("--min-edge-warn", type=int, default=512)
    p.add_argument("--max-aspect", type=float, default=2.5)
    p.add_argument("--near-dup-hamming", type=int, default=4)
    p.add_argument("--format", choices=("json", "text"), default="json")
    p.add_argument("--no-fail", action="store_true", help="Exit 0 even when ERRORs are found.")
    return p


def main() -> int:
    args = build_parser().parse_args()
    issues: list[dict] = []
    metas: list[dict] = []
    caption_stats: list[dict] = []
    tokenizer = load_tokenizer(args.tokenizer_path)

    lora_type = "edit" if args.mode == "edit" else args.lora_type

    if args.mode == "t2i":
        if not args.images_dir or not args.images_dir.is_dir():
            print("ERROR: --images-dir is required and must exist for t2i mode.", file=sys.stderr)
            return 2
        primary_dir = args.images_dir
        cap_dir = args.captions_dir or primary_dir
        imgs = list_images_by_stem(primary_dir)
        txts = {
            p.stem: p
            for p in sorted(cap_dir.iterdir())
            if p.is_file() and p.suffix.lower() == ".txt"
        }

        if not imgs:
            print(f"ERROR: No images found in {primary_dir}", file=sys.stderr)
            return 2

        count = len(imgs)
        if lora_type in ("character", "style") and count < 15:
            issues.append(
                {
                    "severity": "WARN",
                    "code": "small_dataset",
                    "file": str(primary_dir),
                    "message": f"Only {count} images found; typical Krea 2 minimum is ~15 strong images.",
                }
            )
        elif lora_type == "style" and count > 50:
            issues.append(
                {
                    "severity": "INFO",
                    "code": "large_style_dataset",
                    "file": str(primary_dir),
                    "message": f"{count} images found; style LoRAs often hit diminishing returns past 50+.",
                }
            )

        for stem, img_path in imgs.items():
            img_issues, meta = inspect_image(
                img_path, args.multiple, args.max_edge_warn, args.min_edge_warn, args.max_aspect
            )
            issues.extend(img_issues)
            if meta:
                metas.append(meta)

            txt_path = txts.get(stem)
            if not txt_path:
                issues.append(
                    {
                        "severity": "ERROR",
                        "code": "missing_caption",
                        "file": str(img_path),
                        "message": f"No matching {stem}.txt caption found in {cap_dir}.",
                    }
                )
            else:
                cap_issues, cstat = inspect_caption(
                    txt_path,
                    args.trigger,
                    tokenizer,
                    args.safe_token_cap,
                    args.hard_token_cap,
                    lora_type,
                )
                issues.extend(cap_issues)
                caption_stats.append(cstat)

        for stem, txt_path in txts.items():
            if stem not in imgs:
                issues.append(
                    {
                        "severity": "WARN",
                        "code": "orphan_caption",
                        "file": str(txt_path),
                        "message": f"Caption {txt_path.name} has no matching image.",
                    }
                )

    else:
        # edit mode
        if not args.targets_dir or not args.targets_dir.is_dir():
            print("ERROR: --targets-dir is required and must exist for edit mode.", file=sys.stderr)
            return 2
        if not args.control1_dir or not args.control1_dir.is_dir():
            print("ERROR: --control1-dir is required and must exist for edit mode.", file=sys.stderr)
            return 2
        if args.control2_dir and not args.control2_dir.is_dir():
            print(f"ERROR: --control2-dir does not exist: {args.control2_dir}", file=sys.stderr)
            return 2

        targets = list_images_by_stem(args.targets_dir)
        ctrl1 = list_images_by_stem(args.control1_dir)
        ctrl2 = list_images_by_stem(args.control2_dir) if args.control2_dir else None
        cap_dir = args.captions_dir or args.targets_dir
        txts = {
            p.stem: p
            for p in sorted(cap_dir.iterdir())
            if p.is_file() and p.suffix.lower() == ".txt"
        }

        if not targets:
            print(f"ERROR: No target images found in {args.targets_dir}", file=sys.stderr)
            return 2

        for stem, t_path in targets.items():
            img_issues, meta = inspect_image(
                t_path, args.multiple, args.max_edge_warn, args.min_edge_warn, args.max_aspect
            )
            issues.extend(img_issues)
            if meta:
                metas.append(meta)

            if stem not in ctrl1:
                issues.append(
                    {
                        "severity": "ERROR",
                        "code": "missing_control1",
                        "file": str(t_path),
                        "message": f"No matching '{stem}' image in control_1 ({args.control1_dir}).",
                    }
                )
            else:
                c1_issues, _ = inspect_image(
                    ctrl1[stem],
                    args.multiple,
                    args.max_edge_warn,
                    args.min_edge_warn,
                    args.max_aspect,
                )
                issues.extend(c1_issues)

            if ctrl2 is not None:
                if stem not in ctrl2:
                    issues.append(
                        {
                            "severity": "ERROR",
                            "code": "missing_control2",
                            "file": str(t_path),
                            "message": f"No matching '{stem}' image in control_2 ({args.control2_dir}).",
                        }
                    )
                else:
                    c2_issues, _ = inspect_image(
                        ctrl2[stem],
                        args.multiple,
                        args.max_edge_warn,
                        args.min_edge_warn,
                        args.max_aspect,
                    )
                    issues.extend(c2_issues)

            txt_path = txts.get(stem)
            if not txt_path:
                issues.append(
                    {
                        "severity": "ERROR",
                        "code": "missing_caption",
                        "file": str(t_path),
                        "message": f"No matching {stem}.txt instruction caption found in {cap_dir}.",
                    }
                )
            else:
                cap_issues, cstat = inspect_caption(
                    txt_path,
                    args.trigger,
                    tokenizer,
                    args.safe_token_cap,
                    args.hard_token_cap,
                    "edit",
                )
                issues.extend(cap_issues)
                caption_stats.append(cstat)

        for stem, c_path in ctrl1.items():
            if stem not in targets:
                issues.append(
                    {
                        "severity": "WARN",
                        "code": "orphan_control1",
                        "file": str(c_path),
                        "message": f"control_1 image '{c_path.name}' has no matching target.",
                    }
                )
        if ctrl2 is not None:
            for stem, c_path in ctrl2.items():
                if stem not in targets:
                    issues.append(
                        {
                            "severity": "WARN",
                            "code": "orphan_control2",
                            "file": str(c_path),
                            "message": f"control_2 image '{c_path.name}' has no matching target.",
                        }
                    )

    issues.extend(check_duplicates(metas, args.near_dup_hamming))

    sev_counts = Counter(i["severity"] for i in issues)
    bucket_counts = Counter(c["bucket"] for c in caption_stats)
    token_values = [c["tokens"] for c in caption_stats]

    if lora_type == "character" and len(metas) >= 5:
        mp_list = [m["mp"] for m in metas]
        if max(mp_list) < 0.45:
            issues.append(
                {
                    "severity": "INFO",
                    "code": "below_05mp_character",
                    "file": str(args.images_dir or args.targets_dir),
                    "message": "All images are under 0.45 MP (fine for 512p low-VRAM; 0.5 MP ~704-768px recommended when VRAM permits).",
                }
            )
    if lora_type == "style" and metas:
        under_1mp = sum(1 for m in metas if m["mp"] < 0.95)
        if under_1mp > 0:
            issues.append(
                {
                    "severity": "WARN",
                    "code": "style_below_1mp",
                    "file": str(args.images_dir or args.targets_dir),
                    "message": f"{under_1mp}/{len(metas)} style images are below ~1.0 MP (1024px+ recommended for style LoRAs).",
                }
            )

    report = {
        "mode": args.mode,
        "lora_type": lora_type,
        "token_count_method": "exact" if tokenizer is not None else "estimated",
        "image_count": len(metas),
        "caption_count": len(caption_stats),
        "errors": sev_counts.get("ERROR", 0),
        "warnings": sev_counts.get("WARN", 0),
        "info": sev_counts.get("INFO", 0),
        "token_stats": {
            "min": min(token_values) if token_values else 0,
            "max": max(token_values) if token_values else 0,
            "avg": round(sum(token_values) / len(token_values), 1) if token_values else 0.0,
            "buckets": dict(bucket_counts),
        },
        "issues": issues,
    }

    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        print(f"Krea 2 Dataset Audit ({args.mode} / {lora_type})")
        print(
            f"Images: {report['image_count']} | Captions: {report['caption_count']} | "
            f"Tokens ({report['token_count_method']}): min={report['token_stats']['min']} "
            f"avg={report['token_stats']['avg']} max={report['token_stats']['max']}"
        )
        print(
            f"Errors: {report['errors']} | Warnings: {report['warnings']} | Info: {report['info']}"
        )
        for item in issues:
            print(f"[{item['severity']}] {item['code']} | {item['file']}: {item['message']}")

    print(
        f"Audit complete: {report['errors']} errors, {report['warnings']} warnings, {report['info']} info.",
        file=sys.stderr,
    )
    if report["errors"] > 0 and not args.no_fail:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

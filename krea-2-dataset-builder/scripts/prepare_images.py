#!/usr/bin/env python3
"""Normalize images for Krea 2 LoRA datasets.

Operations:
- Applies EXIF orientation before stripping metadata
- Converts to sRGB (ICC-aware when possible) and strips EXIF/ICC/XMP/PNG info
- Never upscales low-resolution sources
- Preserves natural aspect ratio (resize-snap) or optional center-crop
- Snaps output width and height to multiples of 16 px (f8 VAE x patch_size 2)
- Optional max-edge cap (e.g. 2032 for DaSiWa TrainFlow's <2048 px check)
- Optional sequential renaming (0001.png, ...) and matching .txt caption copy
"""

from __future__ import annotations

import argparse
import io
import json
import math
import shutil
import sys
from pathlib import Path

try:
    from PIL import Image, ImageCms, ImageOps
except ImportError:
    print(
        "ERROR: Pillow is required. Install with: pip install Pillow",
        file=sys.stderr,
    )
    sys.exit(2)

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}


def parse_hex_color(value: str) -> tuple[int, int, int]:
    cleaned = value.lstrip("#")
    if len(cleaned) != 6:
        raise ValueError(f"Expected 6-digit hex color, got '{value}'")
    return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))


def floor_multiple(value: float, multiple: int) -> int:
    snapped = int(math.floor(value / multiple)) * multiple
    return max(multiple, snapped)


def compute_target_size(
    width: int,
    height: int,
    target_mp: float | None,
    max_edge: int | None,
    multiple: int,
) -> tuple[int, int]:
    scale = 1.0
    if target_mp is not None and target_mp > 0:
        target_pixels = target_mp * 1_000_000.0
        current_pixels = float(width * height)
        if current_pixels > target_pixels:
            scale = min(scale, math.sqrt(target_pixels / current_pixels))

    if max_edge is not None and max_edge > 0:
        longest = max(width, height)
        if longest * scale > max_edge:
            scale = min(scale, max_edge / float(longest))

    # Never upscale
    scale = min(1.0, scale)

    new_w = floor_multiple(width * scale, multiple)
    new_h = floor_multiple(height * scale, multiple)

    # Guarantee snapped dims do not exceed original dims (avoid accidental upscale)
    if new_w > width:
        new_w = floor_multiple(width, multiple)
    if new_h > height:
        new_h = floor_multiple(height, multiple)

    # Handle ultra-tiny edge cases
    new_w = min(new_w, max(multiple, width))
    new_h = min(new_h, max(multiple, height))
    return new_w, new_h


def convert_to_srgb(img: Image.Image, alpha_bg: tuple[int, int, int]) -> Image.Image:
    icc = img.info.get("icc_profile")

    # Composite transparency cleanly onto solid background
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        bg = Image.new("RGB", rgba.size, alpha_bg)
        bg.paste(rgba, mask=rgba.split()[3])
        return bg

    if icc:
        try:
            src_profile = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            dst_profile = ImageCms.createProfile("sRGB")
            mode_for_cms = img.mode if img.mode in ("RGB", "CMYK", "L") else "RGB"
            work = img if img.mode == mode_for_cms else img.convert(mode_for_cms)
            converted = ImageCms.profileToProfile(
                work,
                src_profile,
                dst_profile,
                outputMode="RGB",
            )
            if converted is not None:
                return converted
        except Exception as exc:
            print(
                f"WARN: ICC-to-sRGB conversion fell back to direct RGB ({exc})",
                file=sys.stderr,
            )

    if img.mode != "RGB":
        return img.convert("RGB")
    return img


def strip_metadata_copy(img: Image.Image) -> Image.Image:
    clean = Image.new("RGB", img.size)
    clean.paste(img)
    return clean


def process_one(
    src: Path,
    dst: Path,
    target_mp: float | None,
    max_edge: int | None,
    multiple: int,
    mode: str,
    alpha_bg: tuple[int, int, int],
    fmt: str,
    quality: int,
    dry_run: bool,
) -> dict:
    with Image.open(src) as raw:
        raw_format = raw.format
        raw_mode = raw.mode
        had_exif = bool(raw.getexif())
        had_icc = bool(raw.info.get("icc_profile"))

        # Apply EXIF orientation before stripping metadata
        oriented = ImageOps.exif_transpose(raw)
        orig_w, orig_h = oriented.size

        if orig_w < multiple or orig_h < multiple:
            return {
                "source": str(src),
                "status": "skipped_too_small",
                "orig_size": [orig_w, orig_h],
                "error": f"Image smaller than multiple {multiple}px",
            }

        target_w, target_h = compute_target_size(
            orig_w, orig_h, target_mp, max_edge, multiple
        )

        # Preserve aspect ratio during resize
        if mode == "center-crop":
            rgb = convert_to_srgb(oriented, alpha_bg)
            resized = ImageOps.fit(
                rgb,
                (target_w, target_h),
                method=Image.Resampling.LANCZOS,
                centering=(0.5, 0.5),
            )
        else:
            # resize-snap: resize cleanly to aspect-preserving snapped box
            rgb = convert_to_srgb(oriented, alpha_bg)
            if (target_w, target_h) != (orig_w, orig_h):
                resized = rgb.resize((target_w, target_h), Image.Resampling.LANCZOS)
            else:
                resized = rgb

        clean = strip_metadata_copy(resized)

        if not dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            save_kwargs = {}
            if fmt == "png":
                save_kwargs["optimize"] = True
            elif fmt == "jpg":
                save_kwargs["quality"] = quality
                save_kwargs["subsampling"] = 0
            elif fmt == "webp":
                save_kwargs["quality"] = quality
                save_kwargs["method"] = 6
            pil_fmt = "JPEG" if fmt == "jpg" else fmt.upper()
            clean.save(dst, format=pil_fmt, **save_kwargs)

        return {
            "source": str(src),
            "output": str(dst),
            "status": "planned" if dry_run else "ok",
            "raw_format": raw_format,
            "raw_mode": raw_mode,
            "had_exif": had_exif,
            "had_icc": had_icc,
            "orig_size": [orig_w, orig_h],
            "out_size": [target_w, target_h],
            "out_mp": round((target_w * target_h) / 1_000_000.0, 3),
            "aspect_orig": round(orig_w / orig_h, 3),
            "aspect_out": round(target_w / target_h, 3),
            "downscaled": (target_w * target_h) < (orig_w * orig_h),
        }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Normalize images for Krea 2 LoRA datasets (sRGB, no EXIF, no upscale, /16 snap)."
    )
    p.add_argument("--input-dir", required=True, type=Path, help="Source image folder.")
    p.add_argument("--output-dir", required=True, type=Path, help="Destination folder.")
    p.add_argument(
        "--target-mp",
        type=float,
        default=None,
        help="Optional target megapixel cap (e.g. 0.5 for ~704px character, 1.0 for ~1024px style). Downscales only.",
    )
    p.add_argument(
        "--max-edge",
        type=int,
        default=2032,
        help="Maximum long edge in pixels (default 2032 keeps images <2048px for DaSiWa TrainFlow). Use 0 to disable.",
    )
    p.add_argument(
        "--multiple",
        type=int,
        default=16,
        help="Dimension snap multiple (default 16 for Qwen-Image VAE f8 x patch_size 2).",
    )
    p.add_argument(
        "--mode",
        choices=("resize-snap", "center-crop"),
        default="resize-snap",
        help="resize-snap preserves full composition; center-crop trims edges to match snapped aspect.",
    )
    p.add_argument(
        "--format",
        choices=("png", "jpg", "webp"),
        default="png",
        help="Output image format (default png).",
    )
    p.add_argument(
        "--quality",
        type=int,
        default=95,
        help="Quality for jpg/webp outputs (default 95).",
    )
    p.add_argument(
        "--alpha-bg",
        default="#FFFFFF",
        help="Hex background color used when flattening RGBA/transparency (default #FFFFFF).",
    )
    p.add_argument(
        "--rename-sequential",
        action="store_true",
        help="Rename outputs sequentially (0001.png, 0002.png, ...).",
    )
    p.add_argument(
        "--pad-digits",
        type=int,
        default=4,
        help="Zero-padding width for --rename-sequential (default 4).",
    )
    p.add_argument(
        "--copy-captions",
        action="store_true",
        help="Copy matching .txt captions alongside normalized images (renaming if needed).",
    )
    p.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing files in output-dir.",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Plan changes and output JSON without writing files.",
    )
    return p


def main() -> int:
    args = build_parser().parse_args()
    input_dir: Path = args.input_dir
    output_dir: Path = args.output_dir

    if not input_dir.is_dir():
        print(f"ERROR: input-dir does not exist: {input_dir}", file=sys.stderr)
        return 1

    if args.multiple <= 0:
        print("ERROR: --multiple must be positive", file=sys.stderr)
        return 1

    max_edge = args.max_edge if args.max_edge and args.max_edge > 0 else None
    alpha_bg = parse_hex_color(args.alpha_bg)

    sources = sorted(
        p for p in input_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS
    )
    if not sources:
        print(f"ERROR: No images found in {input_dir}", file=sys.stderr)
        return 1

    results = []
    captions_copied = 0
    errors = 0

    for idx, src in enumerate(sources, start=1):
        stem = f"{idx:0{args.pad_digits}d}" if args.rename_sequential else src.stem
        dst = output_dir / f"{stem}.{args.format}"

        if dst.exists() and not args.overwrite and not args.dry_run:
            results.append(
                {
                    "source": str(src),
                    "output": str(dst),
                    "status": "skipped_exists",
                }
            )
            continue

        try:
            info = process_one(
                src=src,
                dst=dst,
                target_mp=args.target_mp,
                max_edge=max_edge,
                multiple=args.multiple,
                mode=args.mode,
                alpha_bg=alpha_bg,
                fmt=args.format,
                quality=args.quality,
                dry_run=args.dry_run,
            )
            if info["status"] == "skipped_too_small":
                errors += 1

            if args.copy_captions and info["status"] in ("ok", "planned"):
                src_txt = src.with_suffix(".txt")
                if src_txt.is_file():
                    dst_txt = output_dir / f"{stem}.txt"
                    if not args.dry_run:
                        shutil.copyfile(src_txt, dst_txt)
                    info["caption_copied"] = str(dst_txt)
                    captions_copied += 1
                else:
                    info["caption_copied"] = None
            results.append(info)
        except Exception as exc:
            errors += 1
            results.append({"source": str(src), "status": "error", "error": str(exc)})
            print(f"ERROR processing {src.name}: {exc}", file=sys.stderr)

    summary = {
        "input_dir": str(input_dir),
        "output_dir": str(output_dir),
        "dry_run": args.dry_run,
        "total_images": len(sources),
        "processed": sum(1 for r in results if r["status"] in ("ok", "planned")),
        "captions_copied": captions_copied,
        "errors": errors,
        "items": results,
    }
    print(
        f"Done: {summary['processed']}/{summary['total_images']} images, "
        f"{captions_copied} captions copied, {errors} errors.",
        file=sys.stderr,
    )
    print(json.dumps(summary, indent=2))
    return 1 if errors > 0 else 0


if __name__ == "__main__":
    sys.exit(main())

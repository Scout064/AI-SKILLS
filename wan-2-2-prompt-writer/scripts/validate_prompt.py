#!/usr/bin/env python3
"""Validate Wan 2.2 prompts and optional runtime settings.

Zero external dependencies (Python 3 stdlib only). Designed for local CLI use
and agent workflows (--json flag).
"""

import argparse
import json
import math
import re
import sys
from typing import Dict, List, Tuple


AUDIO_PATTERNS = [
    r"\bmusic\b",
    r"\bsoundtrack\b",
    r"\bsound effects?\b",
    r"\bsfx\b",
    r"\baudio\b",
    r"\bvoiceover\b",
    r"\bnarrat(?:or|ion)\b",
    r"\bdialogue\b",
    r"\bwhisper(?:s|ing|ed)?\b",
    r"\bshouts?\b",
    r"\bscream(?:s|ing)?\b",
    r"\bambient sound\b",
    r"\bfootsteps echo\b",
    r"\bspeaks? to\b",
    r"\bsays\b\s*[:,\"]",
    r"\blaugh(?:s|ing)? loudly\b",
]

LEGACY_SD_PATTERNS = [
    (r"\bBREAK\b", "Legacy A1111/Forge 'BREAK' keyword has no effect on UMT5-XXL."),
    (r"\b[a-z0-9]+_[a-z0-9_]+\b", "Underscore-joined Booru-style tag detected; use natural prose."),
    (r"\b(?:masterpiece|best quality|worst quality|ultra hd|8k|4k|highly detailed|trending on artstation)\b",
     "Legacy SD quality spam detected; replace with concrete lighting/texture cues."),
    (r"\*\*.+?\*\*", "Markdown bold emphasis (**word**) is undocumented in native Wan pipelines."),
    (r"\([a-zA-Z0-9\s,\'-]+:\s*(?:1\.[3-9]|[2-9]\.\d+)\)",
     "Heavy prompt weighting (>1.2) distorts T5 embeddings; lower or rewrite in plain prose."),
]

BUZZWORD_PATTERNS = [
    r"\bcinematic\b",
    r"\bbeautiful\b",
    r"\bstunning\b",
    r"\bfull of life\b",
    r"\bdynamic movement\b",
    r"\bmoves? naturally\b",
    r"\bnice lighting\b",
    r"\bepic shot\b",
]

CAMERA_MOVE_PATTERNS = {
    "pan": r"\b(?:whip\s+)?pans?\s+(?:left|right|up|down|slowly|across|to)\b|\bwhip\s+pan\b",
    "tilt": r"\btilts?\s+(?:up|down|upward|downward|slowly)\b",
    "dolly_push_pull": r"\b(?:dolly\s+(?:in|out|back|forward)|push(?:es|ing)?\s+in|pull(?:s|ing)?\s+back)\b",
    "zoom": r"\b(?:crash\s+)?zoom(?:s|ing)?\s+(?:in|out)\b",
    "track": r"\b(?:tracking\s+shot|camera\s+tracks|lateral\s+(?:tracking|track))\b",
    "orbit": r"\b(?:orbit(?:s|ing|al)?|slow\s+arc|arcs?\s+around)\b",
    "roll": r"\bcamera\s+roll\b",
    "static": r"\b(?:fixed\s+camera|static\s+camera|locked-?off(?:\s+shot)?|unmoving\s+.{0,15}shot)\b",
}

ANY_CAMERA_HINT = re.compile(
    r"\b(?:camera|fixed|static|locked-?off|pan(?:s|ning)?|tilt(?:s|ing)?|dolly|"
    r"push(?:es|ing)?\s+in|pull(?:s|ing)?\s+back|track(?:s|ing)?|orbit(?:s|ing|al)?|"
    r"arc|zoom(?:s|ing)?|roll|close-up|medium\s+shot|wide\s+shot|aerial|drone\s+shot)\b",
    re.IGNORECASE,
)


def count_cjk(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff\u3400-\u4dbf]", text))


def estimate_umt5_tokens(text: str) -> int:
    """Rough conservative upper-bound estimate for UMT5-XXL tokens."""
    if not text.strip():
        return 0
    cjk_chars = count_cjk(text)
    non_cjk = re.sub(r"[\u4e00-\u9fff\u3400-\u4dbf]", " ", text)
    words = re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?", non_cjk)
    punct = re.findall(r"[^\w\s]", non_cjk)
    # ~1.35 tokens per English word, ~1.2 per CJK char, ~0.7 per punctuation, +2 special tokens
    return int(math.ceil(len(words) * 1.35 + cjk_chars * 1.2 + len(punct) * 0.7)) + 2


def count_words(text: str) -> int:
    non_cjk = re.sub(r"[\u4e00-\u9fff\u3400-\u4dbf]", " ", text)
    return len(re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?", non_cjk))


def is_text_on_sign_quote(text: str) -> bool:
    """Allow short signage like: reading "OPEN 24H" or sign says "EXIT"."""
    return bool(re.search(r"\b(?:reading|reads|sign|label|lettering|neon|displaying)\b.{0,20}\"[^\"]{1,24}\"", text, re.IGNORECASE))


def validate(args: argparse.Namespace) -> Tuple[Dict, int]:
    errors: List[str] = []
    warnings: List[str] = []
    info: List[str] = []

    prompt = args.prompt.strip()
    negative = (args.negative or "").strip()

    char_count = len(prompt)
    word_count = count_words(prompt)
    cjk_count = count_cjk(prompt)
    est_tokens = estimate_umt5_tokens(prompt)
    neg_chars = len(negative)
    neg_est_tokens = estimate_umt5_tokens(negative)

    if not prompt:
        errors.append("Positive prompt is empty.")

    # Length checks
    if args.target == "api" and char_count > 800:
        errors.append(f"Positive prompt is {char_count} chars (exceeds 800-char API silent truncation limit).")
    elif char_count > 800:
        warnings.append(f"Positive prompt is {char_count} chars (safe locally, but will silently truncate at 800 chars on Alibaba-style APIs).")

    if est_tokens > 512:
        errors.append(f"Estimated UMT5 token count is ~{est_tokens} (exceeds 512-token silent truncation limit).")
    elif est_tokens > 440:
        warnings.append(f"Estimated UMT5 token count is ~{est_tokens} (close to 512-token hard cap; trim to be safe).")

    if args.mode == "t2v" and cjk_count == 0:
        if word_count < 20:
            warnings.append(f"T2V prompt is very short ({word_count} words); under-specified prompts let the High-Noise expert invent clichés.")
        elif word_count > 160:
            warnings.append(f"T2V prompt is {word_count} words (recommended community sweet spot is ~80-120 words).")
    elif args.mode == "i2v" and cjk_count == 0:
        if word_count >= 100:
            warnings.append(f"I2V prompt is {word_count} words (keep I2V strictly under 100 words; 1-2 motion sentences is ideal).")
        elif word_count < 8:
            warnings.append(f"I2V prompt is very short ({word_count} words); ensure action and camera are explicit.")

    # Negative prompt checks
    if negative:
        if args.cfg is not None and abs(args.cfg - 1.0) < 1e-6:
            warnings.append("CFG is 1.0: ComfyUI skips the negative prompt completely. Use positive locks, NAG (NiftyWanVideoNAG), or Asymmetric CFG (3.5/1.0).")
        if args.target == "api" and neg_chars > 500:
            errors.append(f"Negative prompt is {neg_chars} chars (exceeds 500-char API silent truncation limit).")
        elif neg_chars > 500:
            warnings.append(f"Negative prompt is {neg_chars} chars (exceeds 500-char API cap; fine locally up to 512 tokens).")
        if neg_est_tokens > 512:
            errors.append(f"Negative prompt est. tokens ~{neg_est_tokens} (exceeds 512-token hard cap).")
    elif args.cfg is not None and args.cfg > 1.0:
        info.append("No negative prompt supplied with CFG > 1.0; consider adding the 137-char Chinese default or 4-8 English artifact nouns.")

    # Audio / dialogue leak checks
    audio_hits = []
    for pat in AUDIO_PATTERNS:
        m = re.search(pat, prompt, re.IGNORECASE)
        if m:
            audio_hits.append(m.group(0))
    if audio_hits and args.mode != "s2v":
        warnings.append(f"Audio/dialogue cues detected ({', '.join(sorted(set(audio_hits)))}). Open-weights Wan 2.2 base models are silent; strip audio text.")

    # Flag suspicious long quoted dialogue
    long_quotes = re.findall(r"\"([^\"]{25,})\"", prompt)
    if long_quotes and not is_text_on_sign_quote(prompt):
        warnings.append("Long quoted string detected; if it represents spoken dialogue, remove it (base models are silent).")

    # Legacy SD patterns
    for pat, msg in LEGACY_SD_PATTERNS:
        if re.search(pat, prompt):
            warnings.append(msg)

    # Buzzwords
    buzz_hits = []
    for pat in BUZZWORD_PATTERNS:
        m = re.search(pat, prompt, re.IGNORECASE)
        if m:
            buzz_hits.append(m.group(0))
    if buzz_hits:
        warnings.append(f"Vague buzzword(s) detected ({', '.join(sorted(set(buzz_hits)))}). Replace with concrete light, angle, and physical motion.")

    # Camera detection & stacking
    if args.mode in ("t2v", "i2v", "flf2v"):
        if not ANY_CAMERA_HINT.search(prompt):
            warnings.append("No explicit camera behavior found; Wan 2.2 may drift or zoom unintentionally. Add 'fixed camera, locked-off shot' or one directional move.")

        active_moves = [
            name for name, pat in CAMERA_MOVE_PATTERNS.items()
            if name != "static" and re.search(pat, prompt, re.IGNORECASE)
        ]
        has_static = bool(re.search(CAMERA_MOVE_PATTERNS["static"], prompt, re.IGNORECASE))
        if has_static and active_moves:
            warnings.append(f"Contradictory camera instructions: static/fixed combined with {', '.join(active_moves)}.")
        elif len(active_moves) > 2:
            warnings.append(f"Multiple camera moves stacked ({', '.join(active_moves)}). Keep to ONE primary camera move per 5 s clip (dolly back + tilt up reveal is the rare clean pair).")
        elif len(active_moves) == 2 and set(active_moves) != {"dolly_push_pull", "tilt"}:
            warnings.append(f"Two camera moves combined ({', '.join(active_moves)}). Verify they form one smooth path rather than fighting each other.")

    # Orbit angle check (>45 deg in single-frame I2V)
    if args.mode == "i2v" and re.search(r"\b(?:orbit\w*|arc\w*|360)\b", prompt, re.IGNORECASE):
        if re.search(r"\b360\b", prompt):
            warnings.append("360-degree orbit detected in I2V: single-frame I2V orbits warp unseen backsides. Cap under 45 degrees or use FLF2V.")
        for deg_match in re.finditer(r"\b(\d{2,3})\s*[-\s]?(?:deg|degree|degrees|°)\b", prompt, re.IGNORECASE):
            deg = int(deg_match.group(1))
            if deg > 45:
                warnings.append(f"Orbit/rotation angle {deg} deg exceeds recommended <45 deg cap for 5 s single-frame I2V.")

    # Optional animate mode check
    if args.mode == "animate":
        info.append("Animate-14B mode: driving video supplies motion/expressions; avoid re-describing them in text or stacking unrelated LoRAs.")

    # Speed LoRA reminder
    if args.lora_speed and args.cfg is not None and args.cfg > 1.0:
        warnings.append("Speed/Lightning LoRA active with CFG > 1.0: colors often blow out or over-contrast. Use CFG = 1.0 (with positive locks or NAG).")

    # Runtime frame/dimension/VAE checks
    duration_sec = None
    recommended_vae = None
    if args.model:
        if args.model == "ti2v-5b":
            recommended_vae = "wan2.2_vae (48-ch)"
            if args.fps and args.fps != 24:
                warnings.append(f"TI2V-5B is natively 24 fps (you passed {args.fps} fps).")
        elif args.model in ("t2v-a14b", "i2v-a14b", "fun-vace"):
            recommended_vae = "wan_2.1_vae (16-ch)"
            if args.fps and args.fps != 16:
                warnings.append(f"{args.model.upper()} is natively 16 fps (you passed {args.fps} fps). Interpolate in post via GIMM/RIFE instead of changing container FPS.")

    if args.frames is not None:
        if args.frames <= 0 or args.frames % 4 != 1:
            errors.append(f"Invalid frame count {args.frames}: Wan 2.2 requires 4n + 1 (e.g., 49, 81, 121).")
        if args.fps:
            duration_sec = round(args.frames / args.fps, 2)
            if duration_sec > 5.5:
                info.append(f"Clip duration is {duration_sec} s (>5 s native window); keep motion conservative to limit drift.")

    if args.width is not None and args.height is not None:
        if args.width % 16 != 0 or args.height % 16 != 0:
            errors.append(f"Resolution {args.width}x{args.height} must be divisible by 16.")
        if args.model == "ti2v-5b" and (args.width % 32 != 0 or args.height % 32 != 0):
            warnings.append(f"TI2V-5B uses 4x32x32 total compression; prefer multiples of 32 (e.g., 1280x704 instead of 1280x720). Got {args.width}x{args.height}.")

    status = "error" if errors else ("warning" if warnings else "ok")
    result = {
        "status": status,
        "mode": args.mode,
        "target": args.target,
        "stats": {
            "chars": char_count,
            "words": word_count,
            "cjk_chars": cjk_count,
            "est_umt5_tokens": est_tokens,
            "negative_chars": neg_chars,
            "negative_est_tokens": neg_est_tokens,
            "duration_sec": duration_sec,
            "recommended_vae": recommended_vae,
        },
        "errors": errors,
        "warnings": warnings,
        "info": info,
    }
    return result, (1 if errors else 0)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate Wan 2.2 positive/negative prompts and runtime parameters."
    )
    parser.add_argument("--mode", choices=["t2v", "i2v", "flf2v", "animate", "control", "s2v"], default="t2v")
    parser.add_argument("--target", choices=["local", "api"], default="local")
    prompt_group = parser.add_mutually_exclusive_group(required=True)
    prompt_group.add_argument("--prompt", type=str, help="Positive prompt text.")
    prompt_group.add_argument("--prompt-file", type=str, help="Path to UTF-8 text file containing the positive prompt.")
    parser.add_argument("--negative", type=str, default="", help="Optional negative prompt text.")
    parser.add_argument("--cfg", type=float, default=None, help="CFG scale (e.g., 3.5 or 1.0).")
    parser.add_argument("--lora-speed", action="store_true", help="Flag if Lightning/LightX2V speed LoRA is enabled.")
    parser.add_argument("--model", choices=["t2v-a14b", "i2v-a14b", "ti2v-5b", "s2v-14b", "animate-14b", "fun-vace"], default=None)
    parser.add_argument("--frames", type=int, default=None, help="Frame count (must be 4n + 1, e.g. 81 or 121).")
    parser.add_argument("--fps", type=int, default=None, help="Generation FPS (16 for A14B, 24 for TI2V-5B).")
    parser.add_argument("--width", type=int, default=None, help="Video width in pixels.")
    parser.add_argument("--height", type=int, default=None, help="Video height in pixels.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")

    args = parser.parse_args()
    if args.prompt_file:
        try:
            with open(args.prompt_file, "r", encoding="utf-8") as fh:
                args.prompt = fh.read()
        except OSError as exc:
            print(f"Error reading --prompt-file: {exc}", file=sys.stderr)
            return 2

    result, exit_code = validate(args)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        s = result["stats"]
        print(f"Status: {result['status'].upper()} | Mode: {result['mode']} | Target: {result['target']}")
        print(
            f"Positive: {s['words']} words, {s['chars']} chars (API cap 800), "
            f"~{s['est_umt5_tokens']} est. UMT5 tokens (local cap 512)"
        )
        if s["negative_chars"] or args.negative:
            print(
                f"Negative: {s['negative_chars']} chars (API cap 500), "
                f"~{s['negative_est_tokens']} est. UMT5 tokens"
            )
        if s["duration_sec"] is not None:
            print(f"Duration: {s['duration_sec']} s ({args.frames} frames @ {args.fps} fps)")
        if s["recommended_vae"]:
            print(f"Recommended VAE: {s['recommended_vae']}")
        for err in result["errors"]:
            print(f"ERROR: {err}")
        for warn in result["warnings"]:
            print(f"WARN:  {warn}")
        for note in result["info"]:
            print(f"INFO:  {note}")

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())

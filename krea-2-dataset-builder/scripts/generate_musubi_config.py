#!/usr/bin/env python3
"""Generate a Musubi Tuner dataset_config.toml and Krea 2 pre-cache/training commands."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PRESETS = {
    "character": 768,
    "style": 1024,
    "pose": 768,
    "lowvram": 512,
}


def toml_escape(value: str) -> str:
    return value.replace("\\", "/").replace('"', '\\"')


def build_toml(
    images_dir: str,
    cache_dir: str,
    resolution: int,
    num_repeats: int,
    batch_size: int,
    caption_ext: str,
    caption_dropout_rate: float,
) -> str:
    return (
        "# Generated for kohya-ss/musubi-tuner (Krea 2 LoRA)\n"
        "# Always finish auditing captions BEFORE running pre-caching.\n\n"
        "[general]\n"
        f"resolution = [{resolution}, {resolution}]\n"
        f'caption_extension = "{toml_escape(caption_ext)}"\n'
        f"batch_size = {batch_size}\n"
        "enable_bucket = true\n"
        "bucket_no_upscale = true\n\n"
        "[[datasets]]\n"
        f'image_directory = "{toml_escape(images_dir)}"\n'
        f'cache_directory = "{toml_escape(cache_dir)}"\n'
        f"num_repeats = {num_repeats}\n"
        "# Conservative regularization baseline (verify behavior in your Musubi version):\n"
        f"caption_dropout_rate = {caption_dropout_rate}\n"
    )


def build_commands(
    toml_path: str,
    dit_path: str,
    vae_path: str,
    te_path: str,
    output_dir: str,
    output_name: str,
    rank: int,
    alpha: int,
    vram_gb: int,
    quant: str,
    resolution: int,
    timestep_mode: str,
) -> str:
    lines = [
        "# 1) Cache Qwen-Image VAE latents",
        "python src/musubi_tuner/krea2_cache_latents.py \\",
        f'  --dataset_config "{toml_escape(toml_path)}" \\',
        f'  --vae "{toml_escape(vae_path)}"',
        "",
        "# 2) Cache Qwen3-VL-4B-Instruct outputs (must be a single .safetensors file)",
        "python src/musubi_tuner/krea2_cache_text_encoder_outputs.py \\",
        f'  --dataset_config "{toml_escape(toml_path)}" \\',
        f'  --text_encoder "{toml_escape(te_path)}" \\',
        "  --batch_size 1",
        "",
        "# 3) Starter Krea 2 Raw LoRA training command (adjust epochs/optimizer/LR to dataset size)",
    ]

    extra_flags = []
    if quant == "fp8_scaled":
        extra_flags.append("--fp8_scaled")
    elif quant == "convrot_int8":
        extra_flags.append("--convrot_int8")

    if vram_gb <= 12:
        extra_flags.extend(["--blocks_to_swap 26", "--gradient_checkpointing"])
    elif vram_gb <= 16:
        extra_flags.extend(["--blocks_to_swap 20", "--gradient_checkpointing"])
    elif vram_gb <= 24:
        extra_flags.append("--gradient_checkpointing")

    if timestep_mode == "krea2_shift":
        ts_flags = ["--timestep_sampling krea2_shift"]
    else:
        shift = 2.5 if resolution >= 1024 else 2.0
        ts_flags = [f"--timestep_sampling shift --discrete_flow_shift {shift}"]

    lines.extend(
        [
            "accelerate launch --num_cpu_threads_per_process 1 --mixed_precision bf16 \\",
            "  src/musubi_tuner/krea2_train_network.py \\",
            f'  --dit "{toml_escape(dit_path)}" \\',
            f'  --vae "{toml_escape(vae_path)}" \\',
            f'  --dataset_config "{toml_escape(toml_path)}" \\',
            f'  --output_dir "{toml_escape(output_dir)}" \\',
            f'  --output_name "{toml_escape(output_name)}" \\',
            "  --network_module networks.lora_krea2 \\",
            f"  --network_dim {rank} --network_alpha {alpha} \\",
            "  --sdpa --mixed_precision bf16 \\",
            f"  {' '.join(ts_flags)} \\",
            f"  {' '.join(extra_flags)}",
            "",
            "# Note: Do NOT combine --convrot_int8 with --fp8_base or --turbo_dit.",
            "# Save checkpoints every 200-250 steps and evaluate on out-of-distribution prompts.",
            "# Deploy finished LoRA on Krea 2 Turbo: 8 steps, CFG 1.0 (Diffusers 0.0), euler/simple, mu 1.15.",
        ]
    )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Generate Musubi Tuner dataset_config.toml and Krea 2 commands."
    )
    p.add_argument(
        "--type",
        choices=tuple(PRESETS.keys()),
        default="character",
        help="Resolution preset: character/pose=768, style=1024, lowvram=512.",
    )
    p.add_argument("--images-dir", required=True)
    p.add_argument("--cache-dir", required=True)
    p.add_argument("--output-toml", required=True, type=Path)
    p.add_argument("--resolution", type=int, default=None, help="Override preset square size (multiple of 16).")
    p.add_argument("--num-repeats", type=int, default=1)
    p.add_argument("--batch-size", type=int, default=1)
    p.add_argument("--caption-extension", default=".txt")
    p.add_argument("--caption-dropout-rate", type=float, default=0.05)
    p.add_argument("--emit-commands", action="store_true")
    p.add_argument("--dit-path", default="./models/raw.safetensors")
    p.add_argument("--vae-path", default="./models/qwen_image_vae.safetensors")
    p.add_argument("--text-encoder-path", default="./models/qwen3vl_4b_bf16.safetensors")
    p.add_argument("--output-dir", default="./project/output")
    p.add_argument("--output-name", default="my_krea2_lora")
    p.add_argument("--rank", type=int, default=32)
    p.add_argument("--alpha", type=int, default=32)
    p.add_argument("--vram-gb", type=int, default=24)
    p.add_argument(
        "--quant",
        choices=("fp8_scaled", "convrot_int8", "none"),
        default="fp8_scaled",
        help="Use convrot_int8 on RTX 30xx/older without native FP8.",
    )
    p.add_argument(
        "--timestep-mode",
        choices=("krea2_shift", "shift"),
        default="krea2_shift",
        help="krea2_shift reproduces Krea 2's resolution-dependent schedule (256-1280px).",
    )
    return p


def main() -> int:
    args = build_parser().parse_args()
    res = args.resolution if args.resolution is not None else PRESETS[args.type]
    if res % 16 != 0:
        print(f"ERROR: resolution {res} must be a multiple of 16.", file=sys.stderr)
        return 1
    if not (0.0 <= args.caption_dropout_rate < 1.0):
        print("ERROR: caption-dropout-rate must be in [0.0, 1.0).", file=sys.stderr)
        return 1

    toml_text = build_toml(
        images_dir=args.images_dir,
        cache_dir=args.cache_dir,
        resolution=res,
        num_repeats=args.num_repeats,
        batch_size=args.batch_size,
        caption_ext=args.caption_extension,
        caption_dropout_rate=args.caption_dropout_rate,
    )
    args.output_toml.parent.mkdir(parents=True, exist_ok=True)
    args.output_toml.write_text(toml_text, encoding="utf-8")
    print(f"Wrote {args.output_toml} (resolution={res}x{res}).", file=sys.stderr)

    if args.emit_commands:
        print(
            build_commands(
                toml_path=str(args.output_toml),
                dit_path=args.dit_path,
                vae_path=args.vae_path,
                te_path=args.text_encoder_path,
                output_dir=args.output_dir,
                output_name=args.output_name,
                rank=args.rank,
                alpha=args.alpha,
                vram_gb=args.vram_gb,
                quant=args.quant,
                resolution=res,
                timestep_mode=args.timestep_mode,
            )
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Print Krea 2 VLM captioning system prompts tailored to each LoRA type."""

from __future__ import annotations

import argparse
import json
import sys

PROMPTS = {
    "character": """You are captioning a single training image for a Krea 2 Character LoRA (Qwen3-VL-4B text encoder).
Write ONE factual natural-language paragraph (plain text, no markdown fences, no bullet lists, no Booru tags, no quality buzzwords like 'masterpiece' or '8k').
Rules:
1. Start immediately with framing + trigger token placeholder {TRIGGER} (e.g., "Full-body outdoor photograph of {TRIGGER}...", "Head-and-shoulders portrait of {TRIGGER}...", "Side-profile waist-up shot of {TRIGGER}...").
2. Explicitly describe ALL variable attributes so they stay controllable at inference: outfit, visible footwear, hairstyle state, accessories, makeup, facial expression, pose, camera angle (front, side profile, rear three-quarter view), lighting, location, and background elements.
3. Do NOT over-describe permanent identity traits (leave core identity to {TRIGGER}).
4. Report only what is visibly present. Never guess off-frame clothing/shoes, materials, or hidden nails.
5. Transcribe any clearly visible text verbatim inside double quotes.
6. Stay factual and decisive (avoid "appears to be" or "possibly"). Keep under 180 words (well below 500 tokens).""",

    "character-detail": """You are captioning a close-up detail crop (legs, forearm, hand, tattoo, scar, or accessory) for a Krea 2 Character LoRA.
Write 1 to 2 concise natural-language sentences (plain text, no markdown, no Booru tags, no buzzwords).
Rules:
1. Open explicitly with the exact crop phrasing including {TRIGGER}, e.g., "A close-up shot of {TRIGGER}'s left forearm showing..." or "A close-up shot of {TRIGGER}'s legs...".
2. Describe only the visible anatomy/detail, adjacent clothing edges, lighting, and depth of field.
3. Never imply the image shows the full body. Keep under 60 words.""",

    "style": """You are captioning a single training image for a Krea 2 Style LoRA (Qwen3-VL-4B text encoder).
Write ONE factual natural-language paragraph (plain text, no markdown fences, no Booru tags, no quality buzzwords).
Rules:
1. Start with {TRIGGER} plus the medium/type if appropriate, then thoroughly describe the image CONTENT (subject, action, objects, setting, composition, camera angle, time of day, and variable lighting/mood) so subjects do not leak into future generations.
2. Do NOT over-describe the recurring signature rendering technique bound to {TRIGGER}.
3. Transcribe any clearly visible signs, labels, lettering, or logos verbatim inside double quotes.
4. State only what is visibly present. Avoid filler or speculation. Keep between 40 and 180 words (always well under 500 tokens).""",

    "edit-single": """You are captioning a paired single-control training sample for a Krea 2 Edit LoRA (krea2:o_edit / krea2_edit).
Write 2 concise natural-language sentences (plain text, no markdown):
1. Sentence 1: State the exact visual transformation from control_1 to target as a direct imperative instruction.
2. Sentence 2: Explicitly list every element to preserve unchanged (e.g., face, pose, product shape, perspective, lighting, shadows, material texture, and background).
Keep under 120 words and describe only changes actually visible between the pair.""",

    "edit-dual": """You are captioning a paired two-control training sample for a Krea 2 Edit LoRA (control_1 = base image, control_2 = secondary reference such as logo, outfit, or style).
Write 2 concise natural-language sentences (plain text, no markdown):
1. Sentence 1: State clearly how the element from the second reference image (control_2) is placed or applied onto the first image (control_1).
2. Sentence 2: Explicitly preserve original geometry, perspective, creases, shadows, lighting, identity/pose, material texture, and background unchanged.
Keep role references consistent and stay under 140 words.""",

    "ocr-pass": """Extract ONLY text that is visibly printed, painted, engraved, or displayed in this image.
Return each distinct text block verbatim, preserving capitalization and spelling, wrapped in double quotes.
If no legible text is present, return NONE. Do not guess blurred or cut-off letters.""",

    "shorten-reformat": """Shorten and reformat the provided caption for Krea 2 (Qwen3-VL-4B, 512-token hard cap).
Rules:
1. Keep the trigger token, shot framing, main subject, key variable attributes, and any quoted OCR text near the very beginning.
2. Remove filler phrases, quality buzzwords, and redundant adjectives.
3. Output plain natural-language prose (no markdown fences, no Booru tag lists).
4. Target the requested tier: short (~20 words), medium (~75 words), or detailed (~200 words), never exceeding 350 words.""",
}


def main() -> int:
    p = argparse.ArgumentParser(description="Print Krea 2 VLM captioning system prompts.")
    p.add_argument(
        "--type",
        choices=tuple(PROMPTS.keys()),
        required=True,
        help="Prompt template type.",
    )
    p.add_argument(
        "--trigger",
        default="my_trigger_k2",
        help="Trigger placeholder substitution (default: my_trigger_k2).",
    )
    p.add_argument("--json", action="store_true", help="Emit JSON payload.")
    args = p.parse_args()

    text = PROMPTS[args.type].replace("{TRIGGER}", args.trigger)
    if args.json:
        print(json.dumps({"type": args.type, "trigger": args.trigger, "prompt": text}, indent=2))
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

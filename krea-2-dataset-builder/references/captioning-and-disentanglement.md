# Captioning, Disentanglement, and Tagging Pipeline

Controlled Krea-2-specific ablation studies comparing prose, Booru tags, and JSON during LoRA training have not been published yet. Recommendations below derive from Krea 2's Qwen3-VL-4B pretraining architecture and documented practitioner workflows.

## Format Comparison

| Format | Fit for Qwen3-VL-4B | Pros | Risks / Limits | Recommendation |
| --- | --- | --- | --- | --- |
| Natural-language prose | Very high (pretraining norm) | Expresses pose, lighting, relationships, and organic textures; multilingual | Very long prose risks the 512-token cap or aesthetic narrowing | **Default choice** for Krea 2 LoRAs |
| Comma-separated Booru tags | Low (legacy CLIP habit) | Fast automated generation (e.g., WD EVA02) | Practitioners report flat/plastic skin on modern encoders compared to prose | Use **only for statistical audits**, not final captions |
| Raw serialized JSON (no fences) | Medium (parsed as plain text) | Script-validatable for large concept/asset sets | Not a native layout API (`BOX`/`bbox` give no guaranteed spatial control); syntax consumes 512-token budget | Optional for strictly standardized concept datasets |

If using JSON, save the raw JSON object directly in `.txt` with **no** Markdown code fences.

## Caption Length Trade-Off

There is a practical tension between pretraining findings and LoRA behavior:

- Krea's technical report notes that **long captions** carry denser signal (faster convergence, lower loss) in pretraining, while short and medium captions are mixed in so brief user prompts still work.
- Community LoRA practitioners report (general observation, not isolated on Krea 2) that uniformly max-length captions can improve prompt adherence at the cost of aesthetics and diversity, whereas **varied lengths** outperform uniform verbosity.
- One Krea 2 trainer anecdotally noted strong prompt adherence to inference prompts over training captions.

**Practical heuristic**:

- Majority: **40 to 180 tokens** (concise to medium natural prose)
- Select complex scenes: **181 to 350 tokens**
- Simple/clear compositions: **15 to 30 tokens**
- **Hard safety cap**: stay comfortably under **~500 content tokens** on every file, with trigger, framing, main subject, and key variable attributes at the start.

## Disentanglement Rules by LoRA Type

Whatever is *omitted* from captions gets absorbed into the LoRA trigger/weights. Whatever is *explicitly named* stays controllable at inference.

### Character / Identity LoRA

- Describe every changeable element: clothing, footwear (only if visible), hairstyle, hair accessories, makeup, expression, hand/arm/leg positions, framing (`tight face close-up`, `head and shoulders`, `waist-up`, `full body`, `side profile`, `rear 3/4 view`), lighting, location, and background objects.
- Do not over-describe permanent identity traits (keep those bound to the trigger).
- **Detail-crop rule**: When an image shows only part of the body (legs, forearm, scar, tattoo), state the crop explicitly (`"a close-up shot of [trigger]'s legs"`) so the model stores it as a detail rather than distorted body proportions.
- **No-hallucination rule**: Inspect full-resolution images individually (not contact sheets). Omit ambiguous details, off-frame shoes/heels, hidden nails under gloves, or guessed fabrics.

### Style LoRA

- Describe **image content** thoroughly (subject, action, objects, composition, camera angle, setting, variable lighting/time of day, prominent colors that should vary) to curb content leakage.
- Keep core recurring technique traits of the style (brushwork, halftones, emulsion grain, ink line character) bound to the trigger token.
- **OCR rule**: Transcribe visible lettering, signs, posters, or hull names **verbatim in double quotes**.

### Edit LoRA (`krea2:o_edit` / `krea2_edit`)

- Combine a clear **change instruction** with explicit **preservation clauses** (`preserve face, pose, product geometry, perspective, lighting, background, and material texture unchanged`).
- With two control images (for example product + logo), specify each image's exact role and placement consistently across training and inference.

## Trigger Tokens

- Community experience across >100 character LoRAs indicates dataset quality matters far more than crafting a "magic" trigger phrase. However, testers comparing trigger-free vs triggered Krea 2 LoRAs report weaker likeness without a clean trigger.
- Use a **short, rare, underscore-joined token** unlikely to collide with normal prompts (for example `mira_voss_chr`, `inkwash_k2s`).
- **Local vs API**: Krea's `/styles/train` API injects the trigger automatically. **Local trainers require the trigger token written directly inside every `.txt` file.**

## Auto-Captioning Tools Comparison

Krea has not disclosed which exact VLM captioned its pretraining corpus. Available practical tools:

| Tool / Model | Typical Integrations | VRAM / Footprint | Strength | Risk / Limitation |
| --- | --- | --- | --- | --- |
| Qwen3-VL-4B-Instruct | `AcademiaSD_LoRAlab` (NF4), `Fizgig`, `ComfyUI_QwenVL_PromptCaption` | ~3.5 GB (NF4) to ~8 GB (BF16) | Same model family as Krea 2's text encoder | Still pair with a separate OCR check |
| JoyCaption | `Fizgig`, standalone | Local (build-dependent) | Popular batch natural-prose captioner / recaptioner | Verify `<500` token cap after generation |
| Microsoft Florence-2 | `Krea2Trainer`, `Fizgig` | ~1 GB | Very fast and lightweight | Auto-tag in `Krea2Trainer` overwrites existing captions without subset selection |
| Cloud VLMs (e.g., Gemini API) | API / Web | Zero local GPU VRAM | Strong world knowledge and object recognition | Check GDPR/privacy before uploading client or personal photos |
| WD EVA02 Booru Tagger | `Fizgig` | Very low | Fast frequency audit for duplicate outfits/angles/bias | Do not ship raw tags as Krea 2 captions |

## Five-Step Tagging Workflow (Mirrors Krea's Recipe)

1. Optional **WD EVA02 frequency scan** solely to spot overrepresented outfits, angles, poses, or backgrounds before captioning.
2. Run **Qwen3-VL-4B-Instruct** or **JoyCaption** to produce factual, natural-language drafts, feeding in **OCR results** so visible text is quoted verbatim.
3. Trim or vary lengths across the batch (short / medium / detailed) and confirm every caption is safely under **~500 content tokens** with no quality buzzwords.
4. Insert the **trigger token** consistently in every `.txt`, remove inaccurate auto-metadata, and fix detail crops manually (`"a close-up shot of ..."`).
5. Complete `scripts/audit_dataset.py` **before pre-caching**. Any later `.txt` edit requires re-caching text encoder outputs.

## Caption Dropout

Use **`caption_dropout_rate = 0.05` (5%)** as the conservative baseline (documented in both `chengyansen-ai/krea2-lora-training` and RunComfy's `krea2:o_edit` config). It improves robustness to terse prompts without eroding caption-driven disentanglement.

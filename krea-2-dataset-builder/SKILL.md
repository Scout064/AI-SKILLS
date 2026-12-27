---
name: krea-2-dataset-builder
description: Plan, curate, normalize, caption, audit, and configure datasets for Krea 2 (K2) LoRA training across Style, Character/Identity, Pose, and Edit (krea2:o_edit / krea2_edit) workflows. Use whenever the user asks to create, prepare, clean, resize, bucket, tag, caption, validate, or audit a Krea 2 LoRA dataset, convert Booru tags to natural-language Krea 2 captions, check the 512-token Qwen3-VL-4B conditioning limit, generate a Musubi Tuner dataset_config.toml and pre-caching commands, or troubleshoot Krea 2 dataset quality issues. Do not use for FLUX.1 Krea [dev] or Wan 2.1 datasets.
compatibility: Python 3.10+ for helper scripts; Pillow recommended for image normalization and perceptual hashing; optional transformers for exact Qwen3-VL-4B token counting.
metadata:
  version: "1.0.0"
---

# Krea 2 Dataset Builder

Build clean, properly captioned, architecture-aware datasets for **Krea 2 (K2)** LoRA training. Core rule: **train on Krea 2 Raw (`krea/Krea-2-Raw`), infer on Krea 2 Turbo (`krea/Krea-2-Turbo`).**

Krea 2 is a standalone Single-Stream DiT (28 main blocks, 6144 width) paired with a frozen **Qwen3-VL-4B-Instruct** multimodal text encoder (12 aggregated hidden layers via `Krea2TextFusion`), a practical **512-token conditioning limit**, and the **Qwen-Image VAE** (`f8` x `patch_size 2` = **16 px** latent grid). Because of this architecture, SDXL/Pony habits like Booru tag soup degrade results.

## When to Use

- Preparing a new dataset for a Krea 2 Style, Character/Identity, Pose, or Edit (`krea2:o_edit` / `krea2_edit`) LoRA
- Converting legacy SDXL/Pony Booru-tag datasets into natural-language prose captions
- Normalizing image color space (sRGB), metadata, aspect ratios, resolution, and 16 px alignment
- Auditing `.txt` captions for token truncation (<500 content tokens), missing triggers, duplicates, or pairing errors
- Generating a `musubi-tuner` `dataset_config.toml` and latent/text-encoder pre-caching commands
- Setting up dataset prep for DaSiWa TrainFlow, Ostris AI-Toolkit, Fizgig, `fal-ai/krea-2-trainer`, or Krea API `/styles/train`

## When Not to Use

- **FLUX.1 Krea [dev]** (legacy July 2025 model using FLUX.1 architecture, T5-XXL + CLIP-L, and BFL non-commercial license; incompatible with Krea 2 LoRAs)
- **Wan 2.1** (unrelated model family sometimes mislabeled in third-party Krea 2 wrappers)
- **Krea 3** (proprietary cloud-only editing model)

## Workflow

Execute these steps in order. Do not skip Step 6 before pre-caching, because text changes made after pre-caching do not enter cached embeddings.

### Step 1: Separate LoRA Goals and Check Compliance

1. Pick **one** LoRA type per dataset: `style`, `character`, `pose`, or `edit`. Train style and subject LoRAs separately and stack them at inference time so they do not compete for capacity.
2. Confirm licensing and image rights before collecting assets (see [references/licensing-and-compliance.md](references/licensing-and-compliance.md)). Under the Krea 2 Community License (section 2.3), free commercial use applies only below USD $1,000,000 trailing twelve-month company revenue (including affiliates), and the license covers derived LoRAs and outputs. Do not include unauthorized likenesses or copyrighted works of living artists for public/commercial release.

### Step 2: Curate Source Images

Follow target counts and diversity rules in [references/dataset-types-and-curation.md](references/dataset-types-and-curation.md):

- **Style LoRA**: 15 to 50 images (diminishing returns past 50+). Vary subjects and compositions while keeping the style consistent. Preserve intentional film grain, soft focus, analog flash, or motion blur (avoid aggressive IQA/aesthetic auto-filtering that strips intentional style traits).
- **Character/Identity LoRA**: 15 to 40 strong images (50+ if covering full body, hands, feet, details, and varied outfits). Include tight face close-ups, head-and-shoulders, waist-up, **2 to 5+ full-body shots**, front/profile/rear 3/4 angles, varied expressions, lighting, hairstyles, outfits, and 1 to 2 close-ups of distinctive marks. Missing full-body shots cause body proportions to drift toward an average physique.
- **Pose LoRA**: Diverse bodies, outfits, and scenes in the same target pose.
- **Edit LoRA (`krea2:o_edit` / `krea2_edit`)**: Paired directories with identical filename stems (`targets/`, `control_1/`, optional `control_2/`). Keep role order fixed and avoid pairs with too many simultaneous edits.

Avoid near-duplicates, single-shoot homogeneity (>70% same outfit/hair/angle), heavy beauty filters, watermarks, low-res sources, and large group shots where the subject is tiny. Minimize synthetic images because Krea's technical report warns that even small synthetic shares distort distribution and cap quality; if synthetic gap-filling is unavoidable for fictional characters, strictly cull plastic skin and identity drift.

### Step 3: Normalize Images to the Krea 2 Grid

Normalize source images before captioning so every trainer sees consistent inputs:

- Convert to **sRGB** (composite transparency onto a flat background if needed) and **strip EXIF/ICC/metadata** (applying EXIF orientation first so phone photos do not rotate sideways).
- **Never upscale** low-resolution sources. Preserve natural aspect ratios instead of forcing square crops.
- Snap width and height to **multiples of 16 px** (`8 x 2` latent grid).
- Choose target megapixel cap by task:
  - **Character LoRA**: ~0.5 MP (704 to 768 px bucketed) balances likeness and flexibility; use 512 px only on tight 12 to 16 GB VRAM budgets.
  - **Style LoRA**: at least 1024 px (1.0 MP); add tight detail crops of busy backgrounds/textures; up to 1.5 to 2K native for cloud trainers.
  - **DaSiWa TrainFlow**: keep max edge **below 2048 px** (`--max-edge 2032`) to avoid pre-flight errors.

Run `scripts/prepare_images.py` (supports `--dry-run`, `--rename-sequential`, `--copy-captions`, and `--mode resize-snap`):

```bash
python scripts/prepare_images.py \
  --input-dir ./raw_images \
  --output-dir ./project/images \
  --target-mp 0.5 \
  --max-edge 2032 \
  --format png \
  --rename-sequential \
  --copy-captions
```

Use `--target-mp 1.0` for style datasets and `--target-mp 0.26` (or `--max-edge 512`) only for constrained low-VRAM runs. Keep aspect ratios intact with `--mode resize-snap` (default).

### Step 4: Draft Natural-Language Captions

Write **natural-language prose**, not comma-separated Booru tag lists (see [references/captioning-and-disentanglement.md](references/captioning-and-disentanglement.md)). Qwen3-VL-4B-Instruct was pretrained on descriptive prose and multilingual text.

1. Run an optional Booru tagger (such as WD EVA02) **only for dataset statistics** (detecting repeated outfits, angles, or backgrounds). Do not save raw Booru tags as final captions.
2. Generate draft captions locally with **Qwen3-VL-4B-Instruct** (matches Krea 2's encoder family) or **JoyCaption**. Avoid unreviewed cloud VLMs when handling sensitive or client images.
3. Run an explicit **OCR pass** and transcribe visible text, signs, or logos **verbatim in double quotes** (mirroring Krea's own OCR -> VLM -> LLM reformat pipeline).
4. Use ready-made VLM system prompts from `scripts/caption_prompts.py`:

```bash
python scripts/caption_prompts.py --type character
python scripts/caption_prompts.py --type style
python scripts/caption_prompts.py --type edit-dual
python scripts/caption_prompts.py --type ocr-pass
```

Inspect every image individually before finalizing captions. Do not invent off-frame items (shoes, nail polish, jewelry, fabrics) or include filler quality tags (`masterpiece`, `best quality`, `8k`, `highly detailed`).

### Step 5: Apply Disentanglement, Triggers, and Token Budgets

Apply these caption rules so the LoRA isolates the intended concept (see [assets/caption_examples.md](assets/caption_examples.md)):

- **Disentanglement**: Features left *unexplained* bind to the trigger/adapter; features *explicitly named* remain changeable at inference.
  - **Character**: Caption every variable attribute (outfit, hair styling, makeup, expression, framing like `head and shoulders` / `waist-up` / `full body` / `side profile` / `rear 3/4 view`, lighting, location, background). Do not over-describe permanent identity traits.
  - **Detail crops**: Explicitly describe the crop (for example, `a close-up shot of [trigger]'s legs` or `left forearm`) so the model does not learn the crop as full-body proportions.
  - **Style**: Describe scene *content* thoroughly (subject, action, objects, setting, angle, variable lighting/time of day) to limit content leakage. Keep consistent style technique under the trigger token.
  - **Edit**: State the change instruction **plus** explicit preservation clauses (`preserve face, pose, product shape, lighting, background, and material unchanged`) and keep control-image roles consistent.
- **Trigger token**: Use a short, rare, underscore-joined token (for example `mira_voss_chr` or `inkwash_k2s`). **Local trainers require the trigger inside every `.txt` file** (only the Krea API injects it automatically).
- **Length variation & hard cap**: Vary lengths moderately (mostly 40 to 180 tokens, occasional rich scenes up to 300 to 350 tokens, concise ~15 to 30 tokens for simple shots). Keep **all captions well under ~500 content tokens** and put the trigger, framing, main subject, and critical variable attributes first because the reference pipeline and Diffusers silently truncate at `max_sequence_length = 512`.
- **Format**: Save plain text (or raw JSON without Markdown code fences if using structured concept schemas; note JSON is treated as plain text by Qwen3-VL and provides no native bounding-box control).

### Step 6: Audit Dataset Before Pre-Caching

Run `scripts/audit_dataset.py` to catch blocking errors before spending GPU time on caching or training:

```bash
# Standard T2I dataset audit
python scripts/audit_dataset.py \
  --mode t2i \
  --images-dir ./project/images \
  --trigger mira_voss_chr \
  --lora-type character

# Optional: exact token counts using a local Qwen3-VL tokenizer
python scripts/audit_dataset.py \
  --mode t2i \
  --images-dir ./project/images \
  --trigger inkwash_k2s \
  --lora-type style \
  --tokenizer-path /path/to/Qwen3-VL-4B-Instruct

# Paired Edit LoRA audit
python scripts/audit_dataset.py \
  --mode edit \
  --targets-dir ./edit_project/targets \
  --control1-dir ./edit_project/control_1 \
  --control2-dir ./edit_project/control_2
```

Fix every `ERROR` (unreadable image, missing caption, stem mismatch, non-16 px dimensions, `>=2048 px` if targeting DaSiWa, empty caption, code fences in `.txt`, >500 tokens, exact duplicate hashes) and review `WARN` items (missing trigger, Booru-tag style detected, near-duplicate images, residual EXIF, low resolution, extreme aspect ratio, >350 tokens, unmentioned crop framing).

### Step 7: Generate Trainer Config and Pre-Cache Commands

Start with **`caption_dropout_rate = 0.05`** (5%) as a conservative regularization baseline, plus `enable_bucket = true` and `bucket_no_upscale = true`. Generate a Musubi Tuner TOML config and commands using `scripts/generate_musubi_config.py` (see [assets/dataset_config.example.toml](assets/dataset_config.example.toml) and [references/trainers-configs-and-validation.md](references/trainers-configs-and-validation.md)):

```bash
python scripts/generate_musubi_config.py \
  --type character \
  --images-dir ./project/images \
  --cache-dir ./project/cache_768 \
  --output-toml ./project/dataset_config.toml \
  --dit-path ./models/raw.safetensors \
  --vae-path ./models/qwen_image_vae.safetensors \
  --text-encoder-path ./models/qwen3vl_4b_bf16.safetensors \
  --vram-gb 24 \
  --emit-commands
```

For `fal-ai/krea-2-trainer`, package the normalized images and matching `.txt` files into a single `.zip` and set **Auto Captioning = Off** so your curated captions are not overwritten.

For `krea2:o_edit` in Ostris AI-Toolkit, configure `targets/` as main dataset, `control_1/` (and optional `control_2/`) as control paths, keep `caption_dropout_rate = 0.05`, and remember `Unload Text Encoder` is locked to `false`.

### Step 8: Validate Checkpoints and Hand Off for Turbo Inference

Never blindly pick the final epoch. Save checkpoints every **200 to 250 steps** and test across out-of-distribution prompts with identical seeds (details in [references/trainers-configs-and-validation.md](references/trainers-configs-and-validation.md)):

- **Character**: Test close-ups, casual vs formal outfits, alternate hair, full-body physique checks, action poses, side profile, rear 3/4, indoor/outdoor lighting.
- **Style**: Test completely unseen subjects and render previews at **1.5 to 2K** so high-frequency textures are visible.
- **Edit**: Evaluate strictly with `sample.multi_ctrl_imgs` in the exact training order (text-only previews produce false negatives).
- **Strength before step-back**: Lower LoRA strength (`0.6 to 0.8` for off-domain scenes, `0.8 to 1.0` default, `1.2` for heavier lines) before discarding a checkpoint.
- **Deploy on Krea 2 Turbo**: `8 steps`, CFG `1.0` (`guidance_scale = 0.0` in Diffusers), `euler` / `simple`, `mu = 1.15`.

## Gotchas

- **CFG formula mismatch**: Diffusers/reference code computes `cond + g * (cond - uncond)`, while Musubi Tuner and ComfyUI compute `uncond + scale * (cond - uncond)`. Therefore `scale = 1 + g`: Diffusers `4.5` equals Musubi `5.5` (Raw), and Diffusers `0.0` equals Musubi/ComfyUI `1.0` (Turbo). Negative prompts have no effect at Turbo CFG `1.0`.
- **Silent 512-token truncation & ComfyUI #14782**: Reference/Diffusers silently cut past 512 tokens. Very long prompts (e.g., 674 conditioning positions after template prefix) have caused silent black/noisy outputs in ComfyUI. Keep captions conservatively under ~500 content tokens with key facts first.
- **Single-file text encoder for Musubi**: `krea2_cache_text_encoder_outputs.py` expects a single `*.safetensors` file (such as `qwen3vl_4b_bf16.safetensors`), not a Hugging Face directory. Diffusers wrappers expect the full pipeline folder (~50 GB).
- **Quantization flag conflict**: In Musubi Tuner, do not combine `--convrot_int8` with `--fp8_base` or `--turbo_dit`. On RTX 30xx and older (no native FP8), `--convrot_int8` with Triton speeds up forward passes while leaving LoRA inputs unrotated.
- **Pre-cache staleness**: Editing `.txt` files or `caption_dropout_rate` behavior after running `krea2_cache_text_encoder_outputs.py` leaves stale cached tensors. Finish auditing captions first.
- **Auto-caption overwrite risks**: Some wrappers (for example `Krea2Trainer`'s auto-tag) overwrite existing captions without subset selection, and `fal.ai` overwrites unless Auto Captioning is turned Off.
- **Architecture confusion**: Do not copy T5-XXL/CLIP-L instructions, FLUX.1 Krea [dev] configs, or Wan 2.1 notes into Krea 2 dataset workflows.

## References

- [references/architecture-and-limits.md](references/architecture-and-limits.md) - Model variants, Single-Stream DiT specs, 12-layer Qwen3-VL fusion, 512-token cap, 16 px token grid, CFG formula table, quantization LPIPS, and pretraining data lessons
- [references/dataset-types-and-curation.md](references/dataset-types-and-curation.md) - Curation matrices, character failure modes, synthetic expansion trade-offs, resolution tests (0.25 to 1.0 MP), and folder layouts
- [references/captioning-and-disentanglement.md](references/captioning-and-disentanglement.md) - Format comparison (prose vs Booru vs JSON), length variance heuristics, disentanglement rules, triggers, OCR pipeline, and auto-captioning tools
- [references/trainers-configs-and-validation.md](references/trainers-configs-and-validation.md) - Trainer ecosystem, starter recipes, Musubi CLI flags, checkpoint QC checklists, and Turbo deployment settings
- [references/licensing-and-compliance.md](references/licensing-and-compliance.md) - Krea 2 Community License ($1M TTM threshold), content filters, AUP prohibitions, and EU/GDPR considerations
- [assets/dataset_config.example.toml](assets/dataset_config.example.toml) - Annotated Musubi Tuner TOML template
- [assets/caption_examples.md](assets/caption_examples.md) - Copy-ready reference captions across Character, Detail Crop, Style+OCR, and Edit LoRAs

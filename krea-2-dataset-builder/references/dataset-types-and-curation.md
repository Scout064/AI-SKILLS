# Dataset Types, Curation, and Resolution Strategy

Always train **Style** and **Subject/Character** LoRAs separately and stack them at inference (for example, fal.ai merges up to three LoRAs). Combining both inside one LoRA forces them to compete for adapter capacity.

## Coverage Matrix by LoRA Type

| LoRA Type | Recommended Count | Required Coverage & Diversity | Notes & Evidence |
| --- | --- | --- | --- |
| Style LoRA | 15 to 50 images (diminishing returns past 50+) | Widely varied subjects and compositions with a consistent visual style; zero watermarks, foreign text overlays, or bad scans | Krea API docs note 15 strong images beat 50 mediocre ones. Keep intentional grain, flash harshness, or soft focus. |
| Character / Identity LoRA | 15 to 40 images (50+ for full-body, hands, feet, details, and outfits) | Tight face close-ups, head-and-shoulders, waist-up, **2 to 5+ full-body shots**, front, side profile, rear 3/4, varied expressions, lighting, hairstyles, outfits, and 1 to 2 close-ups of scars/tattoos | Synthesized from community reports across >100 Krea 2 character LoRAs and practical recipes. |
| Pose LoRA | Task-dependent | Different bodies, outfits, and environments in the same target pose | Needs higher capacity or careful checkpoint sweeps across steps (for example 1000, 1250, 1500). |
| Edit LoRA (`krea2:o_edit` / `krea2_edit`) | Paired sets (matching stems) | `targets/` (result), `control_1/` (source), optional `control_2/` (logo/style/outfit); constant role ordering | Avoid pairs with too many simultaneous edits. Instruction `.txt` lives with targets. |

## Top Character LoRA Failure Modes

Community analysis of >100 Krea 2 character LoRAs identifies these recurring failure causes:

1. **Missing full-body coverage**: The face hits likeness, but height, shoulder width, leg proportions, musculature, and frame drift toward an average body.
2. **Low expression variance**: Outputs look rigid (solving this is a primary advantage of trained LoRAs over 1-image reference adapters).
3. **Single-shoot homogeneity**: Over 70% identical hairstyle, clothing, or camera angle bakes those defaults into the trigger.
4. **Near-duplicates**: Repeated frames from the same burst teach nothing new and overweight one look.
5. **Heavy beauty filters / retouching**: Produces plastic skin and breaks likeness under natural light.
6. **Inconsistent age range or tiny subjects in group photos**: Dilutes facial geometry and teaches low-res artifacts.

Community heuristic: **do not include any image you would not accept as a finished output.**

## Synthetic Dataset Expansion Trade-Off

Generating extra views (for example 40 synthetic angles from one reference photo via ComfyUI/identity adapters) can fill gaps for fictional characters that lack real photography. However, it conflicts with Krea's finding that synthetic data introduces bias and caps output quality. If you must include synthetic views, ruthlessly cull every sample showing waxy/plastic skin or slight identity drift.

## Resolution Comparison (Single-Test Evidence)

One documented `r/StableDiffusion` test trained four runs on 35 identical celebrity images (not a peer-reviewed benchmark; known celebrities also benefit from base-model priors):

| Run (35-image test) | Duration | Detail Observed | Trade-off |
| --- | --- | --- | --- |
| 0.25 MP LoRA (~512 x 512 px) | ~10 min | Softer facial structure; small accessories missing (no necklace) | Fast, low VRAM (12 to 16 GB), lower micro-detail |
| 0.5 MP LoRA (~704 x 704 px) | ~18 min | Cleaner facial structure, natural subtle detail | Best practical balance of likeness, flexibility, and runtime |
| 0.5 MP LoKR | ~23 min | Slightly finer in a few samples than 0.5 MP LoRA | Strong alternative (supported in trainers such as Fizgig) |
| 1.0 MP LoRA (~1024 x 1024 px) | ~34 min | Highest detail density (captured large diamond necklace from dataset) | Higher risk of overfitting dataset baggage unless very clean |

### Recommended Defaults

- **Character LoRA**: Start at **0.5 MP (~704 to 768 px, bucketed)**. Move to 1.0 MP only after aggressive curation. Drop to 512 px only on tight 12 to 16 GB VRAM budgets (or use mixed `[512, 768, 1024]` when VRAM allows).
- **Style LoRA**: Minimum **1024 px (1.0 MP)**. Consider adding tight detail crops of busy backgrounds/textures so high-frequency line work or brush grain is resolved, and use native 1.5 to 2K assets for cloud trainers.
- **Edit LoRA (`krea2:o_edit`)**: Mixed `[512, 768, 1024]` buckets are documented in RunComfy's reference setup.

## Image Normalization Checklist

1. Apply EXIF orientation first, then strip EXIF/XMP/ICC metadata.
2. Convert to **sRGB** (composite RGBA cleanly if needed).
3. **Never upscale** small source images; keep natural aspect ratios.
4. Snap width and height to **multiples of 16 px** (`vae 8 x patch 2`).
5. Check trainer upper limits: **DaSiWa TrainFlow fails pre-flight on images `>= 2048 px`** until resized/smart-bucketed.
6. Enable bucketing (`enable_bucket = true`, `bucket_no_upscale = true`) for mixed aspect ratios.

## Required Directory Layouts

### Standard Text-to-Image (Musubi, AI-Toolkit, DaSiWa)

```text
project/
  images/
    0001.png
    0001.txt
    0002.png
    0002.txt
  cache_768/       # Musubi latent + text encoder caches
  output/          # Saved LoRA .safetensors checkpoints
  dataset_config.toml
```

### Paired Edit LoRA (`krea2:o_edit` / `krea2_edit`)

```text
edit_project/
  targets/
    0001.png
    0001.txt       # Instruction + preservation clauses
  control_1/
    0001.png       # Primary source image (same stem as target)
  control_2/       # Optional secondary ref (logo, outfit, style)
    0001.png
```

### Cloud Trainer (`fal-ai/krea-2-trainer`)

Single `.zip` archive containing normalized images (sRGB, <=2K, `/16`, stripped metadata) and matching `.txt` files. Set **Auto Captioning = Off** on upload.

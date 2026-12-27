# Trainers, Reference Parameters, Validation, and Deployment

Krea officially points fine-tuners to four paths on `Krea-2-Raw`: **Hugging Face Diffusers**, **Ostris AI-Toolkit**, **Kohya (Musubi Tuner)**, and **fal.ai**.

## Trainer Ecosystem

| Trainer / Platform | Hardware / Cost | Krea 2 Specifics | Caveats / Limits |
| --- | --- | --- | --- |
| Musubi Tuner (`kohya-ss/musubi-tuner`) | >=12 GB VRAM, 64 GB RAM recommended (also tested 24 GB / 32 GB RAM) | `networks.lora_krea2`, `--blocks_to_swap` (max 26 of 28 blocks), `--fp8_scaled`, `--convrot_int8` (1.3 to 3x faster on RTX 30xx/older with Triton), `--turbo_lora` for previews | Do not combine `--convrot_int8` with `--fp8_base` or `--turbo_dit`. Multi-GPU untested. Edit mode lives in separate discussion/port (#1091). |
| DaSiWa TrainFlow | Local (tested RTX 3090 24 GB / 32 GB RAM) | GUI over Musubi Tuner, downloader, live preview grid | Pre-flight rejects images `>= 2048 px`. Check training log for effective rank before trusting run. |
| Ostris AI-Toolkit | 16 to 24 GB VRAM (512p to 1024p) or Cloud | Widely used for Character/Pose LoRAs; documented `krea2:o_edit` workflow | Edit mode experimental; `Unload Text Encoder` locked to `false`. |
| Fizgig | NVIDIA and AMD Radeon | LoKR, Slider-LoRAs, masked training, built-in Qwen3-VL / JoyCaption / Florence-2 / WD EVA02 prep | Linux Docker requires matching Python/CUDA dev headers. |
| `fal-ai/krea-2-trainer` | Cloud (~$0.003/step, min 100 steps; ~$3.00 / 1,000 steps) | Zero-setup; inference merges up to 3 LoRAs | Less low-level control; review upload rights/privacy. Set Auto Captioning = Off. |
| Krea API (`/styles/train`) | Krea subscription / API | Trains `k2` / `k2-large` styles (1 to 2,000 steps), auto-injects trigger | No documented export of local `.safetensors` (used via `style_id`). |

## Documented Starter Recipes (Single-Run References)

These are practitioner starting points, not universal optima:

| Scenario (Source) | Dataset / Res | Rank / Alpha | Optimizer & LR | Steps / Save Interval | Key Settings |
| --- | --- | --- | --- | --- | --- |
| Style LoRA local (TechTactician / Musubi) | 41 drawings, 1024 px bucketed | 32 / 32 (~229 MB), UNet only | Prodigy, LR 1.0 | 2,829 (69 ep.), save every 200 | Batch 1, grad acc 1, VRAM target 90% |
| Style LoRA cloud (`train-krea2-lora` / fal) | <=2K aspect-preserved | Cloud default | Cloud, LR 5e-4 | 1,000 steps | Render previews at ~1.5 to 2K |
| Style LoRA Krea API | 15 to 50+ images, >=1024 px | API default | API default | 500 to 1,000 (max 2,000) | Tune `max_train_steps` first |
| Analog film LoRA (Bravikron) | 28 original photos | - | - | Trained to 2,000, released **step 1,000** | Earlier stop preserved face diversity |
| Character LoRA 512p (AI-Toolkit guide) | 15 images, 512 px | - | - | 1,200 (20 imgs: 1,500; 25: 1,800), **sweet spot 1,250**, QC at 750 | Test pose LoRAs at 1,000 / 1,250 / 1,500 |
| Edit LoRA `krea2:o_edit` (RunComfy) | Paired, `[512, 768, 1024]` | 32 | AdamW8bit, LR 1e-4, BF16 | 2,000 budget, save every 250 | `flowmatch` / `linear`, `caption_dropout_rate = 0.05` |

## Key Musubi Tuner Details

- **Flow-matching timestep sampling**:
  - `--timestep_sampling krea2_shift`: reproduces Krea 2's resolution-dependent shift per sample across 256 to 1280 px (~1.6 at 256, ~2.5 at 1024, ~3.2 at 1280). No fixed `--discrete_flow_shift` needed.
  - `--timestep_sampling shift --discrete_flow_shift 2.5`: matches Krea 2's 1024x1024 shift.
- **LoRA module**: `--network_module networks.lora_krea2 --network_dim 32 --network_alpha 32` (targets the 264 Linear layers inside Krea 2 DiT).
- **Pre-caching**:
  1. `krea2_cache_latents.py` uses `--vae` (`qwen_image_vae.safetensors`).
  2. `krea2_cache_text_encoder_outputs.py` uses `--text_encoder` as a **single `.safetensors` file** (`qwen3vl_4b_bf16.safetensors`), not a Hugging Face folder.
  3. Pre-caching frees ~8 GB of Qwen3-VL VRAM during training unless you generate sample previews mid-run.
- **Downloads**: `krea/Krea-2-Raw` is gated and requires `HF_TOKEN`. Musubi uses individual `.safetensors` files (Raw DiT ~24 GB, Qwen-Image VAE, Qwen3-VL-4B ~8 GB), while Diffusers wrappers require the full ~50 GB pipeline folder.
- **LoRA merging**: Load-time LoRA merging works on FP8 weights, whereas merging into pre-quantized INT8 checkpoints is rejected in Musubi.

## Checkpoint Validation Protocol

Multiple Krea 2 practitioners warn **not to pick the last epoch blindly**. Earlier checkpoints typically retain more natural skin, better likeness flexibility, fewer baked-in outfits, and stronger prompt compliance.

Save every **200 to 250 steps** and run identical-seed prompt grids outside the dataset's comfort zone:

1. **Character LoRAs**: tight face close-up, casual vs formal outfits, changed hairstyles, **full-body physique check** (height, shoulders, legs, build), athletic poses, unusual camera angles, indoor vs outdoor lighting, side profile, rear 3/4 view.
2. **Style LoRAs**: out-of-domain prompts (for example a lighthouse if trained on portraits/sketches) + one exact caption prompt (to detect memorization). Render previews at **1.5 to 2K** so micro-textures are visible.
3. **Edit LoRAs**: always evaluate with `sample.multi_ctrl_imgs` using the **same image count and role order** as training. Text-only previews produce false-negative judgments.

### Strength Tuning First

If a checkpoint feels overbearing or bakes in dataset motifs, **lower LoRA strength before reverting to an earlier checkpoint**:

- `0.6 to 0.8`: scenes far outside the training domain
- `0.8 to 1.0`: standard operating range
- `1.2`: stronger lines/stylization (Krea API accepts `-2` to `2`; multi-LoRA stacks often sit around `0.6 + 0.4`)

## Krea 2 Turbo Deployment Defaults

- **Steps**: `8`
- **Guidance**: CFG `1.0` in Musubi/ComfyUI (`guidance_scale = 0.0` in Diffusers/official CLI)
- **Sampler / Scheduler**: `euler` / `simple`, `mu = 1.15`
- **Adherence troubleshooting**: Turbo at CFG `1.0` ignores negative prompts. If Turbo follows prompts too loosely, community node `TS_Krea2TextFusion` documents slightly nudging CFG (for example `1.2`) or scaling the 12-layer text-fusion weights as test options.

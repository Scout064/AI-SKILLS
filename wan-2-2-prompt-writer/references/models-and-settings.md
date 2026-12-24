# Wan 2.2 Models, Architecture & Runtime Settings

## 1. Open-Weights Model Family (Apache 2.0)

Status verified as of December 2026: Wan 2.2 remains the latest general-purpose open-weights flagship in the `Wan-AI` Hugging Face lineup. Later Wan 2.5, 2.6, 2.7, and 3.0 releases (adding native audio, longer clips, Omni-Reference) are closed cloud-API models without downloadable weights. Specialized 2026 open releases include `Wan2.2-Animate-2-14B` and `Wan-Dancer-14B`.

| Variant | Task | Architecture | VAE (Channels / Compression) | Native Resolution / FPS | VRAM (Ref vs Offload/Quant) | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| `Wan2.2-T2V-A14B` | Text -> Video | MoE: 2 x ~14B (27B total, 14B active) | `wan_2.1_vae` (16-ch, 8x spatial) | 480p / 720p @ **16 fps** | 80 GB ref; >=24 GB offload | Strong textures/realism; weaker than Qwen-Image on niche fantasy/creatures (tip: T2I first, then I2V). |
| `Wan2.2-I2V-A14B` | Image + Text -> Video | MoE: 2 x ~14B (27B total, 14B active; 36-ch concat) | `wan_2.1_vae` (16-ch, 8x spatial) | 480p / 720p @ **16 fps** | 80 GB ref; >=24 GB offload | Best choice when start-frame fidelity matters. |
| `Wan2.2-TI2V-5B` | Text OR Image+Text -> Video | Dense 5B (single network) | **`wan2.2_vae`** (48-ch, 16x16x4) | 720p (`1280x704`) @ **24 fps** | >=24 GB official; 8-12 GB quant | Known SGLang quality caveats in I2V mode; no dedicated Lightning LoRA; needs 1-frame latent node (`Wan22ImageToVideoLatent`) even for T2V in ComfyUI. |
| `Wan2.2-S2V-14B` | Image + Audio -> Video | Audio-driven 14B | Not specified in base README | 480p / 720p | 80 GB ref | Speech/singing lip-sync driver. |
| `Wan2.2-Animate-14B` | Video + Character Image | 14B (`animation` / `replacement`) | Not specified in base README | Input-dependent (77-frame chunks) | 80 GB ref | Motion comes from reference video; newer `Animate-2-14B` exists. Avoid unrelated LoRAs. |
| `Wan2.2-Fun` / `VACE-Fun-A14B` | FLF2V (`InP`), Canny/Depth/Pose/MLSD/Camera, Ref | Alibaba PAI add-on (64 GB, T2V-A14B base) | Base T2V-A14B (`wan_2.1_vae`) | 512 / 768 / 1024 @ 16 fps (81 f) | ~12-24 GB with offload/FP8 | From Alibaba PAI team (not core Wan team). Strong FLF2V/Pose; VACE 2.1 can still beat it on select inpainting tasks. |

> **FPS Clarification:** Despite loose marketing summaries calling A14B "24 fps", **A14B is natively 16 fps** and **only `TI2V-5B` is natively 24 fps**. Hosted platform 1080p or 8 s modes are platform upscaling/extensions, not open-weights defaults.

## 2. Architecture Factors Affecting Prompts

- **MoE Dual-Expert Split (`boundary_ratio`):**
  - `T2V-A14B`: **`0.875`** (sigma `1.0 -> 0.875` High-Noise builds composition, layout, subject count, global motion, camera; `0.875 -> 0.0` Low-Noise refines skin/fabric texture, lighting detail, sharpness, identity).
  - `I2V-A14B`: **`0.900`** (sigma `1.0 -> 0.900` High-Noise; `0.900 -> 0.0` Low-Noise).
  - Running a naive 50/50 step split misses the true sigma boundary: on 20 steps with `simple` scheduler and `shift = 3`, T2V hits `0.875` around **step 6** (**6 High / 14 Low**); at `shift = 8`, it hits near step 11 (only 9 Low steps left, risking smeared textures). Use boundary-aware samplers (e.g., `ComfyUI-WanMoeKSampler`).
- **Text Encoder (`google/umt5-xxl`):**
  - 24 layers, width 4096, FFN 10,240, 64 heads, 256,384 multilingual vocab, `bf16`.
  - Attention mask prevents short-prompt padding from diluting conditioning in ComfyUI. (In SGLang, changing `SGLANG_DIFFUSION_WAN_TEXT_PADDING` from `max` alters shapes/seeds slightly.)
  - **Hard silent truncation at `max_sequence_length = 512` tokens** (including special tokens) in Diffusers, vLLM-Omni, and ComfyUI.
  - Hosted APIs (Alibaba Model Studio derivatives) commonly enforce **800 chars positive / 500 chars negative**, also silently.
- **Temporal & Spatial Math:**
  - Frame count must follow **`4n + 1`** (e.g., `49`, `81`, `121`).
    - A14B @ 16 fps: `81 / 16 = 5.06 s`.
    - TI2V-5B @ 24 fps: `121 / 24 = 5.04 s`.
  - Width and height must be **divisible by 16** (`832x480`, `480x832`, `640x640`, `1280x720`).
  - `TI2V-5B` applies extra patchification (`4x32x32` total): **`1280x704`** divides cleanly by 32 (`704 / 32 = 22`), whereas `720 / 32 = 22.5`.
- **VAE Mismatch Trap:**
  - Pairing `wan_2.1_vae` (16-ch) with `TI2V-5B` or `wan2.2_vae` (48-ch) with `A14B` immediately fails (`48 channels expected, 16 received`).

## 3. Workflow & Sampling Profiles

| Profile | Steps & High/Low Split | CFG (High / Low) | Shift (`ModelSamplingSD3`) | Behavior & Tradeoffs |
| --- | --- | --- | --- | --- |
| Official Reference | 40 steps (40-50; boundary `0.875` T2V / `0.900` I2V) | `5.0 / 5.0` (T2V) or `3.5 / 3.5` (I2V) | `5.0` | Peak adherence & motion, negative active, slowest. |
| ComfyUI Standard | 20 steps (`euler` + `simple`, ~10/10 at shift 5) | `3.5 / 3.5` | `5.0` (range `3-8`) | Reliable production baseline, negative active. |
| Asymmetric CFG | 20 steps (`euler` + `simple`) | `3.5` High / `1.0` Low | `5.0` | ~24% faster in provider tests, visually close to standard; negative guides High-Noise pass. |
| Lightning / LightX2V Turbo | 4-8 steps (`2/2` or `4/4`; V2: 8-14 with `lcm`/`euler` + `simple`) | `1.0 / 1.0` (V2: `1.0-3.5`) | `5.0` (range `3-8`) | ~7-10x faster (e.g., 513 s -> 71 s @ 640x640, 24 GB). **Negative skipped at CFG 1.0**; shifts seed composition heavily. |
| 3-Pass Hybrid | 2-4 High (no LoRA) / 2 High (LoRA) / 2-6 Low (LoRA) | `3.5-4.0` (Pass 1) / `1.0` (rest) | `4.0-5.0` | Retains Wan 2.2 motion & prompt adherence at much lower runtime. |

### Diffusers & Rapid/AIO Notes

- **Diffusers Dual-Expert LoRA:** `load_lora_weights()` loads into the High-Noise pass only by default; pass **`load_into_transformer_2=True`** to apply the Low-Noise LoRA.
- **Diffusers VAE & Shift:** Keep `AutoencoderKLWan` in **`torch.float32`**; use `shift 2.0-5.0` for lower-resolution video (`7.0-12.0` primarily for higher-resolution stills/high-res).
- **Rapid/AIO Denoise tuning:** `0.40-0.50` = tight fidelity but stiff; **`0.50-0.60`** = balanced start; `0.60-0.70+` = livelier motion with higher identity drift. If faces warp, adjust in order: (1) lower denoise, (2) soften motion verb, (3) add Low-Noise steps, (4) lower CFG last.
- **Reward LoRAs:** For max non-rushed quality, community workflows sometimes add `Wan2.2-Fun-Reward-LoRAs` (MPS / HPS 2.1).
- **Wan 2.1 LoRAs:** Officially incompatible due to MoE restructuring (mixing Wan 2.1 speed LoRAs risks weight warnings or reverting motion feel to Wan 2.1).
- **SVI / Latent Extensions:** Previous-clip anchor inertia reduces prompt adherence on continuation segments; speed LoRAs accentuate this.

## 4. `prompt_extend` (LLM Rewriter)

Official Wan 2.2 ships optional `--prompt_extend` (DashScope `qwen-plus` T2V / `qwen-vl-max` I2V, or local `Qwen2.5-3B/7B/14B-Instruct` & `Qwen2.5-VL-3B/7B-Instruct`). The open-source I2V rewriter deletes static image descriptions, keeps core action and camera path, outputs English, and stays under 100 words.

- **Turn ON** for rapid brainstorming from bare ideas or single stills.
- **Turn OFF** for A/B tests, LoRA trigger words, exact colors/branding, and reproducible production batches.

## 5. Fixing the "Slow-Motion / Syrup" Problem

1. **Prompt side:** Give enough continuous action + subtle micro-motion (breathing, glance, fabric/steam shift) + an explicit camera move to fill 5 full seconds.
2. **LoRA side (active community debate):** Some users reduce/remove LightX2V in the High-Noise path or switch to the 3-pass hybrid because speed LoRAs dampen motion and adherence; others experimentally boost High-Noise speed LoRA to `1.5-3.0` for stronger motion at the risk of oversaturation or Wan 2.1-like motion.
3. **Framerate side:** Interpolate A14B output from 16 fps to 24/32 fps using **`GIMM`, `RIFE`, or `FILM VFI`**. Do **not** simply rewrite container FPS to 24 (compresses 81 frames from ~5.06 s down to ~3.38 s). True playback speed-up belongs in post (`setpts` / editor).

## 6. Reproducible 7-Step Workflow Checklist

1. Pick the right model (`T2V-A14B` for open scenes; Flux/Qwen-Image still + `I2V-A14B` for fantasy/creatures; `TI2V-5B` for tight VRAM prototyping). Verify matching VAE.
2. Inspect I2V start frame: sharp, well-lit, matching 16:9 or 9:16 aspect, uncluttered background, room in direction of motion, no tiny critical faces.
3. Draft at **`832x480`, `81 frames @ 16 fps`** (`121 @ 24 fps` for TI2V-5B), fixed seed, no LoRAs, `prompt_extend: off`.
4. Write compact formula prompt in English (<= 800 chars, T2V ~80-120 words, I2V 1-2 sentences < 100 words), one action, one camera move, physical light carriers, zero audio lines.
5. Pair negative prompt properly (`CFG > 1.0`: CN default or 4-8 EN nouns; `CFG = 1.0`: positive locks or NAG).
6. Isolate one change per run (verb -> camera -> light -> style) and compare **start frame, peak action, and end frame**.
7. Render keeper at **`1280x720`** (`1280x704` for TI2V-5B), 20-40 steps, `CFG 3.5` (or Asymmetric `3.5/1.0`), evaluate seed **without** Lightning LoRA (Jarvislabs measured pixel delta 71.0 with Lightning vs 54.2 for a fresh seed), then VFI-interpolate A14B clips to 24/32 fps.

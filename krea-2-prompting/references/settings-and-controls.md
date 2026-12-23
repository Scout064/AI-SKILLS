# Krea 2 Settings, Inference Conventions & Visual Controls

Load this file when pairing a prompt with runtime parameters, API options, style references, moodboards, Generative Sliders, LoRAs, reference images, or ComfyUI prompt weighting.

## 1. Hosted API vs. Open Weights Overview

| Variant / Endpoint | Runtime | Steps / Guidance | Resolution / Aspect Ratio | Best For |
| --- | --- | --- | --- | --- |
| `POST /generate/image/krea/krea-2/medium-turbo` | Hosted API ($0.015 base, $0.0175 S-Ref, $0.020 moodboard) | Managed 8-step distilled | `1K` only; 9 ratios (`1:1`, `4:3`, `3:2`, `16:9`, `2.35:1`, `4:5`, `3:4`, `2:3`, `9:16`) | Fast drafts, batch iteration |
| `POST /generate/image/krea/krea-2/medium` | Hosted API ($0.030 base, $0.035 S-Ref, $0.040 moodboard) | Managed | `1K` only; same 9 ratios | Illustration, anime, painting, stability |
| `POST /generate/image/krea/krea-2/large` | Hosted API ($0.060 base, $0.065 S-Ref, $0.070 moodboard) | Managed (>2x size of Medium) | `1K` only; same 9 ratios | Photorealism, grain, motion blur, raw textures |
| `krea/Krea-2-Turbo` (Open Weights) | Local (ComfyUI, Diffusers, SGLang, CLI) | **8 steps** (4–9 practical), **CFG off** | Native `1K–2K` (sides padded to multiples of 16 px) | Fast local generation, daily prompting |
| `krea/Krea-2-Raw` (Open Weights) | Local (CLI, Diffusers, SGLang, InvokeAI) | **~50–52 steps** (Diffusers default 28), **CFG on** | Trained up to ~`1K` (shift capped at `1280x1280` ~1.6 MP) | Fine-tuning, LoRA training, CFG inference |

*Notes:*
- **Combining Moodboard + S-Refs** on the hosted API bills at the moodboard rate (no extra surcharge).
- **License reminder:** Inference code is Apache-2.0; model weights use the custom **Krea 2 Community License** (InvokeAI docs note commercial use allowed under $1M annual revenue; larger entities require an Enterprise license via `opensource@krea.ai`; redistributed weights must keep `"Krea"` in the name).

## 2. CRITICAL: CFG Scale Convention by Backend

Diffusers computes velocity as `cond + guidance_scale * (cond - uncond)` (equivalent to classic CFG `1 + guidance_scale`). Always match the number to the backend:

| Backend | Krea 2 Turbo (CFG disabled) | Krea 2 Raw (CFG enabled) | Notes |
| --- | --- | --- | --- |
| Official Krea CLI (`inference.py`) | `--cfg 0.0`, `--steps 8`, `--mu 1.15` | `--cfg 3.5`, `--steps 52` | `--cfg 3.5` = classic 4.5 |
| Hugging Face `Diffusers` (`Krea2Pipeline`) | `guidance_scale=0.0`, `num_inference_steps=8` | `guidance_scale=4.5`, `num_inference_steps=28` | `negative_prompt` ignored when `<= 0` |
| `ComfyUI` (v0.25+) | `CFG 1.0`, `AG 0.0`, `steps 8` (4–9) | Higher CFG per workflow | Verified Turbo pair: sampler `er_sde`, scheduler `simple` |
| `SGLang` | `guidance_scale=1.0`, `8` steps | `guidance_scale=4.5`, `~50–52` steps | Multi-GPU: `--tp-size` shards ~24 GB DiT VRAM; `--ulysses-degree` gives bitwise-exact speedup |

### Local VRAM Guidance
- `bf16` weights are ~24 GB (`12B` / `12.9B` parameters).
- `FP8` (`krea2_turbo_fp8_scaled.safetensors`, ~12.01 GiB–13.1 GB): **12 GB VRAM** works at `1024x1024` with offloading; **16 GB VRAM** runs `2048x2048` comfortably. (InvokeAI recommends FP8 on 24 GB cards when loading LoRAs at `1024x1024`.)
- `NVFP4`: ~8 GB VRAM class.
- Recommended ComfyUI files: `krea2_turbo_fp8_scaled.safetensors`, `qwen3vl_4b_fp8_scaled.safetensors`, `qwen_image_vae`.

## 3. Hosted `creativity` Parameter (Prompt Expander)

- `raw`: No expansion — renders only what is written. Use for complete 80–150+ word art-directed prompts.
- `low`: Minimal expansion — fills only obvious gaps.
- `medium`: Balanced interpretation (style, light, palette).
- `high`: Strong creative expansion for short 5–20 word ideas.
- **Documentation discrepancy:** Web user guide & launch blog call `medium` the default, while API overview & Cloudflare docs call `low` the default. **Always set `creativity` explicitly** in API payloads.

## 4. Style References (`S-Refs`), Moodboards & Generative Sliders

### Style References (`image_style_references`)
- Capacity: up to **4** images in Krea web UI, up to **10** URLs / base64 data URIs in API.
- `strength`: `0.0` to `1.0` (default **`0.5`** balanced blend).
  - `~0.2` (20%): Subtle tint; prompt and photographic priors dominate.
  - `~0.5` (50%): Sweet spot — clear style transfer with prompt firmly in charge.
  - `~0.8` (80%): Strong dominance of reference palette, brushwork, and composition.
- **Known caveat:** Color bleeding (e.g., painting a subject with a reference prop's color) is inconsistently reported in Krea docs as happening both above 80% and at very low strengths — adjust toward `0.5` if unwanted bleeding occurs.
- Prompt rule: Keep text about **content, framing, and action**; remove competing style adjectives; combine multiple references only when visually compatible.

### Moodboards (`moodboards`)
- Maximum **1 moodboard** per API request (created at `krea.ai/moodboards`).
- Best for batch/campaign consistency (e.g., 20 cohesive product shots); captures mood, palette, texture, and expression across a larger image set.

### Generative Sliders (Independent of `creativity`)
Range **`-100` to `+100`**, neutral **`0`** (implemented as slider LoRAs; adjust one at a time with fixed prompt):
- Clean design / icons / editorial illustration: `complexity: -60`, `movement: 0`, `intensity: 0`.
- Cinematic / fashion / character work: `intensity: +60`, `movement: +30`.
- Expressive dense worlds: positive `intensity`, `complexity`, and `movement`.
- Exploration: enable **Random mode** on web UI to vary all three per render.

### Hosted Image-to-Image
- Pass `image_url` + `strength` (`0` keeps input image, `1` replaces it, default `0.99`).

## 5. LoRAs & Reference-Image Conditioning

- **Official rule:** **TRAIN on Raw, RUN on Turbo** (tools: Diffusers, Ostris AI Toolkit, Fal, Kohya `musubi tuner`).
- **9 official style LoRAs** (`Comfy-Org/Krea-2/loras`, e.g., `krea2_darkbrush.safetensors` trigger `"monochrome ink wash style"`, `neondrip`, `dotmatrix`): ComfyUI strength **`0.8–1.0`**; hosted API `styles` array supports **`-2` to `2`**.
- **Character consistency (vision reference):** Attach one clean single-pose image and open with `Keep the same from Picture 1:`. In InvokeAI, references reach Krea 2 twice: (1) Qwen3-VL vision encoder (scaled down above ~384x384 px area, shortest side >= 28 px, 32 px cells, floor 65,536 px; GGUF encoders require a separate Vision Tower), and (2) VAE clean image tokens (scaled above ~1 MP, sides rounded to multiples of 16 px).

## 6. ComfyUI Prompt Weighting (`Krea2PromptWeight` / `ComfyUI-krea2-negpip`)

Krea 2 **ignores native SD `(word:1.3)` syntax**. For attention-value scaling inside Qwen3-VL without CFG, use `Krea2PromptWeight` (`ComfyUI-KJNodes`):

- **Critical wiring:** Connect **both** the patched `MODEL` output and `CONDITIONING` output to the sampler — missing `MODEL` makes weights silently do nothing.
- **No nesting:** `(a (b:2):1.5)` or misplaced colons/parens trigger parse errors. Adjacent phrases like `(smirking:3)(one brow raised:2)` are valid.
- **Ranges:**
  - `1.1–3.0`: Forceful emphasis (`3.0` is already very strong).
  - `0.1–0.9`: De-emphasis without deletion (e.g., `(fog:0.4)`).
  - `> 3.0`: Breaks renderer (artifacts, contrast blowout, color distortion).
  - `-0.1 to -5.0`: **Inversion, not deletion** — `(dark aesthetics:-3)` brightens; `(face close to the lens:-3)` pushes back; `(anime:-2)` shifts toward photographic opposite. Start at `-1`, practical floor `-5`.
- **Global `strength` knob:** Dial to `0.6–0.8` to tame an over-driven prompt faster than retuning individual weights.

# LTX-2.3 Parameters, Grid Values, and Negative Prompts

Reference guide for technical constraints, guidance parameters, negative prompt presets, and known prompt-enhancer traps in Lightricks LTX-2.3.

## 1. Resolution and Frame Grid (24 fps Native)

LTX-2.3 does not include a duration head. Pipelines require explicit `num_frames`, width, and height.

- **Width and height:** Always divisible by 32. Non-divisible values (such as exact `720` or `1080`) get padded with `-1` and cropped, or rounded in ComfyUI workflows (`720` rounded to `704`).
  - Compact landscape test: `768x512` (24 x 16)
  - HD-adjacent landscape: `1280x704` (40 x 22) or `1280x736` (40 x 23)
  - Native vertical 9:16: `704x1280` (22 x 40), `1056x1920` (33 x 60), or `1088x1920` (34 x 60)
- **Frame counts (`num_frames = 8k + 1`, duration = `frames / 24`):**
  - `49` frames = 2.04s (fast I2V test)
  - `81` frames = 3.38s (recommended starter)
  - `97` frames = 4.04s
  - `121` frames = 5.04s (Diffusers / LTX-2.3 default)
  - `193` frames = 8.04s
  - `241` frames = 10.04s
- **Text sequence default:** `max_sequence_length = 1024` tokens in Diffusers and vLLM-Omni. Stay well below this limit so long prompts are not truncated.

## 2. Checkpoints and Step Schedules

- **`ltx-2.3-22b-dev` (bf16, trainable):** 20 to 50 steps (Diffusers default: 30; 20 to 30 with gradient estimation). Full CFG active.
- **`ltx-2.3-22b-distilled` and `distilled-1.1`:** Fixed `DISTILLED_SIGMA_VALUES` schedule at **`CFG=1.0`** (8 steps single-stage; 8 steps stage 1 + 4 steps stage 2 in `DistilledPipeline`). `distilled-1.1` updates the aesthetic profile and audio quality (also available as `distilled-lora-384-1.1`).
- **Two-stage pipelines:** Require a spatial upscaler (`x2-1.1`, `x2-1.0`, or `x1.5-1.0`) plus `distilled-lora-384-1.1`.
- **FP8 quantization:** Official FP8 variants (`fp8-cast` / `fp8-scaled-mm` on Hopper+); 24 GB VRAM is commonly cited as a baseline for local runs.
- **LTX-2.3 vs. LTX-2.5 compatibility:** Base checkpoints and text encoders (Gemma 3 vs. Gemma 4) are not interchangeable. LTX-2.3 LoRAs generally carry forward to LTX-2.5, whereas older LTX-2.0 LoRAs are recommended to be retrained for the 2.3 latent space (though community testers report partial results at strongly reduced strength).

## 3. MultiModalGuiderParams (Local Pipelines Only)

`cfg_scale`, `stg_scale`, and `rescale_scale` are **not exposed** in the hosted REST API (`ltx-2-3-fast` / `ltx-2-3-pro`).

| Parameter | Video Default | Audio Default | Typical Range | Effect & Caution |
|---|---|---|---|---|
| `cfg_scale` | `3.0` | `7.0` | Video `2.0-5.0` | Prompt adherence; `1.0` disables CFG (required for `distilled`) |
| `stg_scale` | `1.0` | `1.0` | `0.5-1.5` (`0.0` off) | Spatio-Temporal Guidance; reduces camera and identity drift |
| `stg_blocks` | `[29]` | `[29]` | `[]` to disable | Perturbed transformer block index; do not pass `[]` in OpenVINO when `stg_scale > 0` |
| `rescale_scale` | `0.7` | `0.7` | `0.5-0.7` (`0.0` off) | Prevents oversaturation and harsh contrast under high CFG |
| `modality_scale` | `3.0` (AV) / `1.0` (V) | `3.0` | `1.0` off; `3.0` AV sync | Enforces alignment between audio and video streams |

**Interaction rules:**
- Do not combine high `cfg_scale` and high `stg_scale`, as both push away from the unconditional prediction and cause oversaturation or artifacts.
- Alternative HQ profile reported by PotionUI: `stg_scale=0.0`, `rescale_scale=0.45` (video) and `1.0` (audio).
- In official ComfyUI LTX-2.3 workflow templates (such as `video_ltx2_3_t2v.json`), `CFGGuider` ships at `cfg = 1`, which leaves wired negative prompt boxes inactive unless replaced or paired with `LTX2_NAG` (ComfyUI-KJNodes).

## 4. Curated Negative Prompt Presets

Only active when `CFG > 1.0` (or when routed through `LTX2_NAG` at `CFG=1.0`).

**Standard (Visual / Quality / Anatomy - Lightricks snapshot & ComfyUI):**
```text
blurry, out of focus, overexposed, underexposed, low contrast, washed out colors, excessive noise, grainy texture, poor lighting, flickering, motion blur, distorted proportions, unnatural skin tones, deformed facial features, asymmetrical face, missing facial features, extra limbs, disfigured hands, wrong hand count, artifacts around text
```

*(Note: Newer `ltx_pipelines/utils/constants.py` branches also prepend `has_subtitles, has_blurbox` when subtitle suppression is needed.)*

**Audio / Timing / Camera Extension (DiffSynth-Studio):**
```text
off-sync audio, incorrect dialogue, added dialogue, repetitive speech, jittery movement, awkward pauses, incorrect timing, unnatural transitions, inconsistent framing, tilted camera, flat lighting, inconsistent tone, cinematic oversaturation, stylized filters, or AI artifacts
```

**Compact Fast-Test Preset:**
```text
blurry motion, flickering, frozen frames, watermark, inconsistent lighting
```

**Anime2Real Workflow Preset:**
```text
pc game, console game, video game, ugly, 3d render, photo, still, static, slow
```

## 5. Known Prompt-Enhancer Traps

- **ComfyUI `TextGenerateLTX2Prompt` cafe bug:** Hardcoded few-shot examples in `comfy_extras/nodes_textgen.py` depict a cafe ("Two cappuccinos ready!" in I2V, coffee shop phone call in T2V). Gemma routinely copies baristas, coffee, and spoken lines into unrelated scenes even when explicitly forbidden. Fix: bypass/disable the node for authored prompts, or replace the hardcoded examples with a neutral silent nature scene.
- **`ltx-core` right-padding loop bug (pre-v1.2.0):** Prior to v1.2.0, `_pad_inputs_for_attention_alignment()` padded decoder-only Gemma inputs on the right, triggering garbage loop outputs (Issue #270). Fixed via left-padding in v1.2.0.
- **Silent flag drop & latency:** Do not enable `--enhance-prompt` on direct API requests or already complete LTX-2.3 prompts; reserve it only for rough ideas or raw third-party prompts.
- **Legacy system prompts:** Older generic filenames (`gemma_t2v_system_prompt.txt`, `gemma_i2v_system_prompt.txt`) were replaced in later repo releases with family-specific `gemma3_*` / `gemma4_*` files.

## 6. Community Audio & Subtitle Workarounds

- **Burned-in subtitles during dialogue:** Confirm zero occurrences of `subtitle`, `caption`, `text`, `title`, or `overlay` in the positive prompt. Try switching from quotes to colon syntax (`She says: ...`), enable `LTX2_NAG` (ComfyUI-KJNodes), or switch to external TTS + `IA2V`.
- **Unwanted speech in silent I2V:** Remove negated vocal terms from the positive prompt and describe closed lips + concrete room tone. Hardware/node fallbacks include bypassing the audio path via `LTXV Lora Loader Advanced`, lowering audio compression (from ~33 toward ~20), or using a silent audio latent with post-hoc foley (e.g., MMAudio).
- **Audio-sync offset:** For `IA2V`/`A2Vid` runs where lip-sync lands slightly early/late, prepend 100 ms of silence to the input audio clip.

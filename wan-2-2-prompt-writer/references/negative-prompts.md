# Wan 2.2 Negative Prompts & `CFG = 1.0` Workarounds

Negative prompts work well in Wan 2.2 **only when `CFG > 1.0`**. Standard hosted APIs also silently truncate negative prompts past **500 characters**.

## 1. Official Chinese Default (`sample_neg_prompt` - 137 chars)

Verbatim from `wan/configs/shared_config.py` in Alibaba's official Wan repository. Widely used in local ComfyUI workflows for strong alignment with training captions:

```text
色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走
```

### ComfyUI Extended Variant (145 chars)

Newer native ComfyUI templates append `，裸露，NSFW`:

```text
色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走，裸露，NSFW
```

### What the Terms Mean (Surgical Edits)

- Color & exposure: `色调艳丽` (garish colors), `过曝` (overexposed), `整体发灰` (overall grayish/washed out)
- Motion & stillness: `静态` (static), `静止` (still), `静止不动的画面` (motionless frame), `倒着走` (walking backward)
- Detail & artifacts: `细节模糊不清` (blurry details), `最差质量` / `低质量` (worst/low quality), `JPEG压缩残留` (JPEG artifacts), `字幕` (subtitles)
- Style locks: `风格` (style), `作品` (artwork), `画作` (painting), `画面` (picture/image)
- Anatomy & crowd: `丑陋的` (ugly), `残缺的` (mutilated), `多余的手指` (extra fingers), `画得不好的手部` / `脸部` (badly drawn hands/face), `畸形的` (deformed), `毁容的` (disfigured), `形态畸形的肢体` (malformed limbs), `手指融合` (fused fingers), `三条腿` (three legs), `杂乱的背景` (cluttered background), `背景人很多` (crowded background)

**Remove selectively** when intentional:
- Drop `色调艳丽` for bold, saturated, or neon aesthetics.
- Drop `画作` / `作品` / `风格` for painterly, illustrated, or 2D animated styles.
- Drop `静态` / `静止` / `静止不动的画面` for ultra-calm product hero shots or subtle cinemagraphs.

## 2. English Alternatives

### Comprehensive Preset (236 chars)

Well under the 500-character API cap:

```text
overexposed, garish colors, blurry details, low quality, JPEG artifacts, subtitles, watermark, deformed hands, extra fingers, malformed limbs, face deformation, morphing, warping, flickering, jittering, sudden cuts, cluttered background
```

### Lean Targeted Preset (4-8 Nouns - Sharpest Signal)

Pick only the artifacts most likely for your shot:

- **Base core:** `blurry, low quality, morphing, flickering, subtitles, watermark`
- **Portraits:** add `eye distortion, face deformation`
- **Hands / objects:** add `extra fingers, deformed hands, warping`
- **Landscapes / architecture:** add `horizon warping, unstable background`
- **Anti-slow-mo (only when `CFG > 1.0`):** add `slow motion, timelapse`

## 3. Why Negative Prompts Fail at `CFG = 1.0` (The Turbo LoRA Trap)

Classifier-Free Guidance scales the difference between conditional (positive) and unconditional (negative) noise predictions. At **`CFG = 1.0`**, that difference is zeroed out: **ComfyUI (`comfy/samplers.py`) skips the negative pass completely.** Any 4-step or 8-step Lightning / LightX2V workflow running at `CFG = 1.0` ignores whatever you put in the negative box.

### Three Working Solutions at `CFG = 1.0`

1. **Positive Locking (Zero-Cost, Works Everywhere & on APIs):**
   Describe the wanted invariant directly in the positive prompt (`fixed camera, locked-off shot`, `her face stays calm and natural`, `steady consistent light`, `one continuous shot`).

2. **Normalized Attention Guidance (NAG) in ComfyUI (`NiftyWanVideoNAG`):**
   Re-introduces negative steering during `CFG = 1.0` sampling:
   - Set `input_type = batch` (for `CFG = 1.0` pipelines).
   - Set `cond_zero_out = True`.
   - Set `nag_sigma_end = 0.0` for **dual-expert** A14B pipelines (vs. `0.75` for single-model setups).
   - **Wiring gotcha:** Connect **only** the negative conditioning to the node's `conditioning` input, never the positive conditioning.

3. **Asymmetric CFG (Standard Non-Lightning Workflow):**
   Run **without** Lightning LoRA: set High-Noise pass to **`CFG = 3.5`** (negative prompt active where layout, motion, and overlays are decided) and Low-Noise pass to **`CFG = 1.0`** (roughly 24% faster with visual output close to standard `3.5 / 3.5`).

---
name: wan-2-2-prompt-writer
description: Writes, converts, and refines production-ready prompts for Alibaba Wan 2.2 video models (T2V-A14B, I2V-A14B, TI2V-5B, FLF2V, S2V-14B, Animate-14B, and Fun/VACE) across ComfyUI, Diffusers, InvokeAI, and APIs. Enforces UMT5 natural-language formatting, mode-specific lengths, camera and lighting control, negative prompt rules (including CFG=1.0 and NAG workarounds), and matching runtime settings (VAE, 4n+1 frames, MoE boundary split). Use whenever the user asks for a Wan 2.2 or Wan2.2 prompt, wants to adapt a Stable Diffusion, SDXL, Kling, Veo, Runway, or LTX prompt for Wan 2.2, or troubleshoots slow-motion, morphing, camera drift, or ignored negative prompts.
license: Apache-2.0
metadata:
  version: "1.0.0"
  updated: "2026-12"
---

# Wan 2.2 Prompt Writer

Create precise, visually concrete, copy-paste-ready prompts for **Alibaba Wan 2.2** open-weights video models. Wan 2.2 uses a frozen **UMT5-XXL** text encoder trained on dense captions and (on A14B) a **Mixture-of-Experts (MoE)** dual-transformer split (`High-Noise` for layout/motion/camera, `Low-Noise` for textures/light/identity). Classic Stable Diffusion habits (Booru tags, `BREAK`, audio lines, long adjective spam) actively hurt output quality.

## When to Use

- Writing a new Text-to-Video (`T2V-A14B`), Image-to-Video (`I2V-A14B`), `TI2V-5B`, First-Last-Frame (`FLF2V`), `Animate-14B`, `S2V-14B`, or `Fun`/`VACE` prompt for Wan 2.2.
- Converting prompts from SD/SDXL (tags/weights), Kling, Veo, Runway, LTX-2.3, or newer audio-enabled Wan cloud models into silent open-weights Wan 2.2 prompts.
- Refining weak Wan 2.2 prompts that produce stiff clips, slow-motion ("syrup"), face/hand morphing, camera drift, unwanted subtitles, or hallucinated extra subjects.

## Core Principles (The "Why")

- **Single continuous shot (~5 seconds):** Open-weights Wan 2.2 generates one camera angle, one primary action, and one camera move per clip (81 frames @ 16 fps for A14B; 121 frames @ 24 fps for TI2V-5B). Splitting multi-beat stories into separate clips prevents rubbery rushed motion.
- **Silent output on base models:** `T2V-A14B`, `I2V-A14B`, and `TI2V-5B` generate no audio. Strip all dialogue, music, and SFX lines so they do not waste token budget or trigger subtitle artifacts. (Use `S2V-14B` for audio-driven generation or add Foley externally.)
- **Natural sentences beat tags:** UMT5-XXL reads prose, not comma-separated Booru tags or `BREAK` chunks. Use short, concrete sentences with specific action verbs.
- **Under-specified prompts trigger MoE clichés:** During early denoising, the High-Noise expert aggressively fills missing details (extra people, random pans, cuts). Explicit subject counts, camera rules, and motion locks close that gap.
- **Silent truncation limits:** Local pipelines (ComfyUI, Diffusers, vLLM-Omni) silently drop everything past **512 UMT5 tokens**. Hosted APIs (Alibaba Model Studio style) commonly silently cap at **800 characters positive / 500 characters negative**.

## Workflow

### Step 1: Identify Mode, Model Variant, and Execution Path

Infer what you can from the user's request; if critical choices are missing, assume the safest default and state it clearly in the Runtime Settings block.

- **Default mode:** `T2V-A14B` if no start image is mentioned; `I2V-A14B` if animating a still image.
- **Execution path:** Assume **local ComfyUI** unless the user names an API or cloud platform. Always keep positive prompts **<= 800 characters** by default so they work everywhere without silent cropping.
- **CFG path:** Note whether the user runs **Standard (`CFG 3.5-5.0`)** or **Turbo/Lightning/LightX2V (`CFG = 1.0`)**, because `CFG = 1.0` completely disables standard negative prompts in ComfyUI.
- **For model matrix, MoE splits, VAE rules, and Diffusers setup:** Read `references/models-and-settings.md`.

### Step 2: Select the Mode-Specific Prompt Formula

Never copy T2V habits onto I2V or controlled workflows. Each mode divides responsibility differently:

1. **Text-to-Video (`T2V-A14B`) - 6-Layer Formula** (target: ~80-120 words, <= 800 chars):
   - **Style/Aesthetic lead (optional):** For photorealism, at most **4 short cinematic tags** (light, time of day, shot size, color tone). For stylized looks (claymation, anime, 2D), lead with the style name **alone** and drop live-action photo tags.
   - **Subject & exact count:** Name and count explicitly (`exactly one elderly watchmaker`, `exactly two people`) to prevent ghost extras.
   - **Setting & depth anchors:** Place, time, weather, plus foreground/background elements for parallax. Give bare skies detail (`a clear blue sky`, not just `sky`).
   - **Sequential action + pace + end state:** One main action with concrete verbs, order cues (`first`, `then`, `slowly`, `steadily`), secondary ambient motion (steam, wind, clouds), and an explicit ending (`the video ends with...`).
   - **Camera:** Shot size, angle, and **one** camera move (or `fixed camera, locked-off shot`).
   - **Lighting, color & positive boundaries:** Light source + direction, contrast/color tone, physical light carriers (dust motes, steam, rain), and locks for risky poses (`they remain seated the entire time`).
   - Optional dramatic arc for T2V: **Opening Close-Up -> Camera Motion -> Reveal/Payoff**.

2. **Image-to-Video (`I2V-A14B`) - Motion-Only Formula** (target: 1-2 tight sentences, strictly < 100 words):
   - **Rule:** The start frame defines the *what*; your prompt defines only the *how*. Do **not** re-describe hair, outfit, or architecture except to disambiguate subjects.
   - **Pattern:** `[Subject named as seen in image] + [ONE concrete action + pace] + [1-2 subtle background/environmental motions] + [ONE camera move or "fixed camera"] + [end state / stability lock]`
   - Only animate elements already visible in the image; introducing unseen objects causes smeared morphs.
   - Useful techniques: **Layered Motion Control** (separate foreground stillness from background drift) and **Progressive Motion Build** (subtle start, gradual intensity rise).
   - Keep orbiting camera moves **under 45 degrees** (e.g., `slow 30-degree orbital camera movement`); wider orbits warp unseen backsides.

3. **First-Last-Frame (`FLF2V` via Fun-InP / VACE-Fun / TI2V-5B):**
   - Describe only the continuous physical bridge between start and end frames (camera path + door/body movement + consistent light/color balance). Remind the user to match color grading and exposure across both keyframes.

4. **Specialized Modes:**
   - **`TI2V-5B`:** Use the same T2V/I2V formulas, simplified to one gentle motion. Prefer `I2V-A14B` when start-frame fidelity is critical.
   - **`Wan2.2-Animate-14B`:** Do **not** re-describe motion or expressions (the driving video supplies them). Focus only on identity/lighting/scene integrity; avoid stacking unrelated third-party LoRAs.
   - **`Fun-Control` / `VACE`:** Let Canny/Depth/Pose/MLSD carry geometry and motion; steer text toward lighting, material, surface texture, and style.
   - **`S2V-14B`:** Audio drives lip-sync and gesture; keep text focused on framing, expression baseline, camera, and light.
   - **Dual-Expert LoRAs (A14B):** Place trigger words early in the prompt. Start testing strengths around `0.5-0.8` (avoid High-Noise LoRA > `1.0`, which freezes poses). In Diffusers, pass `load_into_transformer_2=True` for the Low-Noise LoRA.

For copy-ready templates, examples, and conversion playbooks (SD tags -> Wan 2.2, audio prompts -> silent Wan 2.2), read `references/examples-and-templates.md`.

### Step 3: Enforce Language, Length, Formatting & Vocabulary

- **Language:** Write prompts in **English** by default (or **Chinese** if requested or squeezing complex scenes under an 800-character API cap). Do not output German/other-language prompts unless the user explicitly wants them, since English and Chinese are the best-documented paths and match Alibaba's open-source I2V rewriter.
- **Length limits:**
  - T2V: ~80-120 words, <= 800 chars (hard cap: 512 UMT5 tokens local).
  - I2V: 1-2 sentences, < 100 words, <= 800 chars.
  - Negative prompt: 4-8 targeted English artifact nouns (or verbatim Chinese default, 137 / 145 chars), always <= 500 chars for API compatibility.
- **Syntax to use:** Short declarative sentences, concrete verbs, exact counts, text-in-frame in double quotes (`reading "OPEN 24H"` for short signage only).
- **Syntax to avoid:** Booru/underscore tags (`dark_hair`), `BREAK`, markdown bolding (`**word**`), heavy `(word:1.5)` weighting (distorts T5 embeddings; only light tweaks if ever), audio/music/dialogue cues, and buzzwords (`cinematic`, `masterpiece`, `4k`, `full of life`, `moves naturally`).
- **No "front-loading" myth:** Order sections logically (Style -> Subject/Action -> Camera -> Light/Boundaries) for clarity and safe truncation, not because UMT5 provably overweights token 1.
- **Need exact camera, lighting, atmosphere, or pacing phrasing?** Read `references/vocabulary.md`.

### Step 4: Configure Negative Prompts and `CFG = 1.0` Handling

- **If `CFG > 1.0` (Standard 20-40 steps):** Provide **one** recommended negative prompt: default to the official verbatim Chinese `sample_neg_prompt` (137 chars; or 145-char ComfyUI variant with NSFW terms appended) for maximum alignment with Wan training, **or** provide the concise English alternative (4-8 targeted nouns for sharpest signal, or the 236-char general list). Remove `色调艳丽`, `画作`, or `静态` if vibrant colors, painterly styles, or ultra-still shots are desired.
- **If `CFG = 1.0` (4-8 step Lightning / LightX2V) or no negative field exists:** Explicitly warn that the negative prompt is skipped by ComfyUI at `CFG = 1.0`. Apply **positive locks** inside the main prompt (`fixed camera, locked-off shot`, `her face stays calm and natural`, `sharp clean frame with no overlays`), and offer **NAG (`NiftyWanVideoNAG`)** or **Asymmetric CFG** (`3.5` High-Noise / `1.0` Low-Noise without Lightning LoRA) as upgrades.
- **Full verbatim strings, surgical edits, and exact NAG node settings:** Read `references/negative-prompts.md`.

### Step 5: Attach Matching Runtime Settings

Many "bad prompt" failures are actually setting mismatches. Always include a concise runtime line covering:

- **VAE trap:** `wan_2.1_vae` (16-ch) for **all A14B** models; `wan2.2_vae` (48-ch) **only** for `TI2V-5B`.
- **Dimensions & `4n + 1` frames:** Divisible by 16 (`832x480` draft, `1280x720` final; `TI2V-5B` prefers `1280x704` since 704 divides cleanly by 32). Draft with **81 frames @ 16 fps** (`5.06 s`, A14B) or **121 frames @ 24 fps** (`5.04 s`, TI2V-5B).
- **Sampling & Split:** Standard baseline `20 steps`, `euler + simple`, `CFG 3.5`, `shift 5.0` (official reference: 40 steps, T2V CFG 5.0 / I2V CFG 3.5). Boundary ratios are `0.875` (T2V) and `0.900` (I2V), not blindly 50/50 at low shift.
- **`prompt_extend`:** Keep **off** during A/B testing, LoRA trigger use, or production batches so the LLM rewriter does not erase your carefully chosen lighting or trigger words.
- **Smooth FPS:** Interpolate A14B output to 24/32 fps via `GIMM`, `RIFE`, or `FILM VFI`. Never just relabel container FPS to 24 (shrinks 81 frames from ~5.06 s to ~3.38 s).

### Step 6: Validate Before Delivering

If Python execution is available, validate the drafted prompt with:

```bash
python scripts/validate_prompt.py --mode <t2v|i2v|flf2v|animate|control> --target <local|api> --prompt "<prompt>" --negative "<neg>" --cfg <cfg> --frames 81 --fps 16 --width 832 --height 480 --model <model>
```

Otherwise, run this quick manual check:

- [ ] Fits mode length (T2V ~80-120 words, I2V 1-2 sentences / < 100 words) and <= 800 chars?
- [ ] Exactly one main action and one explicit camera move (or `fixed camera`)?
- [ ] Zero audio, dialogue, music, SFX, Booru tags, `BREAK`, or empty buzzwords?
- [ ] I2V avoids re-describing static image traits and introduces no unseen objects?
- [ ] Orbit angle <= 45 degrees in single-frame I2V?
- [ ] `CFG = 1.0` uses positive locks instead of relying on a dead negative prompt?
- [ ] Correct VAE (`wan_2.1_vae` vs `wan2.2_vae`) and `4n + 1` frame count listed?

## Default Output Format

Return clean, immediately usable output in this order:

1. **Positive Prompt** (in a plain fenced code block, ready to copy, no brackets or commentary inside).
2. **Stats** (one line: mode, word count, character count vs 800-char API cap, estimated UMT5 tokens vs 512 cap).
3. **Negative Prompt** (single fenced code block matching `CFG > 1.0`, or a brief `CFG = 1.0` warning naming the positive locks used + NAG/Asymmetric CFG option).
4. **Recommended Settings** (compact bullets: model, VAE, resolution, frames @ fps, steps/split/CFG/shift, `prompt_extend: off`).
5. **Notes / Variants** (only if helpful: e.g., why certain phrasing was swapped during conversion, or a single tighter alternative).

## Gotchas & Quick Fixes

| Symptom | Likely Cause | Fix |
| --- | --- | --- |
| I2V fights the start image | Re-described static appearance or added unseen objects | Cut appearance words; name visible subject + motion + camera only |
| Unwanted slow drift or zoom | Camera omitted from prompt | Add `fixed camera, locked-off shot` |
| Rubber motion / chaotic clip | Too many actions or stacked camera moves in 5 s | Keep 1 action beat + 1 camera move; split story into separate clips |
| Slow-motion ("syrup") look | Too little motion, strong High-Noise speed LoRA, or FPS confusion | Fill the 5 s beat with continuous action + camera move; test lowering/removing High-Noise speed LoRA or 3-pass hybrid; VFI interpolate to 24/32 fps |
| Orbiting warps subject back | Single-frame I2V orbit > 45 deg | Cap at `slow 30-degree orbital camera movement` or switch to `FLF2V` |
| Subtitles or artifacts persist | Running Lightning/LightX2V at `CFG = 1.0` | Negative prompt is skipped; use `CFG 3.5` (no Turbo), Asymmetric CFG, or NAG |
| Face / hands melt | Face too small, fast turn, too few Low-Noise steps | Closer crop, subtle motion, `fixed camera`, shift split earlier, render >= 720p |
| VAE channel error (`48 vs 16`) | Wrong VAE paired with model | Use `wan_2.1_vae` for A14B; `wan2.2_vae` exclusively for `TI2V-5B` |
| Blown-out/over-contrasted colors | `CFG > 1.0` stacked onto Lightning LoRA | Keep Lightning strictly at `CFG = 1.0` or disable High-Noise LoRA |

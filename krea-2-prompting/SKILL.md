---
name: krea-2-prompting
description: Writes, expands, converts, and debugs text-to-image prompts for Krea 2 (Raw, Turbo, Medium, Large, and Medium Turbo) across hosted Krea web/API and local open-weights tools including ComfyUI, Diffusers, InvokeAI, and SGLang. Use when authoring Krea 2 prompts, expanding short ideas into full descriptions, converting booru tags or SD/FLUX prompts into Qwen3-VL natural language, structuring JSON or 12-field pose blocks, pairing prompts with style references, moodboards, LoRAs, Generative Sliders, or Krea2PromptWeight syntax, or troubleshooting Krea 2 framing, artifacts, and text rendering.
license: MIT
metadata:
  target-model: "krea-2"
  version: "1.0.0"
---

# Krea 2 Prompting

Write clear, grounded, English prompts tailored to Krea 2's Qwen3-VL text encoder and aesthetic-first DiT architecture, paired with exact settings for the user's target runtime.

## Core Mental Model

- **Language model, not CLIP:** Qwen3-VL parses full English sentences and structured prose far better than flat comma tag piles. Treat every prompt as a visual brief describing what is visible, how elements relate, how light hits materials, and what camera captures it.
- **Unopinionated aesthetics:** Krea 2 was pretrained without aesthetic-score oversampling and without synthetic images, so it honors raw, grainy, flat, lo-fi, or imperfect aesthetics instead of polishing everything into glossy stock visuals.
- **Hosted vs. open weights:** Hosted Krea web/API runs a separate prompt expander controlled by `creativity` (`raw`, `low`, `medium`, `high`). Local open-weights checkpoints (`Raw` and `Turbo`) do not — short vague prompts there collapse toward default centered compositions instead of exploring.
- **Token ceiling:** Reference code (`encoder.py`) and Diffusers truncate at **512 tokens** (~375 English words at ~1.36 tokens/word). Keep production prompts under **300 words** for safety margin.

## Step-by-Step Workflow

1. **Classify the request and target runtime**
   - Identify whether the user wants: (a) a new prompt, (b) faithful expansion of a short seed idea, (c) conversion from booru tags / SD / FLUX syntax, (d) prompt + style-reference/moodboard/LoRA pairing, or (e) debugging a bad render.
   - Identify the target variant and backend: Hosted (`medium-turbo`, `medium`, `large`) vs. Open Weights (`Krea-2-Turbo`, `Krea-2-Raw`) and UI/library (Krea web, Krea API, ComfyUI, Diffusers, official CLI, SGLang, InvokeAI). If unspecified, default to **local Krea 2 Turbo (ComfyUI settings)** and note how to adapt for hosted API.
   - **Flag out-of-scope tasks immediately:** Krea 2 Raw/Turbo open weights are text-to-image only (not native editors — suggest Krea 3, Qwen-Image-Edit, or FLUX.2 for precision edits). For long paragraph typography or strict vector/SVG assets, note that specialized models (Ideogram 4.0, GPT-Image 2, Nano Banana, Recraft v4.1) outperform Krea 2.

2. **Choose the right format and length**
   - **Natural-language prose (default):** Best for candid, unposed moments, lighting, and multi-subject relationships.
   - **Structured JSON:** Use when the user asks for pipelines or field-based control (also preserves candid motion).
   - **Labelled blocks (`Subject:` / `Style:` / `Influenced by:` or 8-block + 12-field pose):** Load `references/templates-and-styles.md` when doing style swaps, wildcards, complex body poses, printmaking, lo-fi/VHS, horror, or typography.
   - **Comma stacks:** Use only for quick attribute A/B iteration — they bias portraits toward posed, front-facing stances.
   - **Word-count targets:**
     - Hosted exploration (`creativity`: `medium` or `high`): **5–20 words**
     - Concise / paired with strong S-Ref, Moodboard, or LoRA: **30–80 words**
     - Production prose sweet spot (no external style lock): **80–150 words**
     - Complex multi-character scenes or pose schemas: **150–300 words** (hard cap ~375 words / 512 tokens)

3. **Apply word-budget framing and element order**
   - Order decides priority; word count decides pixel share.
   - **Tight portrait:** Lead with subject in rich detail; keep environment to one blurred clause.
   - **Two-thirds / half-body:** Lead with subject + explicit crop (`"framed from head to thighs"`) + contact points (`"hand on desk"`, `"sitting back in chair"`).
   - **Full body / wide shot:** Describe the **environment/space first**, then place the subject with physical floor contact anchors (`"worn boots firmly planted on wet gravel"`). Avoid relying on `"full body shot"` alone.
   - **Lock one camera truth:** Exactly one shot size, one camera angle, one crop, and one matching aspect ratio.

4. **Draft using the Medium-First + Five-Attribute frame**
   - Open sentence 1 with the **explicit medium** (`Candid 35mm photograph`, `Risograph print`, `1990s hand-drawn anime illustration`, etc.) — Krea 2 commits hard to the stated or inferred medium.
   - Explicitly specify all five attributes unless intentionally delegated to a reference image or seed:
     1. **Color palette** (2–3 named colors, or material-driven palette)
     2. **Lighting** (source, direction, quality, shadow behavior)
     3. **Texture & materials** (concrete surface words beat color adjectives alone)
     4. **Framing & lens** (distance, angle, focal length/depth of field)
     5. **Background** (what actually occupies the space)
   - Use this reliable prose skeleton:
     `A [medium/style] of [subject, appearance, and action], set in [environment]. The composition uses [shot size, angle, lens], placing [subject] relative to [frame and anchors]. Light comes from [source, direction, quality] with [shadows and 2-3 color palette]. [Surface textures, material finish, and grain/imperfections].`
   - **When expanding a short prompt:** Follow the 9 faithfulness rules in `references/templates-and-styles.md` (preserve original subjects, actions, colors, spatial layout, and stated medium; do not invent unrequested objects/props; keep reasoning internal; output one cohesive paragraph; lightly polish if already detailed). Note that detailed expansion locks seeds tightly together (trading variety for control).

5. **Handle hard targets cleanly**
   - **Visible text:** Wrap exact words in double quotes (`a neon sign reading "OPEN LATE"`). Keep to **5 words or fewer** on a **flat surface facing the camera**.
   - **Multiple characters:** Give each character their **own sentence** with distinct hair, expression, pose, and top-to-bottom clothing. Explicitly count any element that must appear exactly once.
   - **Reference image / character consistency:** Attach one clean single-pose image and open with `Keep the same from Picture 1:` — let the reference drive identity and proportions while prose sets scene, lighting, and style.
   - **Active S-Refs / Moodboards / LoRAs:** Strip redundant or competing style adjectives from the prompt; keep text focused on content, framing, and light. Load `references/settings-and-controls.md` for strength ranges, sliders, and official LoRAs.
   - **Negative control & weighting:** Never write `no`/`not`/`without` in positive prose (`no people` -> `empty street at dawn`; `no clutter` -> `bare marble countertop`; `not blurry` -> `sharp focus`). Native SD-style `(word:1.3)` is ignored. If the user needs emphasis/inversion in ComfyUI without CFG, use `Krea2PromptWeight` rules from `references/settings-and-controls.md`.

6. **Run the quality gate before replying**
   - Zero legacy buzzwords (`masterpiece`, `best quality`, `8k`, `ultra detailed`, `stunning`, `flawless`, `artistic`, `high quality`, bare `cinematic` or `realistic`).
   - Zero positive-prompt negations.
   - Medium stated first and internally consistent (no `flat vector` + `photorealistic bokeh`).
   - Word order matches requested crop; floor/contact anchors included for full-body shots.
   - Length fits target band and stays well under ~300 words / 512 tokens.
   - Correct CFG convention stated for the backend (`0.0` disables CFG in Diffusers/official CLI; `1.0` disables CFG in ComfyUI/SGLang).
   - If the user asks to fix a broken render or diagnose artifacts, load `references/anti-patterns-and-debugging.md`.

## Output Format

Respond concisely with:
1. **Prompt** — clean, copy-ready block with no meta-commentary or planning wrappers inside it.
2. **Recommended Settings** — compact line or table matching the target runtime (variant, resolution/aspect ratio, steps, CFG matching backend convention, sampler/scheduler, `creativity`, and optional S-Ref/moodboard/slider/LoRA settings).
3. **Word / Token Estimate** — approximate word count and estimated tokens (`words * 1.36`), confirming margin under 512 tokens.
4. **One-Knob Iteration Tip** — one concrete variable to adjust next (e.g., lock seed and swap lighting, move S-Ref strength, or adjust one Generative Slider).

## Worked Examples

### Example 1: Fixing a buzzword portrait (Open Weights Turbo)
- **Bad input:** `Stunning flawless portrait of a woman in a cafe, cozy, 8k, ultra detailed, masterpiece, cinematic.`
- **Good output prompt (90 words, ~122 tokens):**
  `Candid 35mm film photograph of a woman in her early 30s leaning over a small wooden cafe table, eyes crinkled mid-laugh as she wraps both hands around a chipped ceramic espresso cup. Unretouched skin with faint freckles and loose dark hair catching warm late-afternoon sunlight from a street-facing window on the left. Shot on a 50mm lens at f/2.0 with shallow depth of field, dissolving the tiled bistro wall behind her into soft amber shadows. Subtle Kodak Portra grain, muted cream and espresso tones, natural matte highlights.`
- **Settings (ComfyUI Turbo):** `1024x1024` or `896x1152`, `8` steps, `CFG 1.0`, `AG 0.0`, sampler `er_sde`, scheduler `simple`.

### Example 2: Full-body framing + negation rewrite
- **Bad input:** `Full body shot of a hiker in a foggy forest, no people, not blurry.`
- **Good output prompt (84 words, ~114 tokens):**
  `A wide damp trail winds through an empty Pacific Northwest pine forest shrouded in low morning mist, tall cedar trunks framing the left and right edges. Midway down the path, a lone hiker in a faded ochre rain jacket and muddy dark trousers stands in three-quarter view with both worn leather boots firmly planted on wet pine needles and gravel, one hand resting on a trekking pole. Overcast diffused sky, cool slate-green and ochre palette, crisp 28mm documentary photograph with sharp focus.`
- **Settings (Hosted API `krea-2/large`):** `aspect_ratio: "3:2"`, `resolution: "1K"`, `creativity: "raw"` (explicitly set).

---
name: ltx-2-3-prompt-writer
description: Writes and refines production-ready prompts for Lightricks LTX-2.3 (LTX Video 2.3) across T2V, I2V, FLF2V, IA2V/A2Vid, Dub-It, and Retake modes, paired with resolution grids, guidance settings, and negative prompts. Use whenever the user asks for an LTX-2.3, LTX 2.3, or LTX Video prompt, wants to convert a Kling/Seedance/SD prompt for LTX, or troubleshoots unwanted speech, subtitles, or drift.
license: MIT
metadata:
  version: "1.0.0"
  target_model: "Lightricks/LTX-2.3"
  spec: "agentskills.io"
---

# LTX-2.3 Prompt Writer

Generate structured, artifact-resistant prompts and matched technical parameters for Lightricks LTX-2.3 (22B joint audio-visual DiT with a frozen Gemma 3 12B IT text encoder). Output final prompts in English by default (the model's primary training language), keeping foreign-language dialogue verbatim inside the prompt in its original script.

## When to Use

- The user asks to write, improve, or expand a prompt for LTX-2.3, LTX 2.3, or LTX Video 2.3.
- The user wants to adapt prompts written for other generators (Kling, Seedance, Veo, Stable Diffusion tags) into LTX-2.3 format.
- The user requests I2V, FLF2V, IA2V/audio-sync, Dub-It, or Retake prompts for an LTX-2.3 workflow in ComfyUI, Diffusers, LTX Desktop, or the REST API.
- The user wants to fix LTX-2.3 prompt issues such as unwanted speech in silent clips, burned-in subtitles, mannequin-still faces, camera drift, or ignored actions.

## Why LTX-2.3 Prompting Differs

LTX-2.3 is not a Stable Diffusion model. It pairs a Gemma 3 12B LLM encoder (producing separate video and audio conditioning tensors) with a dual-stream DiT that runs bidirectional audio-video cross-attention in every transformer block. Because of this architecture:

- Natural present-tense prose outperforms tag lists because the LLM encoder reads grammar, verbs, and temporal sequence.
- Visual and audio descriptions must describe the exact same scene, or modality guidance creates desync and artifacts.
- Silence in the prompt tends to produce stillness or hallucinated room noise, so micro-motions and room tone should be stated explicitly.

## Workflow

### Step 1: Lock Down Mode, Runtime, Grid, and Audio Intent

Extract these four details from the request. When the user omits any, pick a sensible default and note it in the output:

1. **Mode:** `T2V`, `I2V`, `FLF2V`, `IA2V`/`A2Vid`, `Dub-It`, or `Retake`.
2. **Checkpoint / Runtime:** `dev` (two-stage pipeline, CFG active), `distilled` or `distilled-1.1` (8 steps single-stage or 8+4 two-stage, `CFG=1.0`), ComfyUI, or hosted REST API (`ltx-2-3-fast` / `ltx-2-3-pro`).
3. **Duration & Grid (24 fps native):** LTX-2.3 has no duration head, so frame count must be explicit. Snap width and height to multiples of 32 (for example `1280x704`, `768x512`, `1088x1920`) and `num_frames` to `8k + 1` (`49` = 2.04s, `81` = 3.38s, `97` = 4.04s, `121` = 5.04s default, `193` = 8.04s, `241` = 10.04s).
4. **Audio / Speech:** Spoken dialogue, silent ambient scene, music/foley, or external audio/TTS via `IA2V`.

### Step 2: Choose Structure and Target Length

Match prompt structure and length to clip duration so the model has enough motion to fill the timeline without overloading attention:

1. **Default format (Single-Shot):** Write one single flowing paragraph in the present tense with 1 to 2 clear core actions. Avoid bullet lists, numbered shot lists, tag clouds (`masterpiece, 4k, ultra realistic`), and SD weights (`(word:1.3)`).
2. **Screenplay format (longer dialogue only):** Use brief scene header, speaker cues, acting beats, and short quoted lines in present tense.
3. **Target word count:**
   - **2 to 5s (I2V or quick test):** 4 to 6 sentences (~60 to 120 words).
   - **5 to 8s (T2V single-shot):** 4 to 8 sentences (~100 to 200 words).
   - **8 to 10s (dialogue or multi-beat):** ~200 to 350 words with explicit pause beats (`a brief pause`, `a beat of silence`).
   - Keep comfortable headroom below the `max_sequence_length = 1024` token default used in Diffusers and vLLM-Omni.
4. **Clean foreign prompts:** Strip tag syntax, weight brackets, and multi-cut shot lists before rewriting into LTX-2.3 prose.

### Step 3: Draft Using the Six Core Elements

Write in chronological present tense. For `T2V`, establish framing and style in sentence one; for `I2V`, start immediately with motion after the first frame without contradicting the reference image.

1. **Establish the Shot:** Shot scale and genre look (`wide establishing shot`, `medium close-up`, `macro lens`, film/animation style).
2. **Set the Scene:** One coherent lighting logic, color palette, surface textures, and atmosphere. Match detail density to shot scale (tight close-ups need finer skin, eye, and material detail than wides).
3. **Describe the Action:** Use active present-tense verbs (`walks`, `turns`, `exhales`, `reaches`, `blinks`). Include subtle micro-motions (natural blinks, slight head nods, fabric shift, drifting dust) so faces do not freeze.
4. **Define the Character(s):** Age, hairstyle, clothing, distinguishing traits. Show emotion strictly through visible physical cues, never abstract labels (`sad`, `angry`, `confused`).
5. **Identify Camera Movement(s):** State direction relative to the subject (`slow dolly in`, `camera glides alongside at shoulder height`, `static locked frame`) and describe how the subject is framed at the end of the move. Avoid bare `zoom` (ambiguous zoom-in vs. zoom-out). Keep camera static or slow dolly-in during dialogue close-ups so lip articulation stays readable.
6. **Describe the Audio:** Keep audio strictly aligned with the visuals. Always name `room tone` or ambient bed, plus music or speech (language, accent, timbre, pacing, volume). Break spoken dialogue into short quoted phrases separated by acting directions and pause beats.

Apply mode-specific rules when applicable (see `references/prompt-examples.md` for templates):

- **`I2V`:** Animate forward from the anchor frame; do not cut away from the opening shot.
- **`FLF2V`:** Describe a smooth, physically plausible bridge between start and end frames of identical aspect ratio. If using `valiantcat/LTX-2.3-Transition-LORA`, append trigger word `zhuanchang` at the very end.
- **`IA2V` / `A2Vid`:** Describe performance, posture, lighting, and facial micro-expressions locked to the waveform; do not include conflicting dialogue text. Keep to one speaker per generation.
- **`Dub-It` (`LTX-2.3-22b-IC-LoRA-DubIt`):** Use `[Speaker] is speaking [Language/Accent], saying: "[Dialogue]"` in original script (single speaker; validated for EN, FR, ES, DE, RU). Match syllable length closely to the source audio.
- **`Retake`:** Describe only the corrected action in the target segment plus key continuity anchors (wardrobe, lighting), rather than rewriting the whole scene.

### Step 4: Run Audio, Subtitle, and Negation Hygiene

Because Gemma 3 attends to negated concepts inside positive prompts, removing trigger words prevents artifacts far better than forbidding them:

1. **Strip negations from the positive prompt:** Remove phrases like `no talking`, `no speech`, `no dialogue`, `no subtitles`, `no text`, `no logos`, `no cars`, `nobody`, and `empty`. (Only exception: the official LTX-2.3 Foley LoRA docs end with `No speech is present.`)
2. **Enforce silent clips positively:** Describe `lips gently pressed together`, `calm quiet breathing`, and specific non-vocal ambient sounds (`soft apartment room tone`, `distant wind`, `fabric rustle`).
3. **Prevent subtitle leaks:** Never write `subtitle`, `caption`, `text`, `title`, or `overlay` in the positive prompt. Default to short quoted speech separated by action beats. If the user reports burned-in subtitles in ComfyUI, offer colon syntax (`She says: ...`), `LTX2_NAG` (ComfyUI-KJNodes), or external TTS fed into `IA2V`.
4. **Skip readable text and chaotic physics:** Flag long signage/logos for post-production and keep motion grounded (dancing generally works; complex acrobatics or fast multi-person choreography risk distortion without LoRAs).

### Step 5: Pair Guidance Parameters, Negative Prompt, and Enhancer Advice

Load `references/parameters-and-negatives.md` for full preset tables and grid values. Apply these core rules:

1. **`dev` (local, CFG active):** Recommend Video `cfg_scale=3.0`, `stg_scale=1.0`, `stg_blocks=[29]`, `rescale_scale=0.7`, `modality_scale=3.0` (AV) or `1.0` (video-only); Audio `cfg_scale=7.0`; 20 to 50 steps (30 default). Never push both CFG and STG high simultaneously.
2. **`distilled` / `distilled-1.1` (and ComfyUI templates at `cfg=1.0`):** Specify `CFG=1.0` with `DISTILLED_SIGMA_VALUES` (8 steps single-stage; 8+4 two-stage). Clearly mark standard negative prompts as **inactive at `CFG=1.0`** and point to `LTX2_NAG` (ComfyUI-KJNodes) if suppression is needed.
3. **REST API (`ltx-2-3-fast` / `ltx-2-3-pro`):** Note that `cfg_scale`, `stg_scale`, and `rescale_scale` are unavailable, and do not enable `--enhance-prompt`.
4. **Prompt enhancer warning:** Advise disabling ComfyUI's `TextGenerateLTX2Prompt` node for crafted prompts (its hardcoded cafe example can inject "Two cappuccinos ready!" and unwanted speech) and note that `ltx-core` versions prior to v1.2.0 had a right-padding loop bug.
5. **Iteration discipline:** Recommend the one-variable rule (change one part per run, test on fast/lower-res first, promote winning prompt verbatim to pro/two-stage, and use `Retake` for single broken beats).

### Step 6: Verify Before Outputting

Run this quick checklist silently before replying:

- Single flowing present-tense paragraph (or screenplay style only for multi-beat dialogue), zero tag lists or weights?
- Active verb in every action sentence plus explicit micro-motions where faces are visible?
- Zero abstract emotion labels, zero bare `zoom`, zero conflicting lighting, zero negated unwanted concepts in the positive prompt?
- Audio describes the exact same scene as visuals (with `room tone`)?
- Resolution divisible by 32 and `num_frames = 8k + 1`?
- Negative prompt marked inactive if `CFG=1.0`?

## Output Format

Deliver every response in this exact four-part layout:

1. **Positive Prompt** (copy-ready code block or blockquote, English by default)
2. **Negative Prompt** (matched preset; explicitly state **inactive at CFG=1.0 unless using LTX2_NAG** when targeting `distilled` or `cfg=1` templates)
3. **Recommended Settings** (mode, checkpoint, `WxH`, `Frames` and seconds at 24 fps, steps, and guidance values or API note)
4. **Notes** (at most 3 concise bullets covering mode pitfalls, enhancer status, or iteration/TTS tips)

## Gotchas and Edge Cases

| Request or Symptom | Action |
|---|---|
| User asks for multi-shot hard cuts in one LTX-2.3 prompt | Clarify that native multi-shot cuts belong to LTX-2.5; split into separate single-shot prompts or bridge via `FLF2V`. |
| User asks for LTX-2.5 features (duration head, Gemma 4 enhancer) | State clearly that LTX-2.3 lacks them; set explicit `num_frames` and target the Gemma 3 pipeline. |
| Prompt contains >2 complex sequential actions | Split into 2 to 3 focused clips rather than risking ignored beats or timing collapse. |
| Character talks unexpectedly in silent I2V | Replace every speech word with positive silence cues + room tone; check ComfyUI `TextGenerateLTX2Prompt` cafe bug and audio LoRAs. |
| Subtitles appear on dialogue clips | Ensure no `text`/`subtitle`/`caption` words in positive prompt; suggest colon syntax, `LTX2_NAG`, or TTS + `IA2V`. |

## Examples

**Example 1 - Rough T2V Idea**
Input: "cyberpunk woman rain neon camera zooms in, moody, 5 seconds"

- **Positive Prompt** (112 words):
  `A medium shot frames a woman in her late twenties with cropped wet dark hair and a matte charcoal trench coat standing at a rain-soaked neon street corner at night. Magenta and cyan storefront reflections shimmer across the wet asphalt as fine mist drifts beneath flickering awnings. Slowly she lifts her gaze from the puddle, blinks naturally, exhales a quiet breath, and shifts her weight slightly left. The camera moves steadily closer in a smooth dolly in, finishing on a tight medium close-up with rain beading on her collar and jawline. Ambient audio carries steady rainfall, distant tire hiss on wet pavement, and a low muffled electronic hum from a doorway nearby.`
- **Settings:** `T2V`, `dev`, `1280x704`, `121` frames (5.04s at 24 fps), 30 steps, Video `cfg_scale=3.0` / `stg_scale=1.0` / `stg_blocks=[29]` / `rescale_scale=0.7` / `modality_scale=3.0`, Audio `cfg_scale=7.0`, standard negative prompt preset.

**Example 2 - Silent I2V Portrait**
Input: "Start image: man by window at dawn. No talking, calm vibe, 4s."

- **Positive Prompt** (66 words):
  `The camera holds steadily on the man standing beside the wooden window frame as pale golden morning light brightens slowly across his cheek and sweater. With his lips gently pressed together and calm, quiet breathing, he blinks slowly and tilts his head slightly toward the courtyard outside. Thin dust motes drift through the sunbeam beside him. Soft apartment room tone blends with faint birdsong and distant morning traffic.`

## References

- `references/parameters-and-negatives.md` - Resolution/frame grids, `MultiModalGuiderParams` table, checkpoint steps, negative prompt presets, and enhancer bugs.
- `references/prompt-examples.md` - Ready-to-adapt templates for product hero, dialogue (quote vs. colon), FLF2V, IA2V, Dub-It, Retake, and camera rewrites.

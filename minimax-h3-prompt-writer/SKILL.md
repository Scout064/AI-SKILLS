---
name: minimax-h3-prompt-writer
description: Write, rewrite, and validate production-ready MiniMax H3 (Hailuo 3 / 3.0) video-with-audio generation prompts across T2VA, I2VA, FL2VA, L2VA, and Ref2VA modes. Use whenever the user asks for a MiniMax H3, MMH3, or Hailuo 3 prompt, wants to convert a rough scene idea, storyboard, or older Hailuo 2.3/Runway/Kling/Seedance prompt into H3 format, needs shot timing, native 32 kHz audio layers, dialogue (<d> tags), voiceover, or multi-reference label mapping, or wants to review/debug an H3 prompt.
---

# MiniMax H3 Prompt Writer

Produce structured, camera-ready prompts for **MiniMax H3** (also called Hailuo 3 / 3.0 or Hailuo 03), a unified omni-modal model that generates 24 FPS video and synchronized 32 kHz stereo audio in a single pass. Always treat MiniMax H3 video separately from `MiniMax-H3-Image` (still-image model) and legacy `Hailuo 2.3 / 02` endpoints.

## When to Use

- Writing a new MiniMax H3 prompt from a brief, script, product concept, or shot list.
- Rewriting a rough idea or a prompt written for another model (Hailuo 2.3, Kling, Runway, Seedance, Veo, Sora) into canonical H3 syntax.
- Mapping multiple reference images, videos, or audio clips into `Ref2VA` labels and `retention_analysis`.
- Troubleshooting drift, missing audio, unwanted background music, bad lip-sync, rushed actions, or API rejections (character limits, ratio errors, media caps).

## Core Language Rule

Write all field headers, scene prose, camera directions, soundscapes, and music cues in **English**, even when the user writes in another language (such as German, French, or Chinese). Preserve the original language only inside:

- Spoken dialogue and lyrics wrapped in `<d>[Language] ...</d>`.
- Visible on-screen text (signs, packaging, UI labels, subtitles) wrapped in exact English double quotes `"..."`.

## Workflow

### Step 1: Classify Mode, Model, and Budget

Route to one of the two official schemas based on the user's inputs (never mix them):

- **Base family (`references/base-modes.md`)**: Use when there are no reference videos/audio and no multi-asset editing.
  - `T2VA`: Text only (no images).
  - `I2VA`: One image used as the opening frame (`0.00` s).
  - `FL2VA`: Two images used as opening (`0.00` s) and closing (`S.SS` s) frames.
  - `L2VA`: One image used as the closing frame (`S.SS` s).
- **Full-reference family (`references/ref2va-mode.md`)**: Use for `Ref2VA`, combining reference images/videos/audio, editing an existing clip, continuing a video, or reusing/referencing audio.

Also confirm (or state reasonable defaults for) **duration** (integer `4-15` s; `5-15` s on `MiniMax-H3-Max` / `Max-Turbo`), **target surface** (API `<= 7,000` chars; `MiniMax-H3-Max` `<= 50,000` chars; some third-party web UIs `<= 2,000` chars), and **aspect ratio** (required fixed value on `T2VA`, `Lite`, and `NC`; never `adaptive` there). Load `references/api-and-limits.md` when API parameters, `H3-Context-IR`, `H3-Regenerate-2K`, or media caps matter.

### Step 2: Budget Time Before Writing

Length does not fix an overcrowded timeline; time is the hard constraint. Use this planning heuristic (natural speech runs ~2.5 words/sec; a readable physical beat takes ~2 seconds):

- **4-6 seconds**: 1 shot, 1-2 physical beats, 1 camera move, up to ~10 spoken words.
- **7-10 seconds**: 1-2 shots, 2-4 beats, 1 camera move per shot, up to ~22 spoken words.
- **11-15 seconds**: 2-4 shots (each >= 1.5-2 s), 3-5 beats, up to ~30 spoken words with breathing room at start/end.

If the user's request packs too many actions or lines for the duration, trim or split into multiple clips and briefly explain why.

### Step 3: Draft Using the Exact Schema

#### Option A: Base & Keyframe Modes (Read `references/base-modes.md`)

For `I2VA`, `FL2VA`, or `L2VA`, place the exact alignment sentence on Line 1 followed by one blank line (`T2VA` omits Line 1). Then output the **three core fields** in this exact order, separated by single blank lines:

```text
integrated_multimodal_description: [Shot 1] ...

overall_soundscape: ...

non_diegetic_music: ...
```

Exact alignment templates (`N` = actual last shot index; `S.SS` = duration to exactly 2 decimal places, e.g. `8.00`):

- `I2VA`: `For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced.`
- `FL2VA`: `How the reference pictures align with the target video — Picture 1 (from Shot 1) aligns with the 0.00-second mark of the target video; Picture 2 (from Shot N) aligns with the S.SS-second mark of the target video.`
- `L2VA`: `How the reference pictures align with the target video — <Picture 1> (from [Shot N]) aligns with the S.SS-second mark of the target video.`

#### Option B: Full-Reference Mode `Ref2VA` (Read `references/ref2va-mode.md`)

Output all **six sections** in this exact order:

1. `subject_definitions` (one line per label: `<Subject N>`, `<Picture N>` only for true frame anchors/storyboards, `<Video N>`, `<Audio N>`)
2. `summary` (one short paragraph starting with `[task_type]` prefix; no new labels)
3. `retention_analysis` (one line per defined label using only official visual/audio markers; no `(Sx)` IDs)
4. `detailed_description` (1-2 style sentences before `[Shot 1]`; aim for **350-500 English words** for generation tasks unless dialogue-dense or editing)
5. `overall_soundscape` (1-4 English sentences; ambience and physical/non-verbal sounds; no dialogue)
6. `non_diegetic_music` (1-3 English sentences naming instrumentation, tempo, rhythm, dynamics; or `N/A`)

### Step 4: Apply Shot, Camera, Audio, and Constraint Rules

- **Shots & Cuts**: `[Shot 1]` never has a timestamp. Every cut from `[Shot 2]` onward starts with strictly increasing `At MM:SS.sss,` (e.g., `[Shot 2] At 00:05.000, the camera cuts to...`). Use explicit cut verbs (`the camera cuts to`, `the shot cuts to`, `the shot transitions to`, `the shot changes to`, `the shot switches to`). Skip unrequested dissolves/fades.
- **Camera**: Integrate camera motion as natural English prose using **Movement Type + Amplitude + Speed** (omit amplitude/speed when normal/medium; use `with small/large amplitude` and `at slow/fast speed` when meaningful). Do **not** append legacy bracket tags like `[Zoom In]`, `[Pan]`, or `[static]`. Separate optical zoom (`Zoom In/Out`) from physical movement (`Push In/Pull Out`, `Truck Left/Right`, `Pedestal Up/Down`, `Arc Shot`, `Tracking Shot`). Use one camera idea per shot, or two sequential moves separated by a comma, never conflicting directives.
- **Concrete Visuals**: Describe what the camera sees (lens framing, light source, palette, material texture, motion verbs, exact ending state) rather than buzzwords (`cinematic`, `epic`, `beautiful`, `premium`, `viral`). Commit to one visual style per clip.
- **Audio Layer Separation**:
  - Spoken dialogue / singing (with stable speaker IDs `(S1)`, `(S2)`) and diegetic music (radio, live instrument) go inside the main description field. Silent characters and speakerless background vocals get no `(Sx)` ID.
  - Format dialogue as `<d>[Language] Exact line.</d>`. Keep only `, . ? !` punctuation inside `<d>` (no emojis, tildes, bullets, repeated marks); end complete lines with `.`, `?`, or `!` before `</d>`. Use `[unclear]` for unintelligible source spans, `<scenetrans>` on both sides of cross-cut dialogue, and `<cutoff>` for natural clip-end cutoffs.
  - For off-screen narration, write `says in an off-screen voiceover, <d>[Language] ...</d> while his/her/their lips remain completely closed.`
  - `overall_soundscape`: 1-4 English sentences summarizing ambience, footsteps, weather, impacts, laughter, breathing. Never repeat dialogue. Use `N/A` only for intentional total silence.
  - `non_diegetic_music`: 1-3 English sentences describing instrumentation, tempo, rhythm, and dynamics only (no abstract mood labels). Use `N/A` when no audience-only score is desired.
- **Visible Text**: Quote exact wording, casing, and language in `"..."` (note fade/hold timing if critical).
- **No Official Negative Prompt Field**: Because the official H3 guides have no negative-prompt section, express exclusions as narrow, object-specific positive constraints inside the description (e.g., `"Keep the packaging label sharp and unwarped with no added logos, subtitles, or extra people."`).

### Step 5: Validate Before Returning

Run `scripts/validate_h3_prompt.py` when Python execution is available (pass `--mode`, `--duration`, and `--char-limit` to match the target platform), or verify the checklist in `references/anti-patterns-and-fixes.md`. Fix every ERROR and address meaningful WARNINGs before presenting the prompt.

### Step 6: Deliver Cleanly

Return the ready-to-paste prompt in a single code block with no stray markdown headings, bracketed placeholders, or commentary inside the block. Outside the block, state only the key metadata in 2-4 brief lines: detected mode, target duration (and ratio note if relevant), character/word count vs. limit, and any API reminder (such as setting `extra.prompt_expansion_mode: "disabled"` on `MiniMax-H3-Max` when preserving an exact structured prompt, or checking the 12-file Ref2VA cap).

## Gotchas

- Never put character/wardrobe/style reference images as standalone `<Picture N>` labels in `Ref2VA`; cite them inside `<Subject N>` and reserve `<Picture N>` strictly for concrete frame anchors or storyboards.
- Never add `(Sx)` IDs inside `retention_analysis`, on silent characters, or on music-only background vocals.
- Never copy the spoken words of an `<Audio N>` file when its role is `audio reference` (timbre/rhythm only).
- Never treat an 80-token LoRA dataset-caption cap (e.g., AcademiaSD) as an inference prompt limit.
- Never confuse `MiniMax-H3` video limits (12 mixed files, 7,000 chars) with `MiniMax-H3-Image` (up to 16 reference images, 4K stills) or legacy `Hailuo 2.3` (`prompt_optimizer`, 2,000 chars, `[Zoom In]` tags).
- When the user asks for 2K video via API, remind them that base open-weight generation outputs 768P and 2K runs through `H3-Regenerate-2K` using the exact same final prompt, all original references, and `role=base_video` (with an audio track present).

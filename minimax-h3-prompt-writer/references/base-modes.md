# Base & Keyframe Modes Reference (`T2VA`, `I2VA`, `FL2VA`, `L2VA`)

Use this guide whenever the task uses zero, one, or two keyframe images with no reference videos or audio.

## 1. Mode Selection

- **T2VA (Text-to-Video + Audio)**: Build the full audiovisual timeline from text alone. Requires subject appearance + scene + action + style + sound (short 1-line prompts under-specify the model).
- **I2VA (Image-to-Video + Audio, First Frame)**: Anchor at `0.00` seconds on `<Picture 1>` and develop forward (`anchor -> action onset -> continuous development -> end state`). Do not waste words re-describing every static pixel already visible in `<Picture 1>`; focus on motion, camera path, sound, and stability.
- **FL2VA (First-and-Last-Frame-to-Video + Audio)**: Connect `Picture 1` (`0.00` s) to `Picture 2` (`S.SS` s) with one continuous physical transition path. Do not invent static descriptions of both images or extra camera cuts unless requested.
- **L2VA (Last-Frame-to-Video + Audio)**: Infer a plausible earlier state and converge smoothly into `<Picture 1>` at `S.SS` seconds.

## 2. Exact Prompt Structure

### Part 1: Alignment Instruction (Line 1, followed by ONE blank line)

`T2VA` has **no** alignment line and starts directly with `integrated_multimodal_description:`.

`I2VA`:

```text
For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced.
```

`FL2VA` (note: official `base-en.txt` omits angle/square brackets around `Picture 1`, `Picture 2`, and `Shot N` here):

```text
How the reference pictures align with the target video — Picture 1 (from Shot 1) aligns with the 0.00-second mark of the target video; Picture 2 (from Shot N) aligns with the S.SS-second mark of the target video.
```

`L2VA`:

```text
How the reference pictures align with the target video — <Picture 1> (from [Shot N]) aligns with the S.SS-second mark of the target video.
```

Placeholder rules:
- `N` = actual index of the final shot (`1` for a single unbroken shot; `2` for a 2-shot clip, etc.).
- `S.SS` = exact clip duration formatted to two decimal places (`6.00`, `8.00`, `15.00`), matching the API `duration` integer.

### Part 2: Three Core Fields (exact names, exact order, blank line between each)

```text
integrated_multimodal_description: [Shot 1] ...

overall_soundscape: ...

non_diegetic_music: ...
```

| Field | Content | Target Length |
| --- | --- | --- |
| `integrated_multimodal_description` | Style, composition, subjects, scene, chronological actions, camera moves, speakers `(S1)` / `<d>` dialogue, singing, diegetic audio, visible text `"..."`, positive constraints | Scales with duration (official examples ~80-100 words for 1-2 shots; longer when rich detail or multiple beats are needed) |
| `overall_soundscape` | Single paragraph summarizing ambience, room tone, weather, footsteps, impacts, and non-verbal human sounds (breathing, laughter, gasps). Never repeat dialogue or lyrics. `N/A` only for intentional complete silence. | **1-4 English sentences** |
| `non_diegetic_music` | Audience-only score: instrumentation, tempo, rhythm, and dynamics only. **No abstract mood words.** `N/A` when no background music is wanted. | **1-3 English sentences** (or `N/A`) |

## 3. Shots and Cut Notation

- `[Shot 1]` **never** takes a timestamp.
- From `[Shot 2]` onward, start every cut with strictly increasing millisecond timestamps: `[Shot N] At MM:SS.sss, ...` (e.g., `[Shot 2] At 00:05.000, the camera cuts to...`).
- Preferred cut verbs: `the camera cuts to`, `the shot cuts to`, `the shot transitions to`, `the shot changes to`, `the shot switches to`.
- Avoid unrequested `cross-dissolve`, `fade`, or `wipe` transitions.
- Name the new shot size and established subject on every cut to preserve facial/object identity across shots.
- Single-shot vs. multi-shot: use `[Shot 1]` alone for `FL2VA`, `L2VA`, 4-6 s clips, or maximum edit control; use 2-4 shots with `MM:SS.sss` cuts for 8-15 s narrative/product sequences where framing or location genuinely changes.

## 4. Camera Vocabulary (Natural English Only)

Embed camera motion as natural prose using **`Movement Type + Amplitude + Speed`**. Omit amplitude/speed when normal/medium; add `with small amplitude` / `with large amplitude` and `at slow speed` / `at fast speed` when meaningful. Never append legacy bracket tags like `[Zoom In]`, `[Pan Left]`, or `[static]`.

| Term | Mechanic | Category | Example Sentence |
| --- | --- | --- | --- |
| `Zoom In` / `Zoom Out` | Focal length changes; body stays fixed | Optical | `The camera zooms in with small amplitude at slow speed toward the letter.` |
| `Push In` / `Pull Out` | Entire camera moves forward or backward | Physical | `The camera pushes in at slow speed toward the baker's hands.` |
| `Pan Left` / `Pan Right` | Fixed base, horizontal rotation | Rotation | `The camera pans right with large amplitude across the harbor.` |
| `Truck Left` / `Truck Right` | Entire camera moves laterally | Physical | `The camera trucks right with small amplitude at slow speed past the counter.` |
| `Tilt Up` / `Tilt Down` | Fixed base, vertical rotation | Rotation | `The camera tilts up from the mug to her steady gaze.` |
| `Pedestal Up` / `Pedestal Down` | Entire camera rises or lowers vertically | Physical | `The camera pedestals down at slow speed to table height.` |
| `Arc Shot` | Curved move around the subject | Physical | `The camera executes an arc shot with small amplitude at slow speed around the sneaker.` |
| `Tracking Shot` | Follows a moving subject through space | Physical | `A tracking shot follows the cyclist down the wet street.` |
| `Static Shot` | Camera and lens locked completely still | Fixed | `A static shot frames the storefront in centered symmetry.` |
| `Shake Slightly` / `Shake Strongly` | Subtle or forceful vibration | Impulse/handheld | `The camera shakes slightly as the freight train passes.` |
| `POV` | Subject's first-person view | Perspective | `A POV shot moves forward down the dim corridor.` |
| `Roll Clockwise` / `Roll Counterclockwise` | Rotation around the lens axis | Rotation | `The camera rolls clockwise with small amplitude as the room tilts.` |

Rules:
- Use **one** camera idea per shot (or at most two sequential moves joined by a comma, e.g., `pushes in slowly, then tilts up`).
- Never combine conflicting directives (`dolly in` + `zoom out`).
- Separate subject movement from camera movement.

## 5. Dialogue, Voiceover, Diegetic Audio, and On-Screen Text

- **Speaker IDs**: Assign stable `(S1)`, `(S2)` IDs (or `(S1,S2)` for simultaneous speech) attached to a concrete character description. Keep voice traits outside `<d>`. Silent characters get **no** `(Sx)` ID.
- **Dialogue tag**: `<d>[Language] Exact spoken words.</d>` (preserve original language verbatim; never translate or paraphrase).
- **Punctuation inside `<d>`**: Keep only standard `,`, `.`, `?`, `!`. Strip emojis, tildes, bullets, and repeated marks. End complete lines with `.`, `?`, or `!` directly before `</d>`.
- **Cross-cut and cutoff markers**: Place `<scenetrans>` on both ends when spoken words continue across a cut; append `<cutoff>` when audio naturally cuts off at the clip boundary.
- **Off-screen voiceover** (mandatory lip-lock phrasing):
  `says in an off-screen voiceover, <d>[Language] Exact line.</d> while his/her/their lips remain completely closed.`
- **Diegetic music**: Music audible to characters (radio, phone, live musician) belongs inside `integrated_multimodal_description`. Do not repeat it in `non_diegetic_music`.
- **Visible on-screen text**: Quote verbatim in English double quotes `"..."` preserving language and casing (e.g., `a neon sign reading "OPEN LATE"`). For typography/cards, note hold/fade timing if needed.

## 6. Worked Examples

### Example A: T2VA Single-Shot Product Clip (6-8 s)

```text
integrated_multimodal_description: [Shot 1] Live-action commercial product photography with shallow depth of field. A white stitched leather sneaker rests on a matte circular concrete pedestal inside a quiet studio. The camera executes an arc shot with small amplitude at slow speed around the shoe as a narrow beam of warm morning sunlight sweeps diagonally across the perforated toe box and gum-rubber sole, illuminating fine dust particles drifting slowly downward. Toward the end of the clip, the camera settles into a low-angle view highlighting the heel stitching and clean side profile, with no added logos, text, or background objects.

overall_soundscape: Subtle studio room tone continues beneath the faint rustle of distant air circulation.

non_diegetic_music: A minimal, dry plucked acoustic-bass motif at a slow tempo, joined by a single soft brushed-snare pulse before fading cleanly at the end.
```

### Example B: T2VA Two-Shot With Dialogue (8-10 s)

```text
integrated_multimodal_description: [Shot 1] Live-action natural-light morning scene shot on 35mm film, muted warm tones, soft blue dawn shadows. A medium-wide shot frames a middle-aged baker in a flour-dusted linen apron opening wooden shutters at a small street bakery before sunrise. The camera pushes in with small amplitude at slow speed as the baker with a calm, slightly raspy voice (S1) places a fresh loaf on the counter and says, <d>[English] First batch of the morning.</d> <scenetrans> [Shot 2] At 00:05.000, the camera cuts to a close-up of steam rising from the sliced crust while <scenetrans> the baker's final words taper off gently into the quiet shop.

overall_soundscape: Wooden shutters scrape open over a quiet street as metal trays clink softly inside the bakery. A brass doorbell rings once, followed by light footsteps and the crisp crunch of bread being sliced.

non_diegetic_music: A soft acoustic-guitar pattern at a moderate tempo, joined by sparse upright-bass notes and a gentle fade at the end.
```

### Example C: FL2VA Transition (8.00 s)

```text
How the reference pictures align with the target video — Picture 1 (from Shot 1) aligns with the 0.00-second mark of the target video; Picture 2 (from Shot 1) aligns with the 8.00-second mark of the target video.

integrated_multimodal_description: [Shot 1] Live-action overcast street scene with cool desaturated tones and fine natural grain. A rain-soaked cyclist begins in the position and framing established by Picture 1, holding a closed black umbrella beside a silver bicycle. The camera pulls out with small amplitude at slow speed as she releases the handlebar, raises the umbrella above her shoulder, and presses the runner upward until the canopy snaps open. Water rolls off the expanding fabric while she steps beneath it, rotates the handle into its resting angle, and settles into the pose, spacing, and composition established by Picture 2 at the 8.00-second mark.

overall_soundscape: Rain falls steadily on the pavement, followed by the metallic click of the umbrella runner and the soft snap of the canopy opening. Water drips from the bicycle frame as distant traffic passes.

non_diegetic_music: N/A
```

### Example D: L2VA Convergence (6.00 s)

```text
How the reference pictures align with the target video — <Picture 1> (from [Shot 1]) aligns with the 6.00-second mark of the target video.

integrated_multimodal_description: [Shot 1] Natural indoor tabletop scene under cool overcast window light with crisp specular reflections. A static close-up shot frames a clear water glass resting near the edge of a dark oak table as a hand enters from the right, nudges the glass gently with extended fingertips, and withdraws. The glass slides across the grain, tips over the rim, falls to the tiled floor, and shatters into bright shards that slide outward and come to rest in the exact final arrangement, lighting, and framing established by <Picture 1> at the 6.00-second mark.

overall_soundscape: Fingertips tap the glass before it scrapes across the tabletop, falls, and breaks with a sharp crash. Small fragments scatter and gradually stop sliding across the tile floor.

non_diegetic_music: A low electronic pulse at a slow tempo, ending immediately after the glass breaks.
```

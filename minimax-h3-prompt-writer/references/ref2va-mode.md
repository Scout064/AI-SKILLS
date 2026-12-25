# Full-Reference Mode Reference (`Ref2VA`)

Use this guide whenever you combine reference images, videos, and/or audio, edit an existing video, continue a video, or reuse/reference an audio track.

## 1. Exact Six-Section Order

Write all six sections in English in this exact order (preserve original language only inside `<d>[Language] ...</d>` and `"..."` visible text). Keep every reference label 1:1 consistent across sections.

| Order | Exact Section Name | Role | Hard Rule |
| --- | --- | --- | --- |
| 1 | `subject_definitions` | Defines every referenced asset/entity and its label | One line per label; cite source files inside `<Subject N>` when they only supply appearance/style |
| 2 | `summary` | Task type prefix + concise overview of target video and roles | Single short English paragraph; **no new labels** |
| 3 | `retention_analysis` | Documents preservation, transfer, or copy fidelity per label | One line per defined label; official markers only; **no `(Sx)` IDs** |
| 4 | `detailed_description` | Chronological audiovisual script | 1-2 style sentences *before* `[Shot 1]`; aim for **350-500 English words** for generation tasks (dialogue-dense and editing tasks are exempt) |
| 5 | `overall_soundscape` | Ambience, room tone, physical/non-verbal sounds | **1-4 English sentences**; map copied ambience accurately (e.g., from `<Audio 1>`); **no dialogue** |
| 6 | `non_diegetic_music` | Audience-only background score | **1-3 English sentences** (instrumentation, tempo, rhythm, dynamics), audio reuse statement, or `N/A` |

Use exact section headers followed by a blank line or newline (do not rename or reorder):

```text
subject_definitions
...

summary
[task_type] ...

retention_analysis
...

detailed_description
...

overall_soundscape
...

non_diegetic_music
...
```

## 2. Official Task-Type Prefixes for `summary`

Start `summary` with one or more official prefixes in square brackets, joined by ` + ` (no duplicates):

- `keyframe completion`: A supplied image acts concretely as a start, middle, end, or edited keyframe.
- `reference generation`: Images, videos, or audio guide subject, scene, style, motion, camera, or storyboard without being a direct frame or edited source clip.
- `video editing`: An existing source video is directly modified. **Mandatory sentence immediately after the prefix:** `The target video is an edited version of <Video 1>.`
- `video continuation`: New footage extends or continues an existing source video.
- `audio reuse`: The exact audio signal (in whole or in part) is carried into the output.
- `audio reference`: The signal is **not** copied; only timbre, music style, rhythm, wording, or SFX texture guides the new audio.

Pitfall: Uploading a video or audio file does **not** automatically make the task `video editing` or `audio reuse`. A clip supplying only camera motion or editing rhythm is `reference generation`. When editing a video while preserving its original soundtrack, combine `[video editing + audio reuse]`. When continuing a video while matching its sonic feel without copying waveform signal, use `audio reference`.

## 3. Reference-Label Taxonomy (`subject_definitions`)

Four distinct label families; keep meanings frozen throughout all six sections:

- **`<Subject N>`**: Visible, abstracted content entities drawn from references (people, animals, products, rooms, backgrounds, outfits, props, UI elements, VFX, style, gestures, poses). One `<Subject N>` may merge multiple files (e.g., face from `<Picture 1>`, gait from `<Video 1>`), and one file may feed multiple `<Subject N>` entries.
- **`<Picture N>`**: Standalone entry in `subject_definitions` **only** when the image itself serves as a concrete **frame anchor** (first frame, keyframe, end frame, composition anchor) or **storyboard reference**. If an image only defines a person, garment, object, or style, do **not** give it its own `<Picture N>` line; cite it inside the `<Subject N>` line.
- **`<Video N>`**: Reserved for whole-video relationships (source video for edit, continuation source, camera movement, editing rhythm, pacing/timing). Any visible characters or objects extracted from that video still belong in `<Subject N>`.
- **`<Audio N>`**: Standalone audio file or activated synchronized audio track from a reference video (numbered independently; a reference video with sound does not automatically spawn `<Audio N>`). If tied to a speaking character, assign the target speaker's global ID here, e.g.: `<Audio 1> is the voice-timbre reference for <Subject 1> (S1).`

Frame-anchor phrasing inside `detailed_description`:
- `"the shot begins from <Picture 2>"`
- `"the shot's keyframe corresponds to <Picture 3>"`
- `"the shot ends on <Picture 4>"`

## 4. Official Retention Markers (`retention_analysis`)

Write exactly one line per label defined in `subject_definitions`. Use only these markers (never invent custom status names, and never include `(Sx)` speaker IDs here):

| Type | Allowed Marker | Meaning |
| --- | --- | --- |
| Visual (`<Subject N>`, `<Picture N>`, `<Video N>`) | `fully_preserved` | Defined role/appearance stays completely consistent |
| Visual | `partially_preserved` | Still used, but defined traits are partly changed or reduced |
| Visual | `attribute_transfer` | Referenced attributes are transferred onto a different target subject |
| Visual | `weak_reference` | Loose inspiration in style, category, composition, or mood |
| Audio (`<Audio N>`) | `fully_copy` | Entire source audio track copied 1:1 as the target audio track |
| Audio | `partially_copy` | Selected spans or layers copied; remainder added or replaced |
| Audio | `reference` | Signal not copied; only timbre, rhythm, style, wording, or texture referenced |
| Audio | `weak_reference` | Loose similarity in audio category or atmosphere |

Newly added actions, backgrounds, props, or story beats do **not** count as fidelity loss; judge only the role declared in `subject_definitions`.

## 5. Audio and Dialogue Nuances in `Ref2VA`

- All `<d>[Language] ...</d>`, `[unclear]`, `, . ? !` punctuation, `<scenetrans>`, `<cutoff>`, and off-screen voiceover lip-lock rules from `references/base-modes.md` apply identically.
- When `<Audio N>` is a **voice-timbre reference** (`audio reference`), explicitly state that the original spoken words of `<Audio N>` are **not** copied, and provide the brand-new `<d>` line.
- Background vocals belonging to a copied music track without a physical on-screen singer get **no** `(Sx)` ID; attribute them directly to `<Audio N>`.
- Unintelligible words in reused/transcribed audio must be marked `[unclear]` rather than guessed.

## 6. Worked `Ref2VA` Production Template (15.00 s, ~400 English words in `detailed_description`)

Notice: `<Picture 1>` supplies identity inside `<Subject 1>` (no standalone `<Picture 1>` entry), `<Picture 2>` is the actual opening frame anchor, `<Video 1>` supplies camera pacing only (`weak_reference`), and `<Audio 1>` supplies German voice timbre only (`reference`, no word copying). Total length ~4,550 chars (well within 7,000 API limit).

```text
subject_definitions
<Subject 1> is the woman in her late thirties from <Picture 1>, wearing a weathered olive parka over a cream knit sweater, with shoulder-length dark hair.
<Picture 2> is the first frame of [Shot 1], showing <Subject 1> beside a rusted steel railing on a wet stone harbor pier in front of moored fishing boats.
<Video 1> is the camera-pacing and shot-rhythm reference controlling the slow forward push and calm lateral glide.
<Audio 1> is the voice-timbre reference for <Subject 1> (S1), providing a calm, low-registered German delivery without copying its original spoken words.

summary
[keyframe completion + reference generation + audio reference] The target 15-second video opens from <Picture 2> featuring <Subject 1>, follows the slow camera rhythm of <Video 1> across three overcast harbor shots, and pairs two new German lines performed with the voice timbre referenced from <Audio 1>.

retention_analysis
<Subject 1> (appears in [Shot 1], [Shot 2], [Shot 3]): fully_preserved - her facial identity, dark hair, weathered olive parka, and cream knit sweater remain consistent throughout all shots.
<Picture 2> ([Shot 1] first frame): fully_preserved - the opening pier composition, rusted railing, wet flagstones, and moored boats match the source frame.
<Video 1> (camera pacing and rhythm): weak_reference - only the slow forward push and restrained lateral tracking cadence are adapted.
<Audio 1>: reference - only the calm, low-registered voice timbre and measured pacing guide the target speaker without copying the original audio signal or wording.

detailed_description
The target video is shot on 35mm film in an overcast northern European coastal aesthetic with muted slate-blue tones, soft diffused daylight, fine film grain, and restrained highlights. Natural handheld textures give every movement grounded weight and momentum.
[Shot 1] The shot begins from <Picture 2>, framing <Subject 1> (S1), a woman in her late thirties wearing a weathered olive parka over a cream knit sweater, standing beside a steel railing along a wet stone harbor pier. Behind her, moored fishing boats bob gently on choppy gray water under low clouds. Following the camera pacing and slow forward rhythm of <Video 1>, the camera pushes in with small amplitude at slow speed as the wind catches loose strands of her dark hair. She grips the rusted railing with her left hand, exhales a faint plume of mist in the cold air, and turns her gaze from the horizon directly toward the lens. Using the calm, low-registered voice timbre referenced from <Audio 1> without copying its original words, <Subject 1> (S1) says, <d>[German] Der Sturm hat sich endlich verzogen.</d> She keeps a measured posture as water spray brushes softly against the pier wall beneath her boots.
[Shot 2] At 00:05.500, the camera cuts to a close-up of the brushed-steel thermos mug held in <Subject 1>'s right hand, resting against the wet steel rail. Dark coffee ripples slightly as faint steam rises into the overcast air and drifts leftward with the sea breeze. The camera tilts up with small amplitude at slow speed across her parka sleeve and knitted cuff to meet her relaxed brow and steady gaze, soft droplets clinging to her jacket shoulder. On the small weathered plaque bolted behind her, the white lettering "KAIPUNKT 4" remains sharp and legible against the dark painted iron. She lifts the mug halfway toward her chin without taking a sip, blinking once as a gull crosses the blurred sky behind her.
[Shot 3] At 00:10.000, the shot cuts to a medium-wide side profile following the lateral framing rhythm of <Video 1>. The camera trucks right at slow speed as <Subject 1> (S1) lowers the mug, steps away from the railing along the slick flagstones, and begins walking toward the harbor exit where warm tungsten light glows faintly inside a distant brick boathouse. Her boots strike thin puddles with subtle splashes while the masts of the moored boats sway steadily in the background. <Subject 1> (S1) says in an off-screen voiceover, <d>[German] Jetzt gehen wir wieder an Bord.</d> while her lips remain completely closed. The frame holds on her retreating silhouette as gentle sea mist drifts between her and the glowing boathouse doorway at the 15.00-second mark.

overall_soundscape
Steady coastal wind moves across the pier over the rhythmic lapping of harbor water and the distant creak of halyards against aluminum masts. Faint gull calls echo overhead, followed by soft wet footsteps splashing lightly on stone flagstones in the final shot.

non_diegetic_music
A quiet solo-cello drone plays slow sustained notes over sparse upright-piano chords at a slow tempo, tapering gradually down in volume over the final two seconds.
```

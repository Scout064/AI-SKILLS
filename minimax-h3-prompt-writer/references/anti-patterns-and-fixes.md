# Anti-Patterns, Positive Constraints & Pre-Flight Checklist

## 1. Common Errors and Fixes

| Anti-Pattern | Why It Hurts Output or Fails API | Fix |
| --- | --- | --- |
| Abstract buzzwords (`cinematic`, `epic`, `beautiful`, `premium`, `viral`) | Gives no unambiguous visual or acoustic signal | Name lens framing, light source, palette, material, motion verb, instruments, tempo |
| Static image caption / plot summary | Ignores timeline, cause-effect, and native audio | Write chronological beats with observable actions and synced sound |
| Non-English structure/prose | Guides and local rewriters expect English structure | Keep body English; preserve original language only inside `<d>[Language] ...</d>` and `"..."` |
| Translating, smoothing, or decorating `<d>` text | Breaks verbatim speech fidelity | Copy exact line; allow only `, . ? !`; mark garbled spans `[unclear]`; end sentence before `</d>` |
| Trailing `[Zoom In]` / `[Pan]` / `[static]` tags | Legacy Hailuo syntax explicitly disallowed by `base-en.txt` | Embed `Movement Type + Amplitude + Speed` in natural English sentences |
| Timestamp on `[Shot 1]` or wrong format | Breaks H3 shot notation | Leave `[Shot 1]` untimestamped; `[Shot 2+]` use strictly increasing `At MM:SS.sss,` |
| Conflicting camera moves (`dolly in` + `zoom out`) | Causes jittery or unstable motion | One camera idea per shot, or two sequential moves separated by a comma |
| Omitting or duplicating audio layers | Wastes native stereo or double-triggers speech/music | Dialogue/diegetic in main field; ambience/SFX in `overall_soundscape`; score in `non_diegetic_music` |
| Mood adjectives in `non_diegetic_music` | Disallowed by `base-en.txt` | State instrumentation, tempo, rhythm, and dynamics only |
| Lazy `N/A` in `overall_soundscape` | Signals explicit complete silence, not normal room tone | Use `N/A` in `overall_soundscape` only when total silence is intended |
| Standalone `<Picture N>` for character/outfit/style | Confuses abstract identity with concrete frame anchors | Cite source image inside `<Subject N>`; reserve `<Picture N>` for start/key/end frames & storyboards |
| `(Sx)` inside `retention_analysis`, on mutes, or on music vocals | Violates speaker/reference rules | Remove `(Sx)` from `retention_analysis` and non-speaking/vocal-less sources |
| Copying spoken words from an `audio reference` clip | Bleeds unintended source dialogue into output | State timbre/rhythm only and supply new `<d>` text |
| Missing lip-lock clause on off-screen voiceover | Causes unwanted mouth movement on screen | Include `says in an off-screen voiceover, <d>...</d> while his/her/their lips remain completely closed.` |
| Contradicting music instructions | Asking for a soundtrack and also writing `non_diegetic_music: N/A` | Remove one directive or separate diegetic vs. non-diegetic explicitly |
| Overstuffing duration or exceeding 15 s | Causes rushed beats, clipped speech, or drift | Fit beats to time (~2.5 words/sec speech, >= 1.5-2 s per shot, <= 15 s total) |
| Violating media/ratio caps | API rejects job or ignores `ratio` | Keep <= 12 mixed files; set fixed `ratio` on `T2VA`, `Lite`, `NC`; pair audio with image/video |
| Applying 80-token LoRA caption cap to inference | Arbitrarily truncates useful prompts | 80 tokens applies only to `AcademiaSD` training captions |

## 2. Replacing Negative Prompts With Positive Constraints

Official MiniMax H3 guides contain **no negative-prompt section**. Rather than listing vague bans (`no artifacts, no bad hands, no ugly lighting`), attach narrow, concrete, positive constraints directly to the relevant object or action:

- Identity/logo stability: `Keep the twin circular lens mask and embossed label sharp and fixed in place throughout the shot, with no warping or drift.`
- Motion discipline: `Use one smooth lateral glide with no spins, bounces, or sudden fly-ins.`
- Clean frame: `Keep the background empty with no added people, vehicles, buildings, logos, or subtitles.`
- Voiceover control: `while her lips remain completely closed.`
- Unwanted score: set `non_diegetic_music: N/A`.

If a third-party ComfyUI/API node exposes a separate `negative_prompt` field, keep it short and supplementary while keeping all critical constraints inline in the main prompt.

## 3. Weak vs. Strong Rewrite Example

**Weak** (caption style, buzzwords, undefined audio):
> A cinematic, premium, beautiful video of a sneaker on a pedestal with nice lighting and epic music.

**Strong** (`T2VA`, concrete motion, optics, clean audio split):
> `integrated_multimodal_description:` `[Shot 1]` Live-action commercial product photography with shallow depth of field. A white stitched leather sneaker rests on a matte circular concrete pedestal inside a quiet studio. The camera executes an arc shot with small amplitude at slow speed around the shoe as a narrow beam of warm morning sunlight sweeps diagonally across the perforated toe box and gum-rubber sole, illuminating fine dust particles drifting slowly downward. Toward the end of the clip, the camera settles into a low-angle view highlighting the heel stitching and clean side profile, with no added logos, text, or background objects.
>
> `overall_soundscape:` Subtle studio room tone continues beneath the faint rustle of distant air circulation.
>
> `non_diegetic_music:` A minimal, dry plucked acoustic-bass motif at a slow tempo, joined by a single soft brushed-snare pulse before fading cleanly at the end.

## 4. Pre-Flight Checklist

- [ ] Mode matches inputs (`T2VA`/`I2VA`/`FL2VA`/`L2VA` = 3 fields vs. `Ref2VA` = 6 sections)?
- [ ] Duration integer is valid (`4-15` s; `5-15` s for `H3-Max`/`Max-Turbo`) and `S.SS` matches exactly?
- [ ] Character count fits target surface (API `<= 7,000`, `H3-Max` `<= 50,000`, web UIs sometimes `<= 2,000`)?
- [ ] Entire prompt body is English; only `<d>[Language] ...</d>` and `"..."` keep original language?
- [ ] Alignment line present on Line 1 for `I2VA`/`FL2VA`/`L2VA` (and omitted for `T2VA`)?
- [ ] `[Shot 1]` has no timestamp; `[Shot 2+]` use strictly increasing `At MM:SS.sss,` cuts?
- [ ] No trailing `[Zoom In]` / `[Pan]` / `[static]` tags; camera follows `Movement + Amplitude + Speed`?
- [ ] One camera idea per shot (or 2 sequential moves), no conflicting moves?
- [ ] Every speaking character has a stable `(Sx)` ID; no `(Sx)` in `retention_analysis`, on mutes, or on speakerless music vocals?
- [ ] `<d>` text uses only `, . ? !`, ends with `.`, `?`, or `!` before `</d>`, and voiceovers include `while ... lips remain completely closed.`?
- [ ] In `Ref2VA`: `summary` starts with valid `[task_type]`; `video editing` starts with `The target video is an edited version of <Video 1>.`; every label is defined in `subject_definitions` and resolved 1:1 in `retention_analysis` with official markers; `detailed_description` targets 350-500 words (unless dialogue-dense/editing)?
- [ ] `overall_soundscape` (1-4 sentences, no dialogue) and `non_diegetic_music` (1-3 sentences, instrumentation/tempo/rhythm/dynamics only, or `N/A`) are cleanly separated?
- [ ] Mixed Ref2VA files `<= 12`; fixed `ratio` set for `T2VA`, `Lite`, and `NC`?

# LTX-2.3 Prompt Templates and Rewrites

Mode-specific templates demonstrating present-tense prose, micro-motions, consistent audio, and unambiguous camera phrasing for LTX-2.3.

## 1. Product / Commercial Hero (T2V, ~79 words, 5s)

```text
A controlled studio macro-to-medium shot frames matte black wireless headphones floating smoothly above a dark brushed-aluminum pedestal against a seamless charcoal backdrop. Soft rim lighting traces the metallic hinges and leather earcups with crisp, subtle reflections. The camera orbits slowly to the right at eye level as the headphones rotate gently, revealing the side profile before holding steady in a clean three-quarter view. Audio consists of a faint low ambient studio tone and a subtle, warm minimalist synth swell.
```

## 2. Dialogue With Acting Beats (~97 words, 5 to 8s)

**Standard quoted style (official LTX pattern: short phrases broken by acting beats):**

```text
In a warm, softly lit wooden kitchen at dusk, a medium close-up frames a baker in his forties wearing a flour-dusted apron beside a cooling rack of crusty loaves. Steam rises gently in the amber backlight while a distant wall clock ticks softly in the quiet room. He wipes his hands on a linen towel, blinks slowly, glances up with a tired half-smile, and says quietly, "Still warm." A brief pause. He taps the crust lightly with two knuckles, producing a hollow crisp knock. "Come back tomorrow morning." The camera holds nearly still with a faint handheld breath.
```

**Colon fallback (try if quotes cause burned-in subtitles in ComfyUI):**

```text
In a warm, softly lit wooden kitchen at dusk, a medium close-up frames a baker in his forties wearing a flour-dusted apron beside a cooling rack of crusty loaves. Steam rises gently in the amber backlight while a distant wall clock ticks softly in the quiet room. He wipes his hands on a linen towel, blinks slowly, glances up with a tired half-smile, and says quietly: Still warm. A brief pause. He taps the crust lightly with two knuckles, producing a hollow crisp knock. He speaks softly: Come back tomorrow morning. The camera holds nearly still with a faint handheld breath.
```

## 3. Cinematic Nature / Ambient (T2V, ~88 words, 5 to 8s)

```text
A wide establishing shot overlooks a misty alpine valley at sunrise as soft golden light washes across wet pine trees and a winding gravel path. Wind rolls gently through the tall grass in the foreground, bending the stalks in slow waves from left to right. Low clouds drift across the ridge in the background, their shadows moving steadily over the slope. The camera glides forward slowly along the path, keeping the sunlit valley centered in depth. Ambient audio carries gentle wind through pine needles, distant birdsong, and soft water trickling nearby.
```

## 4. FLF2V (First-Last-Frame Transition)

Use two keyframes with the exact same aspect ratio. Keep the transformation physically smooth.

```text
A smooth cinematic transition connects the opening winter courtyard to the sunlit spring garden. The camera remains locked on the stone path as soft morning light warms gradually, snow recedes into damp dark earth, and pale green buds unfurl steadily along the branches. A gentle breeze brushes past the hedges while quiet wind gives way to soft birdsong.
```

*(If using `valiantcat/LTX-2.3-Transition-LORA`, append the trigger word `zhuanchang` at the end of the prompt.)*

## 5. IA2V / A2Vid (External Audio / Lip-Sync Performance)

The input audio drives phoneme timing and words; focus the text strictly on delivery, micro-expressions, framing, and lighting. Use one speaker per clip.

```text
A static medium close-up frames a presenter in her thirties wearing a navy knit sweater in a softly lit studio with a warm key light and subtle rim light. Lip movements stay closely synced to the natural conversational pacing of the spoken audio, with soft pressed-lip pauses between phrases. She maintains warm eye contact with the camera, adds subtle eyebrow raises on emphasized words, blinks naturally, and offers a slight nod as she finishes speaking. Background bokeh remains calm and consistent under quiet studio room tone.
```

## 6. Dub-It (Single-Speaker Voice Replacement, Original Script)

Validated languages: EN, FR, ES, DE, RU. Match syllable length closely to the source track (too long swallows words; too short feels sluggish).

- **English:** `A woman is speaking in English with a warm British accent, saying: "Everything is ready for the morning shoot, let's roll the camera."`
- **German:** `A man is speaking in German with a calm studio voice, saying: "Heute testen wir unseren neuen Workflow mit sauberem Raumton und präziser Lippensynchronisation."`

## 7. Retake (Fix One Broken Segment Only)

Do not rewrite the entire clip. Name the corrected action and preserve key continuity anchors (wardrobe, lighting, framing).

```text
The baker's right hand grips the iron door handle cleanly and pulls the door open in one smooth motion. His flour-dusted apron, the warm amber dusk backlight, and the steady medium framing remain consistent with the surrounding shot.
```

## 8. Weak-to-Strong Camera and Motion Rewrites

| Weak / Ambiguous | Strong / Unambiguous for LTX-2.3 |
|---|---|
| `zoom in` | `the camera moves steadily closer to her face in a slow dolly in, ending on a medium close-up` |
| `cinematic camera` | `handheld tracking shot moving smoothly alongside at shoulder height with shallow depth of field` |
| `pan right then zoom out` | Split into two separate single-shot clips, or choose one smooth move |
| `she looks sad` | `her shoulders drop slightly, her brows draw together, and she exhales slowly while looking down at the table` |
| `dynamic energetic scene` | `wind pushes dry leaves across the wet pavement as the cyclist leans into the curve and accelerates out of frame` |
| `nobody around, no cars, no talking` | `quiet cobblestone lane lit by brass streetlamps, soft wind drifting past stone walls, steady ambient evening air` |

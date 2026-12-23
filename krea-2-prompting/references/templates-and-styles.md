# Krea 2 Prompt Templates, Expansion Rules & Style Playbooks

Load this file when expanding short ideas faithfully, switching styles cleanly, posing characters biomechanically, generating JSON prompts, or writing printmaking, lo-fi, poster/text, or horror prompts.

## 1. Official Prompt-Expansion Rules (`docs/expansion.txt`)

When expanding a short user idea into a single Krea 2 prompt paragraph, apply these 9 rules strictly (keep step-by-step reasoning internal — emit only the final paragraph):

1. **Faithfulness First:** Preserve all original subjects, actions, colors, and spatial relationships. Do not add new objects, props, characters, or animals unless clearly implied.
2. **Practical T2I Structure:** Group subjects with their own attributes and actions. Use grounded phrasing for poses, interactions, and spatial layout.
3. **Style Planning Stays Internal:** Do not emit planning tags or wrappers in the visible answer body.
4. **Text Rendering:** Wrap requested visible text, quotes, labels, or typography in double quotes.
5. **Avoid Over-Specification:** Do not invent highly specific clothing, colors, materials, or scene details unless the input supports them.
6. **Structure:** One cohesive paragraph. No bullets, JSON, or markdown (unless the user explicitly requested structured output).
7. **Respect Existing Detail:** If the prompt is already detailed, lightly polish and finalize rather than heavily expanding — preserve the user's phrasing and direction.
8. **Respect the Human Form:** Treat depictions of people with dignity. Assume clothing covers genitals and intimate anatomy.
9. **Preserve User Medium:** Honor explicitly stated mediums (`"photo of"`, `"illustration of"`, `"painting of"`, `"sketch of"`, `"3D render of"`). Do not pivot to another medium.

**Trade-off warning:** Running full expansion removes seed disagreement — every seed converges on nearly the same framing and details. Leave prompts shorter (on hosted Krea with `creativity: medium` or `high`) when exploratory diversity is the goal.

## 2. Decoupled `Subject / Style` Block (Style Swaps & Wildcards)

Use this three-part layout when keeping composition steady while swapping visual mediums:

Subject: [Medium-neutral description of subject, pose/action, top-to-bottom clothing, setting, floor/contact anchors, and framing].
Style: [Style Name]. [Physical description of linework, shading planes, pigments/surface texture, lighting behavior, 2-3 color palette, and mood].
Influenced by: [3-4 specific artistic traditions, eras, printmaking techniques, or studios].

## 3. Canonical 8-Block Template + Complete 12-Field Pose Schema

Use for tight editorial, character, or action control. Keep `subject:` as the longest block. Omit `(word:weight)` markers unless the user explicitly uses ComfyUI `Krea2PromptWeight`.

CAMERA / FRAMING: [shot size, lens, angle, aspect/perspective]
LIGHTING: [primary light source, direction, quality, rim/halation]
subject: [longest block — identity, age, hair, top-to-bottom wardrobe, materials, props]
ENVIRONMENT: [background setting, architecture, weather, depth]
Expression: [facial movement, gaze direction, emotional nuance]
SECONDARY MOTION: [hair blowing, fabric draping, dust, rain, splashing water]

Pose: [Descriptive pose title]
leg_position: [stance, knee bend, planted vs. trailing foot]
arm_position: [angle, height, relationship to torso/objects]
hand_position: [grip, finger tension, contact surface]
torso_orientation: [twist, lean, shoulder alignment]
head_orientation: [tilt, rotation, chin level]
weight_distribution: [percent/bias toward supporting leg or side]
center_of_gravity: [directly over base, offset toward load, etc.]
muscle_tension: [high/moderate/relaxed zones]
movement_quality: [suspended, explosive, heavy, effortless, rigid]
balance: [stable, dynamic, counterweighted, falling forward]
silhouette: [overall geometric contour and negative space shape]

Style: [One full style paragraph describing medium, finish, palette, and texture].

Check total length — trim verbose fields to remain comfortably under ~300 words (~408 tokens).

## 4. Structured JSON Template (Automated Pipelines)

Use when integrating with structured LLM/API pipelines. Empirical tests show JSON preserves candid moments similarly to natural-language prose (unlike flat comma tags):

```json
{
  "medium": "candid 35mm documentary photograph",
  "framing_anchor": "wide damp mountain trail described first, hiker midway with worn boots planted on wet gravel",
  "subject": "woman in an olive wax jacket adjusting her canvas backpack strap, glancing sideways mid-step",
  "lighting": "flat overcast morning light with low mist drifting between pine trunks",
  "palette_texture": "muted pine green, slate grey, wet waxed cotton, natural film grain",
  "camera": "35mm lens, f/4, eye-level perspective, sharp focus"
}
```

## 5. Genre Playbooks

### Printmaking & Flat Graphic Styles (Risograph, Screen Print, Linocut, Woodblock)
- Name the exact process **and its signature physical flaw** (misregistration, ink bleed, halftone dots, chatter marks) — the flaw sells the authenticity.
- Limit palette to **2–3 named colors** on named paper stock (`textured cream cotton paper`, `coarse newsprint`).
- Favor simple subjects with strong silhouettes and clean negative space.

Example:
`A two-color risograph print of a lone black cat perched on a striped awning above a quiet bakery window, simple bold silhouettes against an off-white textured cotton paper background. Limited palette of fluorescent coral and deep navy blue with visible slight color misregistration, fine halftone dot grain, subtle ink bleed along sharp geometric edges, flat graphic composition, crisp negative space.`

### Lo-Fi, Raw & Deliberately Degraded Aesthetics
- Krea 2 takes degradation cues literally instead of cleaning them up.
- Explicitly name defects: `extremely grainy`, `low dynamic range`, `chromatic aberration`, `dusty scratched texture`, `1990s handheld camcorder still`, `soft smudged highlights`.
- Put **motion blur on one specific element** so the rest of the frame remains readable.
- Include an era (`1990s`, `1970s Kodachrome`) to pull period-accurate props automatically.

### Graphic Posters & Typography (≤5 Words)
- Keep exact text in `"double quotes"`, **5 words maximum**, placed on a **flat surface facing the camera**.
- Example:
  `A bold graphic streetwear poster seen flat and straight-on, depicting a vintage neon running shoe angled diagonally in screen print style with halftone grain. Centered across the upper third on a clean flat band, heavy condensed sans-serif lettering clearly reads "OPEN LATE". Limited palette of electric cobalt, vermilion, and off-white paper, high contrast, crisp margins.`

### Everyday Horror & Suspense
- Anchor the scene in an **ordinary real-world setting** (hallway, laundromat, empty parking garage).
- Name the single imperfect light source (flickering fluorescent tube, amber sodium streetlight).
- Keep the threat **partially obscured** — avoid over-explaining monsters.
- Add imperfect exposure, coarse film grain, and slight lens halation.

### Multi-Character Conversion (Booru Tags -> Natural Sentences)
- Drop meta tags (`highres`, `commentary`, `masterpiece`, `8k`, `absurdres`).
- Assign each character their own sentence with traits, hair, eyes, clothing (`wears`), pose (`is`), and held items.
- Turn shorthand tags into real phrases (`hand on own hip` -> `with one hand on her hip`; `black handwear` -> `black gloves`).
- Explicitly describe cross-character interactions (`One stands behind the counter passing a ceramic mug to the other`).

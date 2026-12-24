# Wan 2.2 Controlled Vocabulary

Because Wan 2.2 was trained on curated aesthetic datasets labeled for lighting, composition, contrast, and color tone, concrete filmmaking vocabulary outperforms vague adjectives (`cinematic`, `beautiful`, `4k`). Pick **1 to 2 terms per layer** instead of piling up synonyms.

> **Source note:** Camera reliability ratings below reflect empirical practice guides and community comparisons (not standardized formal benchmarks).

## Camera Movements (One per 5-Second Clip)

| English Term | Practical Reliability | Best Use & Spatial Constraint |
| --- | --- | --- |
| `fixed camera`, `static camera`, `locked-off shot` | Medium-High (must be explicit) | Prevents unintended drift. For stubborn wobble, reinforce: `a single, unmoving wide-angle shot, the camera remains fixed and steady throughout`. |
| `pan left` / `pan right` | Excellent | Clean horizontal sweep. Always state direction. |
| `tilt up` / `tilt down` | Excellent | Vertical reveal of architecture, terrain, or full-body subjects. |
| `camera pushes in` / `dolly in` | Excellent | Builds tension or intimacy. Keep the foreground axis unobstructed. |
| `camera pulls back` / `dolly out` | Excellent | Reveals context and spatial depth. Anchor background vanishing points. |
| `tracking shot` / `camera tracks beside` | Excellent | Follows walking subjects or vehicles. Match tempo adverb to gait speed. |
| `crash zoom` / `camera roll` | Good | Dramatic punch-in or tilt rotation (notably steadier in Wan 2.2 than Wan 2.1). |
| `whip pan` | Medium | Keep to simple scenes without dense crowds; state direction. |
| `orbiting camera movement` / `slow arc` | Limited (< 45 deg) | In single-frame 5 s I2V, **strictly cap under 45 degrees** (e.g., `slow 30-degree orbital camera movement`). Wider angles warp unseen backsides; use FLF2V for full orbits. |

## Shot Sizes and Angles

- **Shot sizes:** `extreme close-up`, `close-up`, `medium close-up`, `medium shot`, `medium wide shot`, `wide shot`, `extreme wide shot`
- **Angles & framing:** `eye-level`, `low angle`, `high angle`, `over-the-shoulder shot`, `two shot`, `aerial`, `drone shot`, `shallow depth of field`

> **Default drift:** If you omit framing tags in T2V, Wan 2.2 tends toward daylight, a medium or wide shot, and centered composition.

## Lighting Source and Direction

Always state **where** the light comes from and its **quality**:

- `soft lighting`, `hard lighting`, `side lighting`, `edge lighting`, `top lighting`, `underlighting`
- `overcast light`, `natural daylight`, `practical lighting` (e.g., `from a desk lamp`)
- `firelight`, `moonlight`, `volumetric backlight`, `neon rim light`

## Time of Day, Contrast, and Color Grading

- **Time:** `sunrise time`, `dawn time`, `sunset time`, `daylight`, `blue twilight`, `night time`
- **Color & contrast:** `warm colors`, `cool shadows`, `low saturation`, `high saturation`, `desaturated colors`, `low contrast`, `high contrast`, `muted warm tones`

## Physical Motion & Light Carriers

Give light visible particles and surfaces so scenes feel alive rather than frozen:

- `rising steam catching backlight`
- `drifting dust motes`
- `rain streaking dark window`
- `wet asphalt specular reflections`
- `clouds drifting slowly across the sky`
- `tall grass swaying gently in the breeze`

## Sky Specificity

- Avoid bare `sky` (tends to blow out to flat white).
- Write `a clear blue sky`, `overcast gray sky with heavy clouds`, or `deep twilight indigo sky`.

## Speed and Pacing Modifiers

Use sparingly to calibrate how fast one action fills the 5-second clip:

- `slowly`, `gently`, `steadily`, `at normal realistic speed`, `moderate pacing`
- `quickly`, `suddenly`, `briskly`, `in slow motion`

## Positive Constraint Rewrites (For `CFG = 1.0` or No Negative Field)

| Do Not Write ("no X") | Write Positively Instead |
| --- | --- |
| `no camera shake` | `fixed camera, locked-off shot` |
| `no face distortion` | `her face stays calm, still, and natural; only her hair moves` |
| `no extra people` | `exactly one subject` / `the landscape remains completely empty of people` |
| `no sudden cuts` | `one continuous unbroken shot` |
| `no standing up / wandering` | `they remain seated the entire time` |
| `no flickering light` | `steady, consistent natural daylight throughout` |

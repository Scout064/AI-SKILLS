# Wan 2.2 Copy-Ready Examples, Templates & Conversions

All examples below are written in English, avoid audio/dialogue cues, and stay well under the 800-character API cap (with all I2V examples well under 100 words).

## 1. Text-to-Video (`T2V-A14B`)

### Cinematic Opening -> Reveal (Landscape & Climber)
```text
Extreme close-up of a mountaineer's steel ice axe biting sharply into frozen dark rock, ice shards scattering outward. The camera steadily dollies back and tilts up, revealing the lone climber anchored on a narrow ridge above a valley of drifting morning mist. Warm sunrise side lighting catches frost on his jacket against cool blue shadows across the alpine peaks. Natural documentary film look, crisp texture, subtle lens flare.
```

### Atmospheric Portrait (4 Leading Tags + End State Lock)
```text
Soft window light, overcast day, medium close-up, muted warm tones. Exactly one elderly watchmaker sits alone at a cluttered wooden workbench, leaning over a brass pocket watch. First he adjusts a tiny gear with tweezers, then he exhales, sets the tweezers down, and looks up slowly toward the frosted window. Floating dust motes catch the directional light from the left. Fixed camera, eye-level, shallow depth of field. He remains seated the entire time.
```

### Stylized Non-Photo (Style Name Alone, No Photo Tags)
```text
Claymation. A chubby clay chef wearing a tall white hat flips a round pancake in a tiny black frying pan; it spins cleanly into the air and lands neatly on a ceramic plate with a proud little bow. Behind him, white steam puffs rhythmically from a row of miniature clay pots on a stove. Fixed camera, medium shot, warm soft tabletop lighting, visible subtle fingerprint textures in the clay.
```

### Short Text-in-Frame (`"OPEN 24H"`)
```text
Night time, neon rim light, wide-medium shot, high contrast. A rainy urban alleyway glows with specular reflections across wet cobblestones. A vintage glass neon sign mounted on a brick wall flickers twice, then illuminates steadily, reading "OPEN 24H" in glowing amber letters. Raindrops fall visibly through the warm glow while steam rises softly from a sidewalk grate. Static camera, locked-off shot, crisp 35mm film grain.
```
> For dense posters or long typography, generate the keyframe in Qwen-Image first and animate lightly with `I2V-A14B` + `fixed camera`.

## 2. Image-to-Video (`I2V-A14B` - Motion & Camera Only)

### Subtle Portrait (Stable Face)
```text
The woman slowly turns her head toward the camera and smiles softly while her hair lifts gently in a light breeze. Her face stays calm and natural. Slow camera push-in toward a close-up, soft natural pacing, subtle flickering background bokeh.
```

### Product Hero Shot (Orbit Strictly < 45 Degrees)
```text
The glass perfume bottle remains stationary while condensation droplets slowly slide down its side and warm caustic light ripples gently across the marble surface. Slow 30-degree orbital camera movement clockwise at table height, smooth steady pacing, crisp studio reflections preserved.
```

### Layered Motion Control (Foreground Still / Background Alive)
```text
The hiker in the foreground stands still with subtle breathing, backpack straps shifting slightly in the wind. In the background, low clouds drift steadily across the valley and tall grass sways gently. Fixed camera, locked-off shot, consistent natural daylight and horizon line.
```

### Two-Phase Normal-Speed Action (Prevents Slow-Mo)
```text
The barista steadily pours steaming milk into the ceramic cup in a smooth arc, then sets the pitcher aside and slides the finished cup toward the window. Steam rises briskly through morning side light. Slow lateral tracking camera move at counter height, normal realistic speed. The video ends with the cup resting centered on the saucer.
```

## 3. First-Last-Frame (`FLF2V`)
Match exposure and color grade between both keyframes before running:

```text
Continuous smooth forward dolly transition from the closed frosted wooden door into the warmly lit library interior. The door swings steadily inward revealing rows of oak bookshelves while dust motes drift gently across the sunbeam. Smooth lighting balance, consistent color grade throughout, steady natural pace.
```

## 4. Internal JSON Planning Schema (Flatten to Prose Before Sending)

Use JSON only for agent pipelines or batch planning; **always convert to plain prose** before passing to Wan 2.2, and strip any audio keys for open-weights models:

```json
{
  "subject": "Exactly one subject + brief key detail (skip appearance in I2V)",
  "action_timeline": "First [verb + speed], then [secondary motion], ends with [end state]",
  "camera": "[shot size], [angle], [ONE move or 'fixed camera']",
  "lighting_and_atmosphere": "[source + direction], [color tone], [steam/dust/rain]",
  "style_top3": ["modifier 1", "modifier 2", "modifier 3"],
  "boundaries": "positive lock / what stays still"
}
```

## 5. Prompt Conversion Playbooks

### From SD / SDXL Booru Tags -> Wan 2.2 T2V
- **Input:** `1girl, red_coat, dark_hair, rain, night, neon_lights, looking_at_viewer, masterpiece, best quality, 8k, BREAK, bokeh`
- **What to drop:** `1girl`, underscores, `masterpiece`, `best quality`, `8k`, `BREAK`.
- **What to add:** Concrete continuous action, secondary environmental motion, explicit camera move, lighting direction, physical light carriers, and positive locks.
- **Output:**
  ```text
  Night time, neon rim light, medium tracking shot, high contrast. Exactly one young woman with dark hair in a red coat walks steadily along a rain-soaked sidewalk, then pauses and glances toward the camera. Raindrops streak through glowing cyan and magenta reflections on wet asphalt while steam drifts from a distant grate. Smooth lateral camera tracks beside her at eye level, crisp natural skin and fabric texture.
  ```

### From Audio-Enabled Video Prompts (LTX-2.3 / Kling / Veo / Wan 2.6+) -> Silent Wan 2.2
- **Remove:** Dialogue lines, lip-sync transcripts, `Audio:` / `SFX:` / `Music:` blocks, camera-cut timestamps (`00:00-00:03 ... 00:03-00:06`), and multi-scene transitions.
- **Keep & adapt:** Convert spoken cues into **silent visible performance** (e.g., `"I told you not to open it"` whispered -> `her brows knit tightly and she leans in slowly, mouth tightening in silent tension`).
- **Clip splitting:** If the source prompt spans 10-15 seconds or 2+ cuts, output numbered **5-second single-shot prompts** (Clip 1, Clip 2, ...) instead of cramming everything into one clip.

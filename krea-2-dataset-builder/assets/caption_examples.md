# Krea 2 Reference Caption Examples

Save each caption as **plain text** in a `.txt` file matching the image stem (for example `0001.txt`). Do **not** wrap captions in Markdown code fences, and do **not** use comma-separated Booru tag soup.

## 1. Character LoRA (Full-Body, Variable Attributes Disentangled)

```text
Full-body outdoor photograph of mira_voss_chr walking across a wet cobblestone street in soft overcast daylight. She wears a dark olive trench coat, black jeans, and scuffed leather boots, holding a closed umbrella at her side. Her shoulder-length auburn hair is slightly windswept as she turns three-quarters toward the camera with a calm, neutral expression. Historic brick storefronts and blurred parked cars line the background, captured at eye level with natural film grain.
```

Why this works: Trigger, framing (`Full-body`), pose, outfit, hair state, expression, lighting, and setting are all stated explicitly so they remain prompt-controllable.

## 2. Character LoRA (Detail Crop Against Proportion Drift)

```text
A close-up shot of mira_voss_chr's left forearm showing a small geometric black-ink tattoo near the wrist, sleeve rolled up to the elbow, warm indoor window light, shallow depth of field.
```

Why this works: Naming `"a close-up shot of mira_voss_chr's left forearm"` teaches Krea 2 that this is a localized detail crop rather than full-body proportions.

## 3. Style LoRA (Content Disentangled + Verbatim OCR)

```text
inkwash_k2s illustration of a weathered wooden fishing boat moored beside a stone pier at dusk. Calm dark water reflects a single hanging lantern on the bow. On the painted hull, faded lettering reads "NORDSTERN". Distant rooftops sit beneath heavy low clouds with wide negative space in the upper sky, framed from a low horizontal angle.
```

Why this works: All scene content (boat, pier, dusk, lantern, rooftops, angle) is described so motifs do not leak onto unrelated prompts. Visible lettering is quoted verbatim (`"NORDSTERN"`).

## 4. Edit LoRA - Single Control (`krea2:o_edit` / `krea2_edit`)

```text
Replace the plain ceramic mug on the wooden desk with a matte dark-green enamel camp mug. Preserve the original desk surface, laptop position, morning window shadows, camera angle, depth of field, and surrounding background objects unchanged.
```

Why this works: States the single desired change clearly and pairs it with explicit preservation clauses to prevent geometry or lighting drift.

## 5. Edit LoRA - Dual Control (`control_1` = product, `control_2` = logo)

```text
Place the provided logo from the second reference image centered on the front panel of the matte cardboard box. Preserve the original box geometry, perspective, creases, shadows, background table, and cardboard fiber texture unchanged.
```

Why this works: Explicitly names the second reference image's role and anchors everything that must stay untouched. Keep `control_1/` and `control_2/` role order identical between training and inference.

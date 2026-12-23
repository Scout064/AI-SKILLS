# Krea 2 Anti-Patterns & Troubleshooting Matrix

Load this file when reviewing/cleaning weak prompts, converting SD1.5/SDXL/FLUX prompts, or diagnosing failed Krea 2 renders.

## 1. Anti-Patterns to Strip or Rewrite

| Anti-Pattern | Why It Hurts Krea 2 | Replacement |
| --- | --- | --- |
| `masterpiece`, `best quality`, `8k`, `ultra detailed`, `high quality`, `artistic`, `stunning`, `flawless` | Wastes tokens, adds no fidelity, pulls portraits toward generic symmetrical stock renders | Concrete lens, focal length, lighting source, skin/material texture, and film stock |
| Bare `cinematic` or `realistic` | Underspecified anchor — drifts across seeds | Specific reference (`1970s Kodachrome`, `overcast 16mm documentary`, `editorial fashion photography`) |
| `no people`, `no clutter`, `not blurry`, `no shading`, `no plastic skin` | Encodes the unwanted noun as a drawing instruction; often summons it | Positive state (`empty street at dawn`, `bare marble countertop`, `shallow depth of field`, `flat color`, `skin with visible pores`) |
| Negative prompt box on Turbo (CFG `0.0` / `1.0`) | Sampler skips unconditional branch entirely | Positive phrasing, `Krea2PromptWeight` negative inversion, or switch to `Krea 2 Raw` with CFG |
| Native `(word:1.3)` weights | Ignored by native Krea 2 | Word order + word budget, or wired `Krea2PromptWeight` node |
| Purple prose or conflicting styles (`flat vector` + `photorealistic bokeh`) | Competing tokens blur intent and drop details | Internally consistent style using real terms of art |
| Heavy style adjectives alongside S-Ref / Moodboard / LoRA | Text fights the reference image | Limit text to subject, action, environment, lighting, and crop |
| Flat booru tag soup for multi-character scenes | Loses attribute binding; tends toward posed front-facing shots | Separate full sentence per character describing traits, clothing, and actions |
| Color words alone | Less tactile depth than surfaces | Pair colors with materials (`matte chalky gouache`, `oxidized brass`, `heavy rib-knit wool`) |
| Treating Krea 2 Raw/Turbo as editors or long-text engines | Open checkpoints are T2I only; paragraph typography degrades | Route edits to Krea 3 / Qwen-Image-Edit / FLUX.2; long text to Ideogram 4.0 / GPT-Image 2 / Nano Banana |

## 2. Symptom-to-Fix Debugging Matrix

| Symptom | Likely Cause | Fix |
| --- | --- | --- |
| Feet or legs cut off despite `"full body shot"` | Subject placed first; abstract crop label ignored | Move **environment/space first**, place subject second with `"feet touching [surface]"` |
| Generic, unsmiling stock-photo headshot | Buzzwords, missing lens/light, or too-short local prompt | Remove quality stack; add candid action, directional light, lens, and film stock |
| Stiff, posed look instead of candid moment | Comma tags or flat tag list | Rewrite as flowing prose (or structured JSON) with active verbs |
| Prompt details silently ignored | Competing style cues, over-strong moodboard/S-Ref, or >512 tokens | Cut extra style adjectives, lower ref strength, move subject earlier, trim under ~300 words |
| Small micro-detail (e.g., breath vapor) missing | Even detailed long prompts drop low-salience details | Move detail earlier, give it stronger phrasing/lighting contrast, or use `Krea2PromptWeight` (`1.2–1.8`) |
| Reference colors bleed onto subject | S-Ref strength at extreme end of slider (conflicting reports: >80% or very low) | Move strength back toward `0.5` (50%), or switch to a Moodboard |
| Harsh artifacts, distortion, oversaturation on Turbo | CFG too high (`>0.0` Diffusers/CLI or `>1.0` ComfyUI/SGLang) or weight `>3.0` | Reset CFG to `0.0` (Diffusers/CLI) or `1.0` (ComfyUI/SGLang); keep weights in `1.1–3.0` or lower global `strength` to `0.6–0.8` |
| `Krea2PromptWeight` does nothing | `CONDITIONING` connected without patched `MODEL` | Wire **both** `MODEL` and `CONDITIONING` outputs into sampler |
| Parse error in weighted prompt | Nested parentheses or misplaced colon | Remove nesting; verify `(phrase:number)` syntax |
| Illustration drifts toward photography | Medium named too late or lacks physical rendering cues | Put medium in sentence 1; describe linework/flatness/pigment; add Style LoRA or `(photorealistic:-2)` inversion via `Krea2PromptWeight` |
| Unwanted element still appears | Positive-prompt negation or inert negative field | Rewrite positively, invert with `(concept:-1 to -3)`, or use `Raw` with CFG |
| Blurry/under-developed `Raw` output at `2048x2048`+ | `Raw` is trained up to ~1K; high-noise schedule dominates | Keep `Raw` at `<=1K–1.6 MP` (or manually adjust Shift); run `2K` on `Turbo` (`--mu 1.15`) |
| OOM in InvokeAI regional prompting or 2K local run | Quadratic dense attention mask memory or `bf16` footprint | Reduce resolution, disable regional prompting, switch to `FP8` (12–16 GB), or use multi-GPU tensor parallelism (`--tp-size`) |

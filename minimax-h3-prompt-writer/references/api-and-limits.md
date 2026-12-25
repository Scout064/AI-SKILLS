# MiniMax H3 Model Family, Limits & Production Workflow

Reference sheet for target selection, media constraints, prompt length caps, and 2K API workflows.

## 1. API Model Variants

| Model ID | Role / Host | Resolutions | Duration (int) | Prompt Limit | Key Notes |
| --- | --- | --- | --- | --- | --- |
| `MiniMax-H3` | Flagship (480P via RunningHub) | 480P, 768P, 2K | 4-15 s | <= 7,000 chars | Supports T2VA, I2VA/FL2VA, Ref2VA, and `adaptive` |
| `MiniMax-H3-Highspeed` | Quality / speed balance | 480P, 768P | 4-15 s | <= 7,000 chars | No 2K |
| `MiniMax-H3-Lite` | Lightweight variant | 480P, 768P | 4-15 s | <= 7,000 chars | No 2K; **no `adaptive` ratio** |
| `MiniMax-H3-Max` | Fast extended variant | 480P, 768P, 1080P (some hosts 480P/768P) | **5-15 s** (no 4 s) | **<= 50,000 chars** | Supports `extra.prompt_expansion_mode` (`disabled`, `fast`, `balanced` default, `quality`) |
| `MiniMax-H3-Max-Turbo` | Faster / lower-cost Max | 480P, 768P, 1080P | **5-15 s** (no 4 s) | <= 7,000 chars* | Supports `extra.prompt_expansion_mode`; verify provider cap |
| `MiniMax-H3-MG` | Hosted by MachGen | 768P, 2K | 4-15 s | <= 7,000 chars | No 480P draft tier |
| `MiniMax-H3-NC` | H3 Fast by Nunchux AI | 480P, 768P | 4-15 s | <= 7,000 chars | No 2K; **no `adaptive` ratio** |

*Official MiniMax docs explicitly state 50,000 chars for `MiniMax-H3-Max` and 7,000 chars for other models. Third-party web UIs sometimes enforce tighter limits (e.g., 2,000 chars) and may restrict duration to 5-15 s.

Notes on `extra.prompt_expansion_mode` (`MiniMax-H3-Max` / `Max-Turbo`):
- Default is `"balanced"` when omitted.
- On official API docs, pass only valid enum strings (never pass `"balance"`, empty strings, or booleans).
- When supplying a complete, hand-tuned structured H3 prompt and requiring exact reproducibility, set `extra.prompt_expansion_mode: "disabled"` (where supported by your host, e.g. fal/Magnific/Cloudflare) and pin a fixed seed if available.

## 2. Prompt Length Benchmarks

| Context | Limit / Target | Notes |
| --- | --- | --- |
| Official API (`MiniMax-H3` & most variants) | <= 7,000 chars | Hard limit (~1,000-1,270 English words rough estimate); exceeding triggers error `content[0].text too long` |
| Official API (`MiniMax-H3-Max`) | <= 50,000 chars | Useful for dense scripts; prompt clarity still beats raw length |
| Reduced third-party web UIs | Often <= 2,000 chars | Check UI counter before pasting a full `Ref2VA` prompt (typically 3,200-5,300 chars) |
| `Ref2VA` `detailed_description` | 350-500 English words | Official generation target; exempt when dialogue-dense or video-editing |
| Base main field | No hard official min/max | Worked examples ~80-100 words; minimum floor = subject + scene + action + style + sound |
| `overall_soundscape` | 1-4 English sentences | Single paragraph; no dialogue |
| `non_diegetic_music` | 1-3 English sentences | Or `N/A` |
| `AcademiaSD` LoRA captioning | 80 tokens (~60 words) | **Training-only cap, never an inference limit** |

## 3. Multimodal Input Limits (12-File Mixed Cap)

| Input | Keyframe Entry (`I2VA` / `FL2VA` / `L2VA`) | Reference Entry (`Ref2VA`) | Technical Limits |
| --- | --- | --- | --- |
| Images | 0, 1, or 2 (`first_frame` / `last_frame`) | <= 9 | JPG, JPEG, PNG, WEBP, HEIC, HEIF, GIF (1st frame); <= 30 MB/file; 256-5760 px; ratio 2:5 to 5:2 (0.4-2.5) |
| Video clips | Not allowed | <= 3 | 2-15 s/clip, combined <= 15 s; H.264/AVC or H.265/HEVC (AAC/MP3 audio); <= 50 MB/file; 256-5760 px; 23.976-60 FPS |
| Audio clips | Not allowed | <= 3 | 2-15 s/clip, combined <= 15 s; WAV, MP3; <= 15 MB/file; pair with image/video (required on several partner platforms) |
| Total mixed cap | Max 2 images (do not mix with refs) | **<= 12 files total** | Do **not** assume 9+3+3=15; API body <= 64 MB (use public URLs for large assets) |
| Aspect ratio (`ratio`) | Always `adaptive` (overrides ignored) | `adaptive` (default) or fixed | Fixed enums: `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16`. **`T2VA` requires a fixed value (cannot be `adaptive`).** |

Output baseline: 24 FPS video with native 32 kHz stereo audio.

## 4. Official 4-Step 2K Production Workflow

Open-weight checkpoints (`FL2VA`, `Ref2VA`) default to 768 px short side. True 2K (1440p short side) is generated via the hosted `H3-Regenerate-2K` module (in-context regeneration, not standard upscaling):

1. **Enrich (`H3-Context-IR`)**: Optionally send raw brief + media references to `/video-generation-v2-h3-context-ir` (`task_type=h3_context_ir`). This async endpoint returns `content.prompt` only (no video).
2. **Audit & Refine**: Verify timestamps, verbatim `<d>` lines, `<Picture N>` vs. `<Subject N>` mapping, `retention_analysis`, and sound-layer separation.
3. **Draft & Seed-Hunt (`480P` / `768P`)**: Test timing and framing cheaply at `480P` (or fast variants), then generate the keeper base video at `768P`.
4. **Regenerate at 2K (`H3-Regenerate-2K`)**: Call `/video-generation-v2-regeneration` with **the exact same final prompt**, all original references from the 768P run, and one `video_url` item with `role=base_video`. **Critical:** `base_video` **must contain an audio track** or async media validation rejects the job.

## 5. Distinct Products (Do Not Confuse)

- **`MiniMax-H3-Image`**: Standalone 4K still-image model (1-16 reference images, `disable_prompt_enhanced`, own guides `t2i-en.txt` / `edit-en.txt`).
- **Legacy `Hailuo 2.3` / `Hailuo 02` / `T2V-01-Director`**: Used 2,000-char caps, `prompt_optimizer`, `fast_pretreatment`, and inline bracket tags like `[Zoom In]` / `[Pan]`. Do not apply those defaults blindly to H3 v2 endpoints.

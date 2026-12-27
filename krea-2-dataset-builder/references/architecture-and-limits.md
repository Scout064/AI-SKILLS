# Krea 2 Architecture and Dataset Limits

## Model Variants and Common Misidentifications

| Model / Variant | Status & Release | Architecture & Encoder | Typical Inference | LoRA Role | License Summary |
| --- | --- | --- | --- | --- | --- |
| Krea 2 Raw (`krea/Krea-2-Raw`, gated) | Open weights (June 22/23, 2026) | Single-Stream DiT (~12B to 12.9B params), Qwen3-VL-4B-Instruct, Qwen-Image VAE | 28 steps, Diffusers `guidance_scale` 4.5 (Musubi 5.5); community tests also use 52 steps / CFG 3.5 | Base model for local LoRA training, post-training, and edit experiments | Krea 2 Community License (<$1M TTM revenue) |
| Krea 2 Turbo (`krea/Krea-2-Turbo`) | Open weights (8-step TDM-distilled) | Identical architecture to Raw | 8 steps, CFG 1.0 (Diffusers `guidance_scale` 0.0), `euler` / `simple`, `mu = 1.15` | Target model for fast inference (~2 s) with LoRAs trained on Raw | Krea 2 Community License (<$1M TTM revenue) |
| Krea 2 Cloud (`k2`, `k2-large`, Medium Turbo) | Proprietary API (May/June 2026) | Closed hosted models | Hosted (~15 s) | Cloud `/styles/train` endpoint (`k2` compatible with Turbo) | Krea Terms of Use |
| FLUX.1 Krea [dev] | Legacy open weights (July 31, 2025) | FLUX.1 architecture (12B), T5-XXL + CLIP-L, FLUX.1-[dev] AE | Guidance-distilled FLUX.1 ecosystem | **Incompatible** with Krea 2 LoRAs | BFL Non-Commercial License |

Note on parameter count: the Hugging Face model card lists 12B parameters while secondary analyses list ~12.9B; official model cards do not explain the delta. Always ignore forum posts attributing Krea 2 to FLUX/T5 or Wan 2.1.

Note on Krea 3: Krea 3 is a separate proprietary cloud model for instruction-based editing at native 2K (and 4K API output). Krea 2 handles open-weights style and LoRA training.

## Core Architectural Specs

- **Backbone**: Single-Stream DiT, 28 main blocks, 6144 hidden width.
- **Attention**: Grouped-Query Attention (48 Query / 12 Key-Value heads) with Gated Sigmoid Attention (chosen for smoother loss/gradient stability) and per-head QK-Norm.
- **MLP / Norm / PosEnc**: SwiGLU (4x expansion), Zero-Centered RMSNorm, standard residuals, 3D Axial RoPE `(t, h, w)` over concatenated text and image tokens.
- **Timestep Conditioning**: Lightweight Timestep Modulation (shared modulation vector + learnable per-block bias tables), freeing 20 to 30% of parameters compared to per-block MLPs.
- **Objective**: Flow Matching on `[0, 1]`. Progressive pretraining across 256 px, 512 px, and 1024 px, followed by midtraining, SFT, STPO, GRPO, and TDM distillation (Turbo).

## Text Encoder: Qwen3-VL-4B-Instruct & 12-Layer Fusion

- Krea 2 selected Qwen3-VL-4B-Instruct (over T5-XXL, T5Gemma, Qwen 2.5 VL, and umT5) for multimodal alignment and strong multilingual support.
- Instead of the final hidden layer, Krea 2 extracts **12 intermediate layers** at stride 3 (`hidden_states[2, 5, 8, ..., 35]`) and projects them via a bias-free `Linear(12 -> 1)` layer (`Krea2TextFusion`) plus text-refiner blocks. The `TextFusion` layer remains BF16 (unquantized) even under FP8/INT8 DiT quantization.
- **Practical impact**: Natural-language prose matches the encoder's strength. Scaling those 12 weights (for example via the community ComfyUI node `TS_Krea2TextFusion`) noticeably changes prompt adherence, demonstrating how sensitive conditioning is to encoder fusion.

## Conditioning Sequence Limit (512 Tokens)

- Both the Krea 2 reference encoder and Diffusers `Krea2Pipeline` enforce `max_sequence_length = 512` and silently truncate longer prompts.
- Community testing documented dropped trailing objects around 776 tokens, and ComfyUI's default prompt-expander node caps output at 512.
- Open ComfyUI issue #14782 documented a 3,785-character prompt yielding 708 Qwen3-VL token pairs (674 positions after a 34-token template prefix) producing a silent black/noisy output, whereas 512, 513, and 576 positions rendered cleanly. An Intel XPU follow-up also noted sensitivity to combined text+image sequence length modulo 256 under `--enable-triton-backend`.
- **Dataset rule**: Keep captions safely below **~500 content tokens** and place trigger word, framing, main subject, and core variable traits at the beginning of each `.txt` file.

## VAE, 16 px Raster Grid, and Latent Token Counts

Open-weights Krea 2 ships with the **Qwen-Image VAE** (`f8`, 16 channels). Combined with `patch_size = 2`, each latent token spans `8 x 2 = 16 px`. Always snap image width and height to multiples of 16 px.

| Square Resolution | Megapixels | Latent Grid (Tokens) | Image Tokens / Sample | Practical Use |
| --- | --- | --- | --- | --- |
| 512 x 512 px | 0.26 MP | 32 x 32 | 1,024 | Low-VRAM (12 to 16 GB), fast drafts, softer fine detail |
| 704 x 704 to 768 x 768 px | 0.50 to 0.59 MP | 44 x 44 to 48 x 48 | 1,936 to 2,304 | Balanced default for Character LoRAs |
| 1024 x 1024 px | 1.05 MP | 64 x 64 | 4,096 | Native pretraining target; standard for Style LoRAs and API |
| 1536 x 1536 px | 2.36 MP | 96 x 96 | 9,216 | Recommended preview resolution for fine style textures |

## CFG Formula Mismatch (Diffusers vs Musubi/ComfyUI)

| Framework | Formula | Raw Default | Turbo Default |
| --- | --- | --- | --- |
| Krea reference / Diffusers | `cond + g * (cond - uncond)` | `guidance_scale = 4.5` | `guidance_scale = 0.0` |
| Musubi Tuner / ComfyUI | `uncond + scale * (cond - uncond)` | `--guidance_scale 5.5` (CFG 5.5) | `--guidance_scale 1.0` (CFG 1.0) |

Algebraically, `scale = 1 + g`. Negative prompts only take effect when active CFG is enabled (on Raw, not on Turbo at CFG 1.0).

## Pretraining Data Lessons for Curated LoRA Sets

1. **No aggressive CLIP/IQA aesthetic filtering**: Krea avoided CLIP/IQA quality filters during pretraining because they falsely reject intentional motion blur, soft focus, and film grain. Filter duplicates, unreadable/corrupt assets, artifact triggers, and unwanted overlays instead.
2. **Avoid synthetic contamination**: Krea's technical report warns that even a small proportion of AI-generated images in pretraining distorts output distribution (easier to fit) and imposes a quality ceiling. Note an unresolved wording gap: the technical report emphasizes zero AI images in pretraining while the model card mentions "curated and synthetic training data" (likely post-training/STPO preference pairs, though not explicitly scoped).
3. **3-stage captioning recipe**: Krea used OCR for visible text, then a VLM given image + OCR + metadata for long captions, then LLM reformatting into varied lengths/formats.

## Quantization Quality Reference

For training/inference VRAM planning, `unsloth/Krea-2-Turbo-FP8` reports same-seed VGG LPIPS vs BF16 (quantizer-reported, lower is better):

- **FP8**: `0.172`
- **INT8**: `0.223` (requires `activation_value_lb = 1e-12` on torchao 0.13+)

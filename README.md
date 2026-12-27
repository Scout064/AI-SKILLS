# AI-SKILLS

Skills for AI coding agents ([OpenCode](https://opencode.ai)). Each folder is a
self-contained skill: a `SKILL.md` with `name`/`description` frontmatter and the
procedure an agent should follow.

Every skill here is battle-tested before it lands: most originate in my
personal-agent repo, generalized for reuse in any repo — every rule exists
because the from-memory version of the procedure caused a recorded mistake.

## Skills

| Folder | Use when |
|---|---|
| [`bug-review`](bug-review/SKILL.md) | An external bug review or security scan lands in the repo — verify claims against the code, push back where the threat model doesn't fit, slice fixes into releases, write regression tests that don't mock the failing layer. |
| [`plugin`](plugin/SKILL.md) | Authoring a plugin for an app's drop-in plugin system — the module contract, loader invariants, settings semantics, and prompt-injection guard implications. |
| [`release`](release/SKILL.md) | Shipping a version — pre-flight checks, the four-part gate, commit/tag/push, and the failure playbook for diverged remotes and swept-in files. |
| [`krea-2-prompting`](krea-2-prompting/SKILL.md) | Writing, expanding, converting, and debugging text-to-image prompts for Krea 2 (Raw, Turbo, Medium, Large, Medium Turbo) across hosted Krea web/API and local open-weights runtimes (ComfyUI, Diffusers, InvokeAI, SGLang). |
| [`ltx-2-3-prompt-writer`](ltx-2-3-prompt-writer/SKILL.md) | Writing, converting, and debugging prompts for Lightricks LTX-2.3 (T2V, I2V, FLF2V, IA2V, Dub-It, Retake) across ComfyUI, Diffusers, LTX Desktop, and the REST API — resolution/frame grids, guidance settings, negative prompts, and audio/subtitle hygiene. |
| [`wan-2-2-prompt-writer`](wan-2-2-prompt-writer/SKILL.md) | Writing, converting, and refining prompts for Alibaba Wan 2.2 video models (T2V-A14B, I2V-A14B, TI2V-5B, FLF2V, S2V-14B, Animate-14B, Fun/VACE) across ComfyUI, Diffusers, InvokeAI, and APIs — UMT5 natural-language formatting, negative prompt rules (CFG=1.0, NAG), and matching runtime settings. |
| [`minimax-h3-prompt-writer`](minimax-h3-prompt-writer/SKILL.md) | Writing, rewriting, and validating video-with-audio prompts for MiniMax H3 (Hailuo 3 / 3.0) across T2VA, I2VA, FL2VA, L2VA, and Ref2VA modes — shot timing, native 32 kHz audio layers, `<d>` dialogue tags, and multi-reference label mapping. |
| [`krea-2-dataset-builder`](krea-2-dataset-builder/SKILL.md) | Planning, curating, captioning, auditing, and configuring datasets for Krea 2 (K2) LoRA training across Style, Character/Identity, Pose, and Edit workflows — Booru-tag-to-prose conversion, the 512-token Qwen3-VL-4B conditioning limit, and Musubi Tuner `dataset_config.toml` generation. |

## Install

Copy (or symlink) a skill folder into your project's `.opencode/skills/`
directory — OpenCode discovers them automatically:

```bash
git clone https://github.com/Scout064/AI-SKILLS.git
cp -R AI-SKILLS/release  <your-project>/.opencode/skills/
```

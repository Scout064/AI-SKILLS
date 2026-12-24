# wan-2-2-prompt-writer

Portable **Agent Skill** (following the open `SKILL.md` Agent Skills specification) for writing, converting, and validating prompts for **Alibaba Wan 2.2** open-weights video models (`T2V-A14B`, `I2V-A14B`, `TI2V-5B`, `FLF2V`, `S2V-14B`, `Animate-14B`, and `Fun`/`VACE`).

## What's Inside

```text
wan-2-2-prompt-writer/
├── SKILL.md                           # Core routing, formulas, CFG=1.0 rules, output format, gotchas
├── references/
│   ├── vocabulary.md                  # Camera reliability table, lighting, color, motion carriers, positive rewrites
│   ├── negative-prompts.md            # Verbatim 137-char CN default, 145-char ComfyUI variant, EN presets, NAG setup
│   ├── models-and-settings.md         # Model matrix, MoE boundary ratios, VAE traps, sampling profiles, slow-mo fixes
│   └── examples-and-templates.md      # Copy-ready T2V/I2V/FLF2V prompts, JSON schema, SD/audio conversion playbooks
├── scripts/
│   └── validate_prompt.py             # Zero-dependency Python validator (limits, audio leaks, buzzwords, CFG=1.0, 4n+1)
└── README.md
```

## Installation

Unzip `wan-2-2-prompt-writer.zip` and copy the `wan-2-2-prompt-writer/` folder into your agent's skills directory:

| Tool | Project Scope | Global Scope |
| --- | --- | --- |
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| OpenCode | `.opencode/skills/` | `~/.config/opencode/skills/` |
| Codex CLI | `.codex/skills/` | `~/.codex/skills/` |
| Gemini CLI | `.gemini/skills/` | `~/.gemini/skills/` |
| Cursor | `.cursor/skills/` | `~/.cursor/skills/` |
| GitHub Copilot | `.github/skills/` | `~/.copilot/skills/` |
| Windsurf | `.windsurf/skills/` | `~/.codeium/windsurf/skills/` |

## Optional Prompt Validator CLI

Requires Python 3 (standard library only):

```bash
python wan-2-2-prompt-writer/scripts/validate_prompt.py \
  --mode i2v \
  --target api \
  --model i2v-a14b \
  --cfg 1.0 \
  --frames 81 --fps 16 --width 832 --height 480 \
  --prompt "The woman slowly turns her head toward the camera and smiles softly while her hair lifts gently in a light breeze. Her face stays calm and natural. Slow camera push-in toward a close-up, soft natural pacing."
```

Pass `--json` for structured output in agentic pipelines.

## Example Triggers

- "Write a Wan 2.2 T2V prompt for a rainy alleyway reveal ending on a neon sign."
- "Convert this SDXL tag prompt and dialogue script into a Wan 2.2 I2V prompt."
- "Why is my 4-step LightX2V Wan 2.2 workflow ignoring my negative prompt and looking like slow motion?"

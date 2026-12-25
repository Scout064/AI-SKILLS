# minimax-h3-prompt-writer

A portable Agent Skill for writing, rewriting, and validating **MiniMax H3 (Hailuo 3 / 3.0)** video-with-audio generation prompts across `T2VA`, `I2VA`, `FL2VA`, `L2VA`, and `Ref2VA` modes.

## Package Contents

```text
minimax-h3-prompt-writer/
├── SKILL.md                                # Primary skill instructions & routing logic
├── README.md                               # Installation & quick-start guide
├── references/
│   ├── base-modes.md                       # T2VA / I2VA / FL2VA / L2VA specs, camera table, examples
│   ├── ref2va-mode.md                      # Ref2VA 6-section schema, task types, labels, 15s template
│   ├── api-and-limits.md                   # Model family table, 12-file caps, length limits, 2K workflow
│   └── anti-patterns-and-fixes.md          # Common mistakes, positive constraints, pre-flight checklist
└── scripts/
    └── validate_h3_prompt.py               # Zero-dependency CLI prompt linter/validator
```

## Installation

Extract `minimax-h3-prompt-writer.zip` into your agent's skills directory:

- **Claude Code**: `~/.claude/skills/minimax-h3-prompt-writer/` (user-wide) or `.claude/skills/minimax-h3-prompt-writer/` (project-local)
- **Codex / generic Agent Skills tools**: `.agents/skills/minimax-h3-prompt-writer/`
- **Cursor / other file-reading agents**: Drop the folder in your workspace and reference `SKILL.md` in your rules or prompt.

## CLI Validator Usage

Requires Python 3.8+ (standard library only, no pip installs needed):

```bash
# Auto-detect mode (Base vs. Ref2VA) from stdin or file
python3 scripts/validate_h3_prompt.py prompt.txt

# Explicit mode, clip duration (seconds), and platform character cap
python3 scripts/validate_h3_prompt.py prompt.txt --mode ref2va --duration 15 --char-limit 7000
python3 scripts/validate_h3_prompt.py prompt.txt --mode fl2va --duration 8 --char-limit 2000
python3 scripts/validate_h3_prompt.py --mode t2va --duration 6 < prompt.txt
```

## Example Prompts to Trigger the Skill

- "Write an 8-second MiniMax H3 T2VA prompt for a rainy Tokyo alleyway coffee reveal with ambient sound and no music."
- "Convert this idea into an FL2VA prompt connecting start frame Picture 1 to end frame Picture 2 over 8 seconds."
- "Build a 15-second Ref2VA prompt: Picture 1 is my protagonist, Picture 2 is the opening harbor frame, Video 1 sets camera pacing, Audio 1 is a German voice-timbre reference, two German dialogue lines."
- "Audit this Hailuo 3 prompt for H3 errors and fix the camera tags and audio separation."

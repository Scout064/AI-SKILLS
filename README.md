# AI-SKILLS

Skills for AI coding agents ([OpenCode](https://opencode.ai)). Each folder is a
self-contained skill: a `SKILL.md` with `name`/`description` frontmatter and the
procedure an agent should follow.

These skills were written for — and battle-tested in — my
[personal-agent](https://github.com/Scout064/Agent) repo. Every rule in them
exists because the from-memory version of the procedure caused a recorded
mistake. Some references (files, versions, incident IDs) are specific to that
repo; the workflows themselves generalize.

## Skills

| Folder | Use when |
|---|---|
| [`bug-review`](bug-review/SKILL.md) | An external bug review or security scan lands in the repo — verify claims against the code, push back where the threat model doesn't fit, slice fixes into releases, write regression tests that don't mock the failing layer. |
| [`plugin`](plugin/SKILL.md) | Authoring a drop-in plugin for the personal agent — the module contract, loader invariants, settings semantics, and prompt-injection guard implications. |
| [`release`](release/SKILL.md) | Shipping a version — pre-flight checks, the four-part gate, commit/tag/push, and the failure playbook for diverged remotes and swept-in files. |

## Install

Copy (or symlink) a skill folder into your project's `.opencode/skills/`
directory — OpenCode discovers them automatically:

```bash
git clone https://github.com/Scout064/AI-SKILLS.git
cp -R AI-SKILLS/release  <your-project>/.opencode/skills/
```

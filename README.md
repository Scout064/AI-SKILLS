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

## Install

Copy (or symlink) a skill folder into your project's `.opencode/skills/`
directory — OpenCode discovers them automatically:

```bash
git clone https://github.com/Scout064/AI-SKILLS.git
cp -R AI-SKILLS/release  <your-project>/.opencode/skills/
```

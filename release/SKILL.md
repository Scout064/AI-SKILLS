---
name: Release personal-agent
description: Ship a version of the personal-agent repo — pre-flight checks, the four-part gate, commit/tag/push, and the failure playbook for diverged remotes and swept-in files. Use when the user asks to ship, release, tag, or bump a version.
---

# Releasing personal-agent

Every release follows the same sequence. Each step below carries an incident
that actually happened — follow the checklist and it doesn't happen again.
Never tag over a red gate.

## 1. Pre-flight

- `git status --short` — the tree must show ONLY the intended changes. The
  repo root accumulates local analysis docs that must NEVER be committed
  (all gitignored): `bug-review-*.md`, `bugfix-*.md`, `security-scan.md`,
  `deep-analysis.md`, `session-*.md`, `personal-agent-bug-report.md`,
  `error-trace/`, `upgrade.log`. If one shows up untracked, the ignore
  PATTERN is wrong — fix `.gitignore` before `git add -A`
  (v1.19.4 swept a review file into the release commit this way).
- `git fetch origin && git log --oneline HEAD..origin/main` — the user
  sometimes commits from the server (v1.17.4 shipped blind into that).
- `uv sync` if `pyproject.toml` dependencies changed since the last release
  (updates `uv.lock`, which is committed).

## 2. The gate — four parts, all green, in order

```bash
uv run ruff check .          # fix style first; --fix for safe autofixes
uv run pytest -q             # the suite is hermetic: a failure is real
for f in static/js/*.js; do node --check "$f"; done   # syntax only — no JS runner
uv run shellcheck install.sh upgrade.sh                # both stay shellcheck-clean
```

- A test that is genuinely environmental (blocked host, missing extra) must be
  named as such in the report — never ship blind, never tag around it.
- The uid-gated sandbox test (`test_sandbox_preexec_drops_uid_when_root`)
  skips on dev machines — it is verified in the Docker deployment only.

## 3. Version bump

- `version = "X.Y.Z"` in `pyproject.toml`.
- `uv.lock` changes with it — commit BOTH together.

## 4. Commit, tag, push

- The commit identity lives in the repo's local git config — never override
  it with another name. Agent-authored commits end with the trailer:

  ```
  Co-authored-by: GLM <noreply@z.ai>
  ```

- Then: `git tag vX.Y.Z` → `git push origin main` → `git push origin vX.Y.Z`.

## 5. Failure playbook

**Non-fast-forward push (the remote has user commits):**
inspect first (`git log --oneline HEAD..origin/main`), then
`git pull --rebase origin main` — NEVER merge-upgrade the user's commits
(AGENTS.md rule). User commits on the remote are work, not noise.

**The tag points at the pre-rebase commit:**
delete and re-point it — the remote tag must follow the rebased commit:

```bash
git tag -d vX.Y.Z && git tag vX.Y.Z
git push origin :refs/tags/vX.Y.Z && git push origin vX.Y.Z
```

**A review/analysis file got committed:** don't rewrite pushed history — a
follow-up commit beats a force-push. `git rm --cached <file>`, add the
missing ignore pattern, commit.

**Isolation-relevant changes** (Dockerfile, `app/tools/_sandbox.py`,
deploy scripts): verify the sandbox drop once in the built image, since the
local suite skips it:

```bash
docker compose build
docker compose run --rm app uv run pytest tests/test_shell.py -k drops_uid_when_root
```

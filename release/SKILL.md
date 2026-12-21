---
name: Release a repo version
description: Ship a version of a repo — pre-flight checks, the four-part gate, commit/tag/push, and the failure playbook for diverged remotes and swept-in files. Use when the user asks to ship, release, tag, or bump a version.
---

# Releasing a version

Every release follows the same sequence. Each step below carries an incident
that actually happened — follow the checklist and it doesn't happen again.
Never tag over a red gate.

## 1. Pre-flight

- `git status --short` — the tree must show ONLY the intended changes. Repo
  roots accumulate local analysis/review docs that must NEVER be committed
  (all gitignored). If one shows up untracked, the ignore PATTERN is wrong —
  fix `.gitignore` BEFORE `git add -A` (a review file has been swept into a
  release commit this way).
- `git fetch origin && git log --oneline HEAD..origin/main` — the user (or
  collaborators) sometimes commits from another machine; a release once
  shipped blind into that.
- Re-sync dependencies if the manifest changed since the last release
  (lockfiles are committed and must be regenerated, never hand-edited).

## 2. The gate — four parts, all green, in order

Run the parts the repo actually has, via its tool runner. Typical
Python + JS + shell repo:

```bash
uv run ruff check .          # fix style first; --fix for safe autofixes
uv run pytest -q             # a hermetic suite: a failure is real
for f in static/js/*.js; do node --check "$f"; done   # syntax only — no JS runner
uv run shellcheck install.sh upgrade.sh               # shipped scripts stay clean
```

- A test that is genuinely environmental (blocked host, missing optional
  dependency, wrong uid) must be named as such in the report — never ship
  blind, never tag around it.
- Environment-gated tests (root/uid drops, container-only paths) skip on
  dev machines — they are verified in the deployment environment only.

## 3. Version bump

- Bump the version in its single source (pyproject.toml, package.json, …) —
  no duplicated version strings to drift.
- The lockfile changes with it — commit BOTH together.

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
`git pull --rebase origin main` — NEVER merge-upgrade the user's commits.
User commits on the remote are work, not noise.

**The tag points at the pre-rebase commit:**
delete and re-point it — the remote tag must follow the rebased commit:

```bash
git tag -d vX.Y.Z && git tag vX.Y.Z
git push origin :refs/tags/vX.Y.Z && git push origin vX.Y.Z
```

**A review/analysis file got committed:** don't rewrite pushed history — a
follow-up commit beats a force-push. `git rm --cached <file>`, add the
missing ignore pattern, commit.

**Deployment-relevant changes** (Dockerfile, sandboxing, deploy/upgrade
scripts): deploy scripts carry load-bearing invariants — idempotency
markers, image-stamp/rollback coupling, health-check targets. When touching
them, verify in the built image or deployment what the local suite skips:

```bash
docker compose build
docker compose run --rm app <the skipped test>
```

---
name: Process a bug review
description: Work through an external bug review or security scan of this repo — verify claims against the code, push back where the threat model doesn't fit, slice into releases, and write regression tests that don't mock the failing layer. Use when a review file (bug-review-*.md, bugfix-*.md, security-scan.md) appears in the repo.
---

# Processing an external review

The user commissions external reviews and drops them into the repo as local
files ("be critical as always"). Three cycles so far (2026-12-02/03, 12-15,
12-16) — the loop below is what worked, and each rule earned its place.

## 1. Read, then check the status section FIRST

- Full read. Note which findings are VERIFIED (reproduced by the reviewer)
  vs READ (traced only) — VERIFIEDs get priority, READs need your own
  verification.
- **The recurring headline of every cycle: OUR OWN RECENT FIXES
  REGRESSING.** The fifth review mapped it explicitly: N-2→V-1, M-4→V-5,
  W-1→V-8, H-4→V-11 — plus the v1.19.3 shell check's own option-bypass hole
  (BUG-002). Read the "status of earlier findings" section before anything
  else: a one-layer-deep fix is this repo's default failure mode.

## 2. Verify before planning — don't implement from the review's text

- Reproduce every High/Critical against the cited code yourself.
- Run the EXISTING suite mid-build, not only at the end: when the v1.19.5
  IP-pinning change silently re-opened `file://` through urllib's default
  FileHandler, the OLD test (`test_web_read_ssrf_scheme_guard`) caught it.
- The product's trust model is documented and deliberate: personal,
  self-hosted, single user; plugins are trusted in-process code (PLUGINS.md).
  Push back where the review recommends enterprise machinery (per-run
  containers, exhaustive option parsers) — name the pushback in the plan and
  state what is accepted as residual and WHY. The user has consistently taken
  the scoped recommendation when it was argued, not just asserted.

## 3. Plan, decide, then slice

- Present the critical assessment in the conversation FIRST (confirmed
  findings, pushbacks, regressions-of-own-fixes), THEN a release slicing:
  hotfix (silent loss / security) → delivery correctness → hardening/lows.
- Every judgment call becomes a decision question WITH a recommendation.
- After the go-ahead: each slice ships as a full release (see the `release`
  skill — gate, commit, tag, push).

## 4. Test rules

- Don't mock the failing layer — test one layer deeper than the bug.
- **Strengthen the existing test that let the bug hide.** The Ollama
  self-hosted test's fake constructor never validated kwargs, which is
  exactly how the key-less-client bug survived until v1.19.1. The old pin is
  the best place for the new assertion.
- Known traps when writing review-driven tests (all cost real rounds):
  - `settings` is a PROXY — never `monkeypatch.setattr(settings, "x", …)`;
    use `wizard.save_*` or env vars + `reload_settings()`.
  - patching a module-level queue object does NOT redirect an already-blocked
    worker thread (the BUG-007 chase took three rounds) — settle, then drain
    the real queue instead of swapping it.
  - module worker flags and threads persist across tests; conftest sets env
    vars before any `app` import — hermetic tests need their own cleanup.
  - `store.connect()` caches the DDL per path (`_initialized`) — a test that
    deletes the db file mid-process must clear that set.

## 5. Document the decisions

- Every decision lands in AGENTS.md at the bar: *would an agent likely miss
  this without help?* Update the touched bullet; don't append essays.
- NEVER commit the review files themselves — they are gitignored local
  docs. If a name slips past the pattern (`bugfix-*` once did), extend
  `.gitignore` and untrack (see the release skill's pre-flight).

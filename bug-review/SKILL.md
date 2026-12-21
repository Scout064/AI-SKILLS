---
name: Process a bug review
description: Work through an external bug review or security scan of a repo — verify claims against the code, push back where the threat model doesn't fit, slice findings into releases, and write regression tests that don't mock the failing layer. Use when an external review, audit, or scan report is dropped into the repo.
---

# Processing an external review

The user commissions external reviews and drops them into the repo as local
files ("be critical as always"). The loop below is what worked across many
cycles — and each rule earned its place by costing a round when skipped.

## 1. Read, then check the status section FIRST

- Full read. Note which findings are VERIFIED (reproduced by the reviewer)
  vs READ (traced only) — VERIFIEDs get priority, READs need your own
  verification.
- **The recurring headline of every cycle: OUR OWN RECENT FIXES
  REGRESSING.** Reviews have mapped this explicitly — an earlier finding
  re-broken by a later change, and a fix whose own new code opened a new
  hole. Read the "status of earlier findings" section before anything else:
  a one-layer-deep fix is the default failure mode.

## 2. Verify before planning — don't implement from the review's text

- Reproduce every High/Critical against the cited code yourself.
- Run the EXISTING suite mid-build, not only at the end: when a hardening
  change silently re-opened an old hole, the OLD test for that hole is what
  caught it.
- Know the product's documented trust model — it is usually deliberate.
  Push back where the review recommends machinery that doesn't fit it
  (per-run containers and exhaustive option parsers for a personal,
  self-hosted, single-user app; enterprise auth for a local tool) — name
  the pushback in the plan and state what is accepted as residual and WHY.
  A scoped recommendation that is argued, not just asserted, gets taken.

## 3. Plan, decide, then slice

- Present the critical assessment in the conversation FIRST (confirmed
  findings, pushbacks, regressions-of-own-fixes), THEN a release slicing:
  hotfix (silent loss / security) → delivery correctness → hardening/lows.
- Every judgment call becomes a decision question WITH a recommendation.
- After the go-ahead: each slice ships as a full release (see the `release`
  skill if installed — gate, commit, tag, push).

## 4. Test rules

- Don't mock the failing layer — test one layer deeper than the bug.
- **Strengthen the existing test that let the bug hide.** A fake constructor
  that never validated its kwargs is exactly how a broken client survived
  until a review caught it; the old pin is the best place for the new
  assertion.
- Known traps when writing review-driven tests (all cost real rounds):
  - config objects that are proxies or import-time singletons —
    `monkeypatch.setattr` on them shadows the proxy and silently breaks
    reload. Change config through the real write path (settings file/API)
    or env vars + reload instead.
  - patching a module-level queue object does NOT redirect an
    already-blocked worker thread — settle, then drain the real queue
    instead of swapping it.
  - module worker flags and threads persist across tests, and env-var
    fixtures must run before the app module is imported — hermetic tests
    need their own cleanup.
  - schema/DDL caches keyed per path — a test that deletes the store file
    mid-process must clear that cache or it gets a schema-less connection.

## 5. Document the decisions

- Every decision lands in the repo's agent-instructions file (AGENTS.md or
  equivalent) at the bar: *would an agent likely miss this without help?*
  Update the touched bullet; don't append essays.
- NEVER commit the review files themselves — they are local docs. Keep them
  gitignored; if a file name slips past the ignore pattern, extend
  `.gitignore` and untrack the file (see the release skill's pre-flight).

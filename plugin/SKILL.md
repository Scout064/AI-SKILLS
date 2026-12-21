---
name: Author a plugin
description: Write a plugin for an app's drop-in plugin system — the module contract, loader invariants, settings semantics, and guard/tool-group implications. Use when the user wants a new integration or new tools for an app (or LLM agent) that loads plugins at runtime.
---

# Authoring a plugin

Plugins here are drop-in capability modules for the TARGET APP's runtime
plugin system — not OpenCode plugins/skills. They are trusted in-process
code, not sandboxed extensions; the app's security-model doc (if any) is the
authority. Read the app's plugin docs and ONE shipped reference
implementation before writing a new one — note how it validates paths and
identifiers and how it talks to its service. Where this skill names an
export or a path, substitute the app's actual contract: the failure modes
are the point, and they apply to any loader of this shape.

## The contract (the common shape)

A plugin is a Python module (or a package with `__init__.py`) discovered in
the app's plugin directories — typically a data dir (drop a file in,
reload, no rebuild) plus a repo dir, with defined precedence (e.g. first
match wins per name).

Required exports:

- `NAME` — matching the file/dir name, restricted charset (lowercase
  `[a-z0-9_-]`)
- `SCHEMAS` — tool declarations in the app's format (e.g. OpenAI
  function-calling), a list of dicts
- one function per declared tool name — the registry maps tool names to
  callables; a collision with a built-in tool refuses the WHOLE plugin
  (fail-soft, surfaced in the UI as an error, never a crash)

Optional but load-bearing: `DESCRIPTION`, `STATUS()` (connection state for
the UI), `CONTEXT_BLOCK()` (a line appended to the system prompt when
loaded), `SETTINGS_KEYS` (the settings form).

Functions return STRINGS — an LLM reads them. Raise actionable error
messages; the dispatcher turns any exception into an error string the model
sees, so the agent loop never crashes on plugin bugs.

## Loader invariants — don't break these

- the module lands in `sys.modules` BEFORE `exec_module` — dataclasses with
  `from __future__ import annotations` resolve string annotations through it
- packages get `submodule_search_locations` — `from . import helper` works
- `unload()` reverses exactly the plugin-added names — a reload must not
  leak tools into the registry
- on a failed load, pop the half-loaded module back out of `sys.modules`

## Settings

- `SETTINGS_KEYS` declares the form:
  `{"key": {"label": "…", "secret": True/False}}`
- values persist NAMESPACED (e.g. under a `plugins` key in the app's
  settings store) — never top-level, where they'd collide with app settings
- **blank means KEEP-STORED** — an inverted semantics (blank wipes the
  stored secret) shipped once; pin it with a roundtrip test

## Guard and tool-group implications

- Plugin tools are ACTING tools. If the app has a prompt-injection guard, a
  turn that read untrusted content (mail, web pages, calendar invites,
  fetched files) locks ALL plugin tools for the rest of that turn — a
  hostile mail must not drive a smart-home lock through your plugin. Design
  accordingly; the guard's error text tells the model to ask the user to
  re-request in a fresh message.
- If the app groups tools for on/off UIs, plugin tools should report a
  dynamic `"plugins"` group automatically — the toggle appears while a
  plugin is loaded and disappears when none is; no per-plugin registration
  code, and the settings endpoint must accept that group name or the
  switch silently stops persisting.

## Zero-frontend rule

UI surfaces (plugin list, settings forms, status chips) render ENTIRELY from
the plugin's declarations (`NAME`, `DESCRIPTION`, `SETTINGS_KEYS`, `STATUS`)
— a new plugin needs NO frontend change. Import/validation failures become
shown errors, never crashes.

## Hardening patterns (both from real findings)

- validate identifiers that reach URLs or paths: regex-check entity/service
  ids so `../`-style path tricks are impossible by construction, and
  user-supplied `data` can never override an explicit id
- refuse "root" targets BEFORE any filesystem write — reject the sanctioned
  root itself (empty/dot/traversal paths); a mid-write failure once left a
  file OUTSIDE the root
- destructive actions go through the prompt's confirm-first contract

## Testing

Write the plugin into a temp discovery dir, load it, assert registry/schema
contents, and probe the fail-soft paths (bad import, missing function, name
collision). If the app has an injection guard: pin that a turn marked as
having read untrusted content answers "locked" for every plugin tool.

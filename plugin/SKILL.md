---
name: Author a personal-agent plugin
description: Write a drop-in plugin for the personal agent (the app this repo builds) — the module contract, loader invariants, settings semantics, and the guard/tool-group implications. Use when the user wants a new integration or new tools for their agent (Obsidian-style notes, Home Assistant-style services).
---

# Authoring a personal-agent plugin

Plugins are drop-in capability modules for the APP this repo builds — not
OpenCode plugins. They are trusted in-process code; PLUGINS.md is the
security model. Read one reference implementation before writing a new one:

- `examples/plugins/obsidian.py` — note search/read/write with path validation
- `examples/plugins/homeassistant.py` — REST + Bearer, identifier validation

## The contract

A plugin is a Python module (or a package with `__init__.py`) discovered at:

- `<data_dir>/plugins/` — the Docker volume: drop a file in, Reload in the
  wizard, no rebuild
- repo `plugins/` — first match wins per name

Required exports:

- `NAME` — must match the file/dir name (lowercase `[a-z0-9_-]`)
- `SCHEMAS` — OpenAI function-calling format, a list of dicts
- one function per `schema["function"]["name"]` — the registry maps tool
  names to callables; a collision with a built-in tool refuses the WHOLE
  plugin (fail-soft, shown in the wizard as an error)

Optional: `DESCRIPTION`, `STATUS()` (connection state for the wizard),
`CONTEXT_BLOCK()` (a line appended to the system prompt when loaded),
`SETTINGS_KEYS` (the wizard form).

Functions return STRINGS — the model reads them. Raise actionable error
messages; `dispatch()` turns any exception into an error string the model
sees, so the agent loop never crashes on plugin bugs.

## Loader invariants (N-4, v1.18.1 — don't break these)

- the module lands in `sys.modules` BEFORE `exec_module` — dataclasses with
  `from __future__ import annotations` resolve string annotations through it
- packages get `submodule_search_locations` — `from . import helper` works
- `unload()` reverses exactly the plugin-added names; a Reload must not
  leak tools into the registry

## Settings

- `SETTINGS_KEYS` declares the wizard form:
  `{"key": {"label": "…", "secret": True/False}}`
- values persist in settings.json under the namespaced `plugins` key
- **blank means KEEP-STORED** — an inverted semantics shipped once; the
  roundtrip test (`tests/test_plugins.py`) pins it

## Guard and tool-group implications (v1.18.x/v1.19.x)

- Plugin tools sit behind the R-1 prompt-injection guard: a turn that read
  untrusted content (mail, web pages, calendar invites, files) locks ALL
  plugin tools for the rest of that turn — a hostile mail must not drive a
  smart-home lock through your plugin. Design accordingly; the guard's error
  text tells the model to ask the user to re-request in a fresh message.
- Plugin tools report the dynamic `"plugins"` tool group automatically —
  the drawer toggle appears while a plugin is loaded; no registration code.

## Zero-frontend rule

The wizard's Plugins step and the status chips render ENTIRELY from the
plugin's declarations (`NAME`, `DESCRIPTION`, `SETTINGS_KEYS`, `STATUS`) — a
new plugin needs NO frontend change. Import/validation failures become
`_errors` entries shown in the wizard, never crashes.

## Hardening patterns from the examples (both from real findings)

- validate identifiers that reach URLs: homeassistant regex-checks
  entity/service ids, so `../`-style path tricks are impossible by
  construction, and `data` can never override the explicit `entity_id`
- refuse "root" targets BEFORE any filesystem write: obsidian rejects the
  vault itself (empty/dot/traversal paths) — a mid-write failure once left a
  file outside the vault (N-3)
- destructive actions go through the prompt's confirm-first contract

## Testing

`tests/test_plugins.py` shows the pattern: write the plugin into a temp
`data/plugins` dir, `plugins.load()`, assert REGISTRY/SCHEMAS contents, and
probe the fail-soft paths (bad import, missing function, name collision).
To pin the guard: `agent._dispatch_tool_call` with a
`{"untrusted_read": True}` state must answer "locked" for every plugin tool.

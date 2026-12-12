# CLAUDE.md (integration repo)

Guidance for any coding agent or person working in this repo. Keep it current:
update **Status** in every change that alters behavior or the plan.

## What this is

The Home Assistant custom integration for the Video Assistant server
(`bb12489/video-assistant`, which has the main CLAUDE.md with the project goal
and the Music Assistant guiding principle: **work and look like Music
Assistant, for video**). Fork of adocampo's integration (MIT; keep his notice).

Domain `video_assistant`. It talks to the server with an API token
(`Authorization: Bearer vat_...`), makes one `media_player` per VA player,
exposes voice search/play tools to Assist (`llm.py`), and (new) adds a sidebar
panel.

## Code map (`custom_components/video_assistant/`)

| File | Does |
|---|---|
| `__init__.py` | Entry setup/unload, coordinator, registers the panel |
| `client.py`, `coordinator.py` | Async HTTP client; polling (10 s) of players and now-playing |
| `media_player.py`, `llm.py` | Entities; Assist tools |
| `config_flow.py` | URL + token; options flow (panel on/off, Panel URL) |
| `panel.py`, `panelurl.py`, `frontend/va-panel.js` | Sidebar panel. `panelurl.py` is pure (unit tested) |

## Things easy to get wrong

- **`panel_iframe` was removed from HA in 2024.11.** The panel is a small custom
  panel (`panel_custom`) whose web component draws an `<iframe>`. Do not go back
  to `panel_iframe`.
- The frame loads the server's own web UI, which logs in with a **cookie**
  (SameSite=lax), not the API token. The user logs in once inside the panel.
  Cookies work in the frame only when HA and the server share the same site
  (same host name, ports may differ). Different domains will likely need the
  cookie changed server-side (SameSite=None; Secure), which is not done.
- HA on https cannot frame an http server (mixed content). The panel shows a
  message with a link instead. Use the **Panel URL** option for an https address.

## Commands

```bash
python3 -m pytest tests      # pure tests only (no HA installed)
node --check custom_components/video_assistant/frontend/va-panel.js
```

Releases: bump `manifest.json`, add a CHANGELOG entry, tag `vX.Y.Z`.

## Status

Last updated: 2026-12-12. Version 0.7.0 (branch `feature/ha-panel`, not merged).

- Sidebar panel added (see above). Only the pure URL logic has tests.
  **Nothing has run inside a real Home Assistant**: `panel.py`, the options
  flow and `va-panel.js` were written from HA core source and docs and only
  syntax-checked. There is no HA test harness in this repo yet.
- Panel opens the server's new `/players` page (all players and what each is
  playing). That page is in the server repo, branch `feature/ha-panel-players`.
- Not done: panel entry for the server's login when sites differ; showing
  handoff status; Apple TV; a media browser in the integration; a HA test harness.

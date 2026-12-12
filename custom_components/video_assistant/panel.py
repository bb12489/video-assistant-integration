"""Sidebar panel: the Video Assistant web UI inside Home Assistant.

panel_iframe was removed from HA in 2024.11, so this registers a small custom
panel (frontend/va-panel.js) that draws a full-size frame of the server.
Written from HA core source and docs; not run inside a real HA yet."""
from __future__ import annotations

import logging
from pathlib import Path

from homeassistant.components import panel_custom
from homeassistant.components.frontend import async_remove_panel
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant

from .const import CONF_PANEL_URL, CONF_SHOW_PANEL, CONF_URL, DOMAIN
from .panelurl import PANEL_PATH, panel_target

_LOGGER = logging.getLogger(__name__)
_STATIC = f"/{DOMAIN}_static"
_KEY = f"{DOMAIN}_static_registered"


async def async_register_panel(hass: HomeAssistant, entry) -> None:
    """Add (or refresh) the sidebar entry for this server."""
    async_unregister_panel(hass)
    if not entry.options.get(CONF_SHOW_PANEL, True):
        return
    try:
        url = panel_target(entry.data[CONF_URL], entry.options.get(CONF_PANEL_URL, ""))
    except ValueError as err:
        _LOGGER.warning("Video Assistant panel not shown: %s", err)
        return
    if not hass.data.get(_KEY):
        folder = str(Path(__file__).parent / "frontend")
        await hass.http.async_register_static_paths(
            [StaticPathConfig(_STATIC, folder, cache_headers=False)])
        hass.data[_KEY] = True
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_PATH,
        webcomponent_name="video-assistant-panel",
        sidebar_title="Video Assistant",
        sidebar_icon="mdi:television-play",
        module_url=f"{_STATIC}/va-panel.js",
        config={"url": url},
        require_admin=False,
    )


def async_unregister_panel(hass: HomeAssistant) -> None:
    async_remove_panel(hass, PANEL_PATH, warn_if_unknown=False)

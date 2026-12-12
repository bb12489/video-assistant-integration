"""Pure helpers for the sidebar panel (no Home Assistant imports, so they can
be unit tested without HA)."""
from urllib.parse import urlparse

PANEL_PATH = "video-assistant"      # sidebar URL inside HA: /video-assistant
LANDING = "/players"                # the players overview in the web UI


def panel_target(server_url: str, panel_url: str = "") -> str:
    """The URL the browser loads inside the panel.

    `panel_url` is for when the browser reaches the server at a different
    address than Home Assistant does (e.g. HA uses http://va:8099 inside the
    LAN, the browser needs https://va.example.com). Empty means "same as the
    server URL". Raises ValueError for anything that is not http(s)."""
    base = (panel_url or server_url).strip().rstrip("/")
    u = urlparse(base)
    if u.scheme not in ("http", "https") or not u.netloc:
        raise ValueError(f"not an http(s) URL: {base!r}")
    return base + LANDING

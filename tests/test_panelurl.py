import importlib.util
import pathlib

import pytest

spec = importlib.util.spec_from_file_location(
    "panelurl", pathlib.Path(__file__).parents[1] / "custom_components/video_assistant/panelurl.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def test_defaults_to_server_url_with_players_landing():
    assert m.panel_target("http://va.local:8098/") == "http://va.local:8098/players"


def test_panel_url_overrides_server_url():
    assert m.panel_target("http://va:8099", " https://va.example.com/ ") == "https://va.example.com/players"


@pytest.mark.parametrize("bad", ["ftp://x", "va.local:8098", "javascript:alert(1)", "http://"])
def test_rejects_non_http(bad):
    with pytest.raises(ValueError):
        m.panel_target("http://ok:1", bad)

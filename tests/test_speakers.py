"""The demo house's speakers and television (ovos-PHAL-plugin-media-output's contract)."""
import pytest

pytest.importorskip("ovos_phal_plugin_media_output")
from ovos_phal_plugin_media_output import OutputError  # noqa: E402

from ovos_home_plugin_demo.speakers import DemoOutputs  # noqa: E402


def test_the_radio_plays_pauses_and_stops():
    p, told = DemoOutputs(), []
    p.on_changed = lambda: told.append(1)
    assert {o["room"] for o in p.outputs()} == {"Living room", "Kitchen", "Bedroom"}
    p.play("radio", "https://example.org/a.mp3", {"title": "Jazz"})
    assert p.state("radio") == {"state": "playing", "volume": 0.4, "title": "Jazz"}
    p.control("radio", "pause")
    p.set_volume("radio", 1.4)
    assert p.state("radio")["state"] == "paused" and p.state("radio")["volume"] == 1.0
    p.control("radio", "stop")
    assert p.state("radio") == {"state": "idle", "volume": 1.0} and len(told) == 4


def test_only_the_television_shows_a_picture():
    p = DemoOutputs({"language": "da-DK"})
    p.play("tv", "https://example.org/a.mp4", {"title": "Film", "video": True})
    with pytest.raises(OutputError):
        p.play("radio", "https://example.org/a.mp4", {"video": True})
    with pytest.raises(OutputError):
        p.control("nothing", "stop")
    assert [o["room"] for o in p.outputs() if o.get("video")] == ["Stue"]

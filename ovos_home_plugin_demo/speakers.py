"""The demo house's speakers and screens, for ovos-PHAL-plugin-media-output.

A television in the living room, a radio in the kitchen and a speaker in the bedroom that
aren't there: they say they play what they are given, can be paused, stopped, and turned up
and down, and make no sound. So "play the radio in the kitchen" and the buttons for it can
be tried and shown without any hardware.

Only loaded where ovos-PHAL-plugin-media-output is installed. In mycroft.conf:

    "PHAL": {"ovos-PHAL-plugin-media-output": {"plugins": {"demo": {"language": "en"}}}}
"""
from __future__ import annotations

from typing import Any

from ovos_phal_plugin_media_output import OutputError, OutputPlugin

from . import NAMES

SPEAKERS = {
    "en": {"tv": "Television", "radio": "Kitchen radio", "speaker": "Bedroom speaker"},
    "da": {"tv": "Fjernsyn", "radio": "Køkkenradio", "speaker": "Soveværelseshøjttaler"},
}


class DemoOutputs(OutputPlugin):
    """A television and two speakers that only say they play."""

    name = "demo"
    display_name = "Demo house"

    def __init__(self, config=None, bus=None):
        super().__init__(config, bus)
        language = str(self.config.get("language") or "en")[:2]
        rooms, names = NAMES.get(language, NAMES["en"]), SPEAKERS.get(language, SPEAKERS["en"])
        self._outputs = {key: {"id": key, "name": names[key], "room": rooms[room], "state": "idle", "volume": 0.4}
                         for key, room in (("tv", "living"), ("radio", "kitchen"), ("speaker", "bedroom"))}
        self._outputs["tv"].update(video=True, tv=True)
        self._playing: dict[str, dict[str, Any]] = {}

    def _get(self, output_id):
        if output_id not in self._outputs:
            raise OutputError("not_found", output_id)
        return self._outputs[output_id]

    def outputs(self):
        return [dict(o) for o in self._outputs.values()]

    def play(self, output_id, uri, meta):
        out = self._get(output_id)
        if meta.get("video") and not out.get("video"):
            raise OutputError("no_screen", out["name"])
        self._playing[output_id] = {k: meta[k] for k in ("title", "artist", "album", "image") if meta.get(k)}
        out["state"] = "playing"
        self.on_changed()

    def control(self, output_id, action):
        out = self._get(output_id)
        out["state"] = {"pause": "paused", "resume": "playing", "stop": "idle"}[action]
        if action == "stop":
            self._playing.pop(output_id, None)
        self.on_changed()

    def set_volume(self, output_id, volume):
        self._get(output_id)["volume"] = max(0.0, min(1.0, float(volume)))
        self.on_changed()

    def state(self, output_id):
        out = self._get(output_id)
        return {"state": out["state"], "volume": out["volume"], **self._playing.get(output_id, {})}

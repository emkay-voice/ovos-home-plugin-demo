"""The demo house in the real manager, on a bus."""
import json
import threading
import time

from ovos_bus_client.message import Message

from ovos_home_plugin_demo import DemoBrand
from ovos_phal_plugin_home import HomePlugin
from ovos_phal_plugin_home.brand import CAPABILITIES, KINDS


class FakeBus:
    def __init__(self):
        self.handlers, self.emitted, self.lock = {}, [], threading.Lock()

    def on(self, t, h):
        self.handlers.setdefault(t, []).append(h)

    def once(self, t, h):
        self.on(t, h)

    def remove(self, t, h):
        pass

    def emit(self, m):
        json.dumps(m.data)
        with self.lock:
            self.emitted.append(m)
        for h in list(self.handlers.get(m.msg_type, [])):
            h(m)

    def last(self, t):
        with self.lock:
            return next((m for m in reversed(self.emitted) if m.msg_type == t), None)


def start(tmp_path, **config):
    bus = FakeBus()
    brand = DemoBrand(config)
    p = HomePlugin(bus=bus, config={"data_dir": str(tmp_path)}, brands={"demo": brand})
    end = time.time() + 3
    while p.status.get("demo") != "ok" and time.time() < end:
        time.sleep(0.02)
    return bus, brand, p


def ask(bus, t, data=None):
    bus.emit(Message(t, data or {}))
    return bus.last(t + ".response").data


def test_the_house_uses_only_the_contract(tmp_path):
    bus, _, p = start(tmp_path)
    home = ask(bus, "ovos.home.get")
    assert len(home["rooms"]) == 5 and len(home["scenes"]) == 2
    for d in home["devices"]:
        assert d["kind"] in KINDS and set(d["capabilities"]) <= CAPABILITIES, d
    used = set().union(*(d["capabilities"] for d in home["devices"]))
    assert used == CAPABILITIES - {"smoke"}        # every capability but smoke is shown
    p.shutdown()


def test_danish_names(tmp_path):
    bus, _, p = start(tmp_path, language="da")
    assert ask(bus, "ovos.home.find", {"text": "standerlampen"})["match"] == "demo:floor"
    assert ask(bus, "ovos.home.find", {"text": "køkkenet", "kind": "light"})["match"] == "home:køkken"
    p.shutdown()


def test_turn_down_the_living_room(tmp_path):
    bus, brand, p = start(tmp_path)
    r = ask(bus, "ovos.home.set", {"target": {"rooms": ["home:living-room"], "kind": "light"},
                                   "change": {"brightness": -20}})
    assert r["ok"]
    assert brand._device("ceiling").state == {"on": True, "brightness": 50, "color_temp": 2700}
    p.shutdown()


def test_heat(tmp_path):
    bus, brand, p = start(tmp_path)
    radiator = ask(bus, "ovos.home.find", {"text": "radiator"})["match"]
    r = ask(bus, "ovos.home.set", {"target": {"devices": [radiator]}, "change": {"target_temperature": 15}})
    assert r["ok"] and brand._device("radiator").state["target_temperature"] == 30
    p.shutdown()


def test_movie_scene(tmp_path):
    bus, brand, p = start(tmp_path)
    assert ask(bus, "ovos.home.scene.activate", {"id": "demo:movie"})["ok"]
    assert brand._device("strip").state["brightness"] == 20
    assert brand._device("blind").state["position"] == 0
    assert not brand._device("ceiling").state["on"]
    p.shutdown()


def test_a_leak(tmp_path):
    bus, brand, p = start(tmp_path)
    brand.simulate("leak.detected", "leak")
    ev = bus.last("ovos.home.event").data
    assert ev["type"] == "leak.detected" and ev["announce"] and ev["room"] == "home:bathroom"
    assert ask(bus, "ovos.home.device.get", {"id": "demo:leak"})["device"]["state"]["leak"] is True
    p.shutdown()


def test_events_by_themselves(tmp_path):
    bus, _, p = start(tmp_path, events=0.05)
    end = time.time() + 3
    while bus.last("ovos.home.event") is None and time.time() < end:
        time.sleep(0.02)
    assert bus.last("ovos.home.event") is not None
    p.shutdown()


def test_found_by_its_entry_point():
    from ovos_phal_plugin_home import find_brands
    assert find_brands()["demo"] is DemoBrand

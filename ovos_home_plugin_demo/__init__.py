"""ovos-home-plugin-demo: a demo house for ovos-PHAL-plugin-home.

A whole house that isn't there – lights, heat, blinds, an air purifier,
sensors, a plant, a car, the weather, buttons and scenes – so the home contract can be tried, tested and
shown without any hardware: by the manager's tests, in the control panel, in
Emkay Dev, and by anyone writing a skill for the home.

It behaves like a real brand: what you set is kept and reported back, the
scenes change the lights, and if you ask it to, things happen by themselves
(a door opens, someone walks by, a button is pressed).

Configuration, in mycroft.conf:

    "PHAL": {
      "ovos-PHAL-plugin-home": {
        "brands": {
          "demo": {
            "enabled": true,
            "language": "en",   # the house's names: "en" or "da"
            "events": 0         # seconds between made-up events (0: none)
          }
        }
      }
    }
"""
from __future__ import annotations

import asyncio
import copy
import random
from typing import Optional

from ovos_phal_plugin_home import BrandHome, Device, HomeBrand, Result, Room, Scene

DIMMABLE = {"on_off": {}, "brightness": {}}
WHITE = {"on_off": {}, "brightness": {}, "color_temp": {"min": 2200, "max": 4000}}
COLOUR = {"on_off": {}, "brightness": {}, "color_temp": {"min": 2000, "max": 6500}, "color": {}}

NAMES = {
    "en": {
        "living": "Living room", "kitchen": "Kitchen", "bedroom": "Bedroom",
        "bathroom": "Bathroom", "hall": "Hallway",
        "ceiling": "Ceiling lamp", "floor": "Floor lamp", "strip": "Light strip",
        "kitchen_ceiling": "Ceiling lamp", "spots": "Spots", "coffee": "Coffee machine",
        "bedside": "Bedside lamp", "blind": "Blind", "radiator": "Radiator",
        "purifier": "Air purifier", "air": "Air sensor", "door": "Front door",
        "motion": "Motion sensor", "leak": "Water sensor", "remote": "Remote",
        "plant": "Monstera", "car": "Car", "weather": "Weather", "price": "Electricity price",
        "night": "Good night", "movie": "Movie",
    },
    "da": {
        "living": "Stue", "kitchen": "Køkken", "bedroom": "Soveværelse",
        "bathroom": "Badeværelse", "hall": "Entré",
        "ceiling": "Loftlampe", "floor": "Standerlampe", "strip": "Lyskæde",
        "kitchen_ceiling": "Loftlampe", "spots": "Spots", "coffee": "Kaffemaskine",
        "bedside": "Sengelampe", "blind": "Rullegardin", "radiator": "Radiator",
        "purifier": "Luftrenser", "air": "Luftmåler", "door": "Hoveddør",
        "motion": "Bevægelsessensor", "leak": "Vandsensor", "remote": "Fjernbetjening",
        "plant": "Monstera", "car": "Bil", "weather": "Vejret", "price": "Elpris",
        "night": "Godnat", "movie": "Film",
    },
}

#: events made up when "events" is on, with the device they happen on
RANDOM_EVENTS = [
    ("contact.opened", "door"), ("contact.closed", "door"),
    ("motion.detected", "motion"), ("motion.cleared", "motion"),
    ("button.pressed", "remote"),
]


def the_house(n: dict) -> BrandHome:
    rooms = [Room(r, n[r]) for r in ("living", "kitchen", "bedroom", "bathroom", "hall")]
    D = Device
    devices = [
        D("ceiling", n["ceiling"], "light", copy.deepcopy(WHITE),
          {"on": True, "brightness": 70, "color_temp": 2700}, "living"),
        D("floor", n["floor"], "light", copy.deepcopy(DIMMABLE), {"on": False, "brightness": 100}, "living"),
        D("strip", n["strip"], "light", copy.deepcopy(COLOUR),
          {"on": False, "brightness": 60, "color_temp": 2700, "color": {"h": 30, "s": 80}}, "living"),
        D("blind", n["blind"], "blind", {"position": {}}, {"position": 100}, "living"),
        D("radiator", n["radiator"], "climate",
          {"temperature": {}, "target_temperature": {"min": 5, "max": 30, "step": 0.5},
           "heating": {"modes": ["heat", "off", "auto"]}},
          {"temperature": 20.5, "target_temperature": 21.0, "heating": "auto"}, "living"),
        D("purifier", n["purifier"], "air_purifier",
          {"on_off": {}, "mode": {"modes": ["auto", "low", "medium", "high"]}, "pm25": {}},
          {"on": True, "mode": "auto", "pm25": 6}, "living"),
        D("air", n["air"], "sensor",
          {"temperature": {}, "humidity": {}, "co2": {}, "voc": {}, "battery": {}},
          {"temperature": 21.2, "humidity": 44, "co2": 620, "voc": 90, "battery": 80}, "living"),
        D("kitchen_ceiling", n["kitchen_ceiling"], "light", copy.deepcopy(WHITE),
          {"on": False, "brightness": 100, "color_temp": 3500}, "kitchen"),
        D("spots", n["spots"], "light", copy.deepcopy(DIMMABLE), {"on": False, "brightness": 80}, "kitchen"),
        D("coffee", n["coffee"], "outlet", {"on_off": {}, "power": {}, "energy": {}},
          {"on": False, "power": 0.0, "energy": 41.7}, "kitchen"),
        D("bedside", n["bedside"], "light", copy.deepcopy(WHITE),
          {"on": False, "brightness": 30, "color_temp": 2200}, "bedroom"),
        D("leak", n["leak"], "sensor", {"leak": {}, "battery": {}}, {"leak": False, "battery": 95}, "bathroom"),
        D("door", n["door"], "sensor", {"contact": {}, "battery": {}}, {"open": False, "battery": 70}, "hall"),
        D("motion", n["motion"], "sensor", {"motion": {}, "illuminance": {}, "battery": {}},
          {"motion": False, "illuminance": 40, "battery": 60}, "hall"),
        D("remote", n["remote"], "button", {"button": {}, "battery": {}}, {"battery": 55}, "living"),
        D("plant", n["plant"], "plant", {"soil_moisture": {}, "thirsty": {}, "battery": {}},
          {"soil_moisture": 12, "thirsty": True, "battery": 85}, "living"),
        # outside, so in no room
        D("car", n["car"], "sensor", {"battery": {}, "charging": {}, "plugged": {}, "range": {}},
          {"battery": 64, "charging": True, "plugged": True, "range": 210}),
        D("weather", n["weather"], "weather", {"condition": {}, "temperature": {}, "humidity": {}},
          {"condition": "partly_cloudy", "temperature": 7.5, "humidity": 81}),
        D("price", n["price"], "sensor", {"price": {"currency": "DKK"}}, {"price": 1.85}),
    ]
    scenes = [Scene("night", n["night"]), Scene("movie", n["movie"], "living")]
    return BrandHome(rooms, devices, scenes)


class DemoBrand(HomeBrand):
    name = "demo"
    display_name = "Demo house"

    def __init__(self, config: Optional[dict] = None, storage=None):
        super().__init__(config, storage)
        names = NAMES.get(str(self.config.get("language", "en"))[:2], NAMES["en"])
        self.house = the_house(names)
        self.every = float(self.config.get("events", 0) or 0)
        self._task: Optional[asyncio.Task] = None

    def _device(self, device_id: str) -> Optional[Device]:
        return next((d for d in self.house.devices if d.id == device_id), None)

    async def start(self) -> None:
        if self.every > 0:
            self._task = asyncio.get_running_loop().create_task(self._happenings())

    async def stop(self) -> None:
        if self._task:
            self._task.cancel()

    async def get_home(self) -> BrandHome:
        return copy.deepcopy(self.house)

    async def set(self, changes, transition_ms=None):
        results = []
        for device_id, values in changes.items():
            dev = self._device(device_id)
            if dev is None:
                results.append(Result(device_id, False, "unknown_device"))
                continue
            dev.state.update(values)
            if dev.id == "coffee" and "on" in values:
                dev.state["power"] = 1350.0 if values["on"] else 0.0
                values = {**values, "power": dev.state["power"]}
            self.update(device_id, values)
            results.append(Result(device_id))
        return results

    async def activate_scene(self, scene_id: str) -> Result:
        if scene_id == "night":
            off = {d.id: {"on": False} for d in self.house.devices
                   if d.kind == "light" and d.state.get("on")}
            await self.set(off)
        elif scene_id == "movie":
            await self.set({"ceiling": {"on": False}, "floor": {"on": False},
                            "strip": {"on": True, "brightness": 20, "color": {"h": 240, "s": 70}}})
            await self.set({"blind": {"position": 0}})
        else:
            return Result(scene_id, False, "unknown_scene")
        return Result(scene_id)

    # ---- for tests and shows: make something happen --------------------------

    def simulate(self, type: str, device_id: str, data: Optional[dict] = None) -> None:
        """Make an event happen, with the state change that goes with it."""
        dev = self._device(device_id)
        state = {
            "contact.opened": {"open": True}, "contact.closed": {"open": False},
            "motion.detected": {"motion": True}, "motion.cleared": {"motion": False},
            "leak.detected": {"leak": True}, "leak.cleared": {"leak": False},
        }.get(type)
        if dev is not None and state:
            dev.state.update(state)
            self.update(device_id, state)
        if type == "button.pressed" and not data:
            data = {"button": "1", "action": "press"}
        self.event(type, device_id, data)

    async def _happenings(self) -> None:
        while True:
            await asyncio.sleep(self.every * random.uniform(0.5, 1.5))
            type_, device = random.choice(RANDOM_EVENTS)
            self.simulate(type_, device)

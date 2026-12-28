# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-home-plugin-demo/main/icon.png' card_color='#000000' width='50' height='50' style='vertical-align:bottom'/> ovos-home-plugin-demo

A demo house for [ovos-PHAL-plugin-home](https://github.com/emkay-voice/ovos-PHAL-plugin-home): a whole house that isn't there – lights, heat, blinds, an air purifier, sensors, a plant, a car, the weather, buttons and scenes – so the home contract can be tried, tested and shown without any hardware.

Made for [Emkay](https://emkay.ai) – for its tests, the control panel and Emkay Dev – but it works in any OpenVoiceOS with the home plugin.

## The house

| Room | Devices |
|---|---|
| Living room | Ceiling lamp (white), Floor lamp (dimmable), Light strip (colour), Blind, Radiator, Air purifier, Air sensor, Monstera (thirsty), Remote |
| Kitchen | Ceiling lamp, Spots, Coffee machine (with power meter) |
| Bedroom | Bedside lamp |
| Bathroom | Water sensor |
| Hallway | Front door, Motion sensor |
| Outside, in no room | Car (charging), Weather, Electricity price |

Scenes: **Good night** (all lights off) and **Movie** (dim colour light, blind down).

Two lamps share the name "Ceiling lamp" on purpose: ask for "the ceiling lamp" and the house asks which one – unless the OVOS device you speak to stands in one of the rooms.

**Speakers and a television**, where [ovos-PHAL-plugin-media-output](https://github.com/emkay-voice/ovos-PHAL-plugin-media-output) is installed: a television in the living room, a radio in the kitchen and a speaker in the bedroom. They only say they play – no sound and no picture – but can be paused, stopped and turned up and down.

It behaves like a real brand: what you set is kept and reported back on the bus, the scenes change the lights, and with `events` it makes things happen by itself – a door opens, someone walks by, a button is pressed.

## Settings

Nothing has to be set. The demo house has no page of its own; its settings are in a file, below.

## Without the control panel

The settings are in `~/.config/mycroft/mycroft.conf`, under `PHAL` → `ovos-PHAL-plugin-home` → `brands` → `demo`:

| Setting | Default | What it does |
|---|---|---|
| `language` | `"en"` | The house's names: `"en"` or `"da"` |
| `events` | `0` | Seconds between made-up events; `0` for none |
| `enabled` | `true` | The brand itself. `false` turns it off |

The speakers' names follow `language` under `PHAL` → `ovos-PHAL-plugin-media-output` → `plugins` → `demo`.

For example, a Danish house where something happens every minute:

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-home": {
      "brands": {
        "demo": {
          "language": "da",
          "events": 60
        }
      }
    }
  }
}
```

If `mycroft.conf` already has a `PHAL` part, put this inside it. Restart OpenVoiceOS afterwards.

In Python (tests), `DemoBrand.simulate("leak.detected", "leak")` makes an event happen with the state change that goes with it.

## Questions and ideas

Ask, share an idea or show what you made in [Smart home](https://github.com/orgs/emkay-voice/discussions/categories/smart-home) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-home-plugin-demo/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.

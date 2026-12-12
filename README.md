# LEDBLE Telink for Home Assistant

Local Bluetooth control for cheap LED controllers that advertise as `LEDBLE-XXXXXX`, use a Telink chip and are normally driven by the iOS/Android app **LED BLE**. Christmas-tree and string lights often ship with them.

Home Assistant's built-in **LED BLE** integration rejects these controllers as unsupported, and the ELK-BLEDOM family of integrations sends commands they ignore. This integration speaks the exact protocol captured from the official app.

## Features

- On/off, brightness and RGB colour.
- The app's 29 built-in effects (static colours, gradients, jumps and blinks), with their names from the app's Spanish translation.
- Effect speed (0–100 %).
- A **Mode** dropdown with the same effects, synced with the light.
- A `ledble_telink.send_command` action to send raw hex frames, for experimenting with commands this integration does not cover yet.
- Connects on demand and drops the link after 30 s idle, so the phone app can still be used.

The controller cannot report its state, so Home Assistant assumes it from the last command and restores it after a restart.

## Supported hardware

A controller works if it:

- advertises a name starting with `LEDBLE`, and
- exposes service `FFE0` with write characteristic `FFE1` (plus `FFE2` notify and `FFAA`/`FFAB` AT-command service).

Tested with `LEDBLE-4C4F92` (PnP ID vendor `0x248A`, product `0x8266`).

## Installation

### HACS

1. HACS → ⋮ → **Custom repositories** → add `https://github.com/aarcosg/ha-ledble-telink` as **Integration**.
2. Install **LEDBLE Telink** and restart Home Assistant.

### Manual

Copy `custom_components/ledble_telink` into your `config/custom_components` folder and restart Home Assistant.

## Setup

Home Assistant needs a Bluetooth adapter or an ESPHome Bluetooth proxy within range. The controller is discovered automatically; otherwise go to **Settings → Devices & services → Add integration → LEDBLE Telink**.

Close the phone app first: the controller accepts only one connection at a time.

If the built-in **LED BLE** integration also offers the device, choose **Ignore** there.

## Protocol

All frames are 9 bytes written without response to `FFE1`:

| Command | Bytes |
|---|---|
| On | `7e 04 04 01 00 ff ff 00 ef` |
| Off | `7e 04 04 00 00 ff ff 00 ef` |
| Brightness (0–100) | `7e 04 01 VV ff ff ff 00 ef` |
| Effect speed (0–100) | `7e 04 02 VV ff ff ff 00 ef` |
| Effect | `7e 05 03 CC 03 ff ff 00 ef` (`CC` = `0x80`–`0x9c`) |
| RGB colour | `7e 07 05 03 RR GG BB 00 ef` |

## Licence

MIT

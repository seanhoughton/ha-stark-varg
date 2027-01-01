# Stark Varg (VargLink)

Monitor your Stark Varg in Home Assistant through [VargLink](https://varglink.com/en/help).
Track battery charge, see when charging should finish, and check whether the
bike is connected. You can use these readings in dashboards and automations.

This unofficial integration is **read-only**. It checks VargLink once a minute
and cannot start or stop charging or change bike settings.

## Requirements

- Home Assistant 2026.2.3 or later with internet access
- A Stark Varg connected to VargLink with remote access enabled
- A read-only Home Assistant key from VargLink for each bike

## Installation

### HACS

1. Open **HACS** and select **⋮ → Custom repositories**.
2. Enter `https://github.com/seanhoughton/ha-stark-varg`, select **Integration**, and choose **Add**.
3. Search HACS for **Stark Varg (VargLink)** and select **Download**.
4. Restart Home Assistant.

### Manual installation

1. Download and extract this repository.
2. Copy the [stark_varg folder](custom_components/stark_varg) into the
   `custom_components` directory alongside your `configuration.yaml`.
   The manifest should be at `config/custom_components/stark_varg/manifest.json`.
3. Restart Home Assistant.

## Connect a bike

1. In VargLink, open **Home Assistant** and copy the read-only key.
2. In Home Assistant, go to **Settings → Devices & services → Add integration**
   and search for **Stark Varg**.
3. Paste the key and select **Submit**. You can paste it with or without the
   `Bearer` prefix. Your Stark account password is never required.
4. Open the new device and compare **Charge** and **Updated** with VargLink.

Repeat these steps with each additional bike's key. Each bike appears as a
separate device. No YAML configuration is required.

## Available entities

Each bike has 14 sensors and 4 binary sensors. Home Assistant may convert
measurements to your preferred units.

| Group | Sensors |
| --- | --- |
| Battery | Charge (%), Battery voltage (V), Cell imbalance (mV) |
| Temperature | Battery temp min (°C), Battery temp max (°C) |
| Charging | Charging power (W), Power setting (W), Charge limit (%) |
| Charge estimate | Until charging ends (minutes remaining), Charging completion (estimated finish time) |
| Usage | Mileage (km), Engine hours (h), Stark engine hours (h) |
| Telemetry | Updated (time of the latest reading from VargLink) |

| Binary sensor | What an active state means |
| --- | --- |
| Charger plugged in | The charger is connected to the bike. |
| Charging | The battery is charging. |
| Phone online | The phone running VargLink is online. |
| Motorcycle connected | VargLink has a connection to the bike. |

**Check freshness before using readings in automations.** VargLink can return
the last known values after the bike disconnects. For example, for a low-charge
alert, require **Motorcycle connected** to be on and **Updated** to be within
the last few minutes.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Stark Varg is missing from Add integration | Verify the installation path and restart Home Assistant. |
| The key is rejected | Check that remote access is enabled and copy the current key from VargLink's **Home Assistant** menu. |
| The bike is already configured | Open its existing integration entry and choose **Reconfigure** to replace the key. A key for a different bike requires a separate entry. |
| All entities are unavailable | Check Home Assistant's internet connection and whether you can reach VargLink. The integration retries automatically. |
| Only some entities are unavailable | Check whether VargLink reports those values. For example, a finish time may be unavailable while the bike is idle. |
| Readings have stopped changing | Check **Phone online**, **Motorcycle connected**, and **Updated** to see when the bike last reported data. |

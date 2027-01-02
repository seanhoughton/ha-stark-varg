# <img src="custom_components/stark_varg/brand/icon.png" alt="" width="48" align="center"> Stark Varg (VargLink)

Monitor your Stark Varg in Home Assistant through [VargLink](https://varglink.com/en/help).
Track battery charge, see when charging should finish, and check whether the
bike is connected. You can use these readings in dashboards and automations.

This unofficial integration checks VargLink once a minute. Use a read-only key for monitoring or opt into charging actions with a charging control key.

## Varg Garage and Varg Pro

Open **Varg Garage** in the sidebar after connecting your bike. The integration
includes four customizable cards and 24-hour Home Assistant history graphs.
For a dark, full-width display, open **Settings → Devices & services → Stark Varg (VargLink) → Configure** and enable **Show in Varg Pro**. You can pick a garage temperature sensor for each bike. [Preview and configure Varg Pro](docs/dashboard.md#varg-pro).

[Customize your cards or switch to ApexCharts](docs/dashboard.md).

![Varg Overview in light and dark themes with sample data](docs/varg-overview.png)

## Requirements

- Home Assistant 2026.2.3 or later with internet access
- A Stark Varg connected to VargLink with remote access enabled
- A Home Assistant key from VargLink for each bike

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

1. In VargLink, open **Home Assistant** and copy the read-only key or create a **Charging control key**.
2. In Home Assistant, go to **Settings → Devices & services → Add integration**
   and search for **Stark Varg**.
3. Paste the key and select **Submit**. You can paste it with or without the
   `Bearer` prefix. Your Stark account password is never required.
4. Open the new device and compare **Charge** and **Updated** with VargLink.

Repeat these steps with each additional bike's key. Each bike appears as a
separate device. No YAML configuration is required.

## Optional charging actions

Use **Reconfigure** to switch keys for an existing bike. In **Developer Tools →
Actions**, choose the motorcycle and an action. The integration requires a
control key, fresh telemetry, an online phone and a connected bike. VargLink's
app-level read-only mode may still refuse commands.

- **Set charging power and limit** (`stark_varg.set_charging`) sends both
  `power_w` and `limit_pct` as whole numbers. The integration caps input at
  3,300 W and 100%. These are input bounds. Check your charger's supported
  settings in VargLink before submitting.
- **Stop charging** (`stark_varg.stop_charging`) takes only the motorcycle
  (`device_id`). It does not shut down the bike. A stop request can lower
  the power setting and charge limit while charging continues. Check both
  settings before the next session.

A queued command ID alone does not indicate acceptance. VargLink can report
`done` before power draw stops. For automations, wait for fresh **Charging**
and **Charging power** readings to confirm the result. If confirmation fails,
check VargLink before trying again. A timeout does not cancel a queued command.
The integration never automatically resends a command. Allow the next
telemetry update for the displayed settings to change.

## Available entities

Each bike has 19 sensors and 6 binary sensors. Home Assistant may convert
measurements to your preferred units.

| Group | Sensors |
| --- | --- |
| Battery | Charge (%), Battery voltage (V), Cell imbalance (mV) |
| Temperature | Battery temp min (°C), Battery temp max (°C) |
| Charging | Charging power (W), Power setting (W), Charge limit (%) |
| Charge estimate | Until charging ends (minutes remaining), Charging completion (estimated finish time) |
| Usage | Mileage (km), Engine hours (h), Stark engine hours (h) |
| Phone battery | VargLink’s reported phone battery (%) |
| Charger | VargLink’s reported charger (text) |
| Dead cells | VargLink’s reported dead cells (count) |
| Fault | VargLink’s reported fault (text) |
| Next schedule | VargLink’s reported next schedule (text) |
| Telemetry | Updated (time of the latest reading from VargLink) |

| Binary sensor | What an active state means |
| --- | --- |
| Charging control available | VargLink reports that this key has charging permissions. The app can still refuse requests. |
| Charger plugged in | The charger is connected to the bike. |
| Charging | The battery is charging. |
| Phone online | The phone running VargLink is online. |
| Motorcycle connected | VargLink has a connection to the bike. |
| Telemetry fresh | The latest reading is at most three minutes old and no more than one minute ahead of Home Assistant's clock. |

**Telemetry fresh** (`binary_sensor.stark_varg_telemetry_fresh`) checks the
**Updated** timestamp independently of the connection. It turns off when the
reading expires, even between polls. It becomes unavailable if a poll fails
or the timestamp is missing or invalid. For alerts that require a live bike,
require both **Telemetry fresh** and **Motorcycle connected** to be on.

## Migrate a VargLink REST dashboard

Before removing the REST sensors, save a copy of the dashboard configuration
and note the entity IDs it uses. The table below compares one VargLink REST
configuration with the integration's default names for a single bike. Your
IDs may differ if you renamed entities or have more than one bike.

| REST entity ID | Integration entity ID |
| --- | --- |
| `sensor.stark_varg_charging_zakonchitsia` | `sensor.stark_varg_charging_completion` |
| No equivalent in this REST configuration | `binary_sensor.stark_varg_phone_online` |

The following IDs match in both configurations when the names are available:

| Prefix | Entity suffixes |
| --- | --- |
| `sensor.stark_varg_` | `charge`, `charging_power`, `charge_limit`, `until_charging_ends`, `power_setting` |
| `sensor.stark_varg_` | `cell_imbalance`, `battery_voltage`, `battery_temp_min`, `battery_temp_max` |
| `sensor.stark_varg_` | `mileage`, `engine_hours`, `stark_engine_hours`, `updated` |
| `binary_sensor.stark_varg_` | `charging`, `charger_plugged_in`, `motorcycle_connected` |

1. Remove only the VargLink REST block from your YAML and restart Home Assistant.
2. Connect the bike using the steps above. Open the bike under **Settings →
   Devices & services** and check its entity IDs against the dashboard.
3. In the dashboard editor, select the new entities for any affected cards.
   For YAML cards and templates, replace the old IDs directly. Check automations
   that reference the same sensors.
4. Verify the readings in **Developer Tools → States** and open the dashboard
   to check for missing entities.

**Keeping existing dashboard IDs:** If a new ID ends in `_2`, the old REST
entity may still own the original ID. Under **Settings → Devices & services →
Entities**, confirm the old entity belongs to REST and is no longer provided
before removing it. You can then edit the new entity's **Entity ID** to reuse
the original ID without changing each card.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Stark Varg is missing from Add integration | Verify the installation path and restart Home Assistant. |
| The key is rejected | Check that remote access is enabled and copy the current key from VargLink's **Home Assistant** menu. |
| The bike is already configured | Open its existing integration entry and choose **Reconfigure** to replace the key. A key for a different bike requires a separate entry. |
| All entities are unavailable | Check Home Assistant's internet connection and whether you can reach VargLink. The integration retries automatically. |
| Only some entities are unavailable | Check whether VargLink reports those values. For example, a finish time may be unavailable while the bike is idle. |
| Readings have stopped changing | Check **Phone online**, **Motorcycle connected**, and **Updated** to see when the bike last reported data. |

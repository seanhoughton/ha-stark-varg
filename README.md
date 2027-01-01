# Stark Varg (VargLink)

Unofficial, read-only Home Assistant integration for Stark Varg motorcycles.
Each bike appears as a device with 14 sensors and 4 binary sensors. A single
cloud request per bike refreshes all readings every minute.

## Install

Use Home Assistant 2026.2.3 or later. Copy `custom_components/stark_varg`
to `config/custom_components/stark_varg` and restart Home Assistant.
Once the repository is published, you can also add
`https://github.com/seanhoughton/ha-stark-varg` to HACS as a custom
repository of type **Integration**, download it and restart.

1. Enable remote access in [VargLink](https://varglink.com/en/help) and copy
   the read-only key from its Home Assistant menu.
2. In **Settings → Devices & services → Add integration**, search for **Stark Varg**.
3. Paste the key. The optional `Bearer ` prefix is accepted. Repeat for each bike.

Home Assistant stores the key in its config entry and uses the VIN to identify
the bike. Protect config files and backups. Never paste your Stark password.
Use **Reconfigure** to replace a key for the same bike. If authentication fails,
check remote access and generate a current key. A different VIN needs a new entry.

## Telemetry

- Charge, charging power, charge limit, power setting, remaining charge time and completion time
- Cell imbalance, pack voltage and minimum and maximum battery temperature
- Mileage, engine hours, Stark engine hours and last update time
- Charging, charger plugged in, motorcycle connected and phone online

A failed poll makes the device entities unavailable. Missing or null fields
only affect their own entities. VargLink may return older readings while the bike
is offline. Check **Updated** and **Motorcycle connected** before treating a
reading as live. This integration does not send commands or install a dashboard.

## Moving from REST YAML

Keep a backup. Install alongside REST first and compare readings. Home Assistant
may append numeric suffixes when existing entities already use the same IDs.
After verification, remove only the bike's REST block and restart. Resolve any
remaining ID conflicts in the entity registry before renaming the new entities.
Check dashboard and automation references, including device-based triggers.

The previous Varg panel reads `sensor.stark_varg_charging_zakonchitsia`.
Change its lookup to `charging_completion` or assign the old ID to the new
**Charging completion** sensor. Verify other IDs against Developer Tools → States.
The integration does not automatically transfer registry entries or history.

## Development

Use Python 3.13 in a virtual environment.

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
ruff check .
ruff format --check .
```

Tests use synthetic telemetry and require no account or bike.

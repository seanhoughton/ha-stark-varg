# Varg Garage

After you connect a bike, open **Varg Garage** in the sidebar. On an existing
installation, restart Home Assistant after updating and refresh the browser.
The bundled dashboard uses the same integration as your sensors. No second
HACS download, API key or manual resource is required.

![Overview with the Home Assistant accent on light and Factory red on dark, using sample data](varg-overview.png)

The integration generates a view per bike at `/varg-garage`. It leaves existing
dashboards alone. If that path is already taken, the cards are still available
in the picker. The Garage is generated and read-only. To lay out your own
cards, start with an editable dashboard.

## Varg Pro

![Varg Pro with simulated bike and garage readings and ApexCharts Card](varg-pro.png)

1. Go to **Settings → Devices & services → Stark Varg (VargLink)** and
   select **Configure** for the bike.
2. Turn on **Show in Varg Pro**. Leave **Show in Varg Garage** on to keep both
   sidebar entries. Repeat for any other bikes you want on each dashboard.
3. Optionally choose a **Garage temperature sensor**. Pick an existing Home
   Assistant temperature sensor to compare ambient temperature with pack
   minimum and maximum. Use the same unit as the pack for the shared chart.
   A different unit displays in the headline only. Clear the picker to
   remove the garage reading.
4. Choose an accent and optionally enter a bike name or model. To replace
   the red bike with the blue battery cutaway, put your own image in `/config/www/bike.webp` and enter
   `/local/bike.webp`. Only use images suitable for public access.
5. Save and open **Varg Pro** at `/varg-pro`. Refresh any open dashboard tabs
   after changing settings.

Select **1H**, **24H**, **7D** or **30D** to change all three graphs together.
History depends on the data retained by Home Assistant Recorder. For the
styled charts in the preview, install **ApexCharts Card** from HACS and
refresh your browser. Without it, Pro uses built-in history graphs.
The dashboard uses system fonts or the theme's `--varg-font` setting.

## Add a card to your dashboard

1. Edit a dashboard and select **Add card**. Search for **Varg**.
2. Choose a card. With multiple bikes, select a motorcycle in the editor.
3. Choose an accent preset or specify a hex color, then save.
4. Tap a measurement to open its Home Assistant details and history.

| Card | YAML type | Measurements |
| --- | --- | --- |
| Overview | `custom:varg-overview-card` | Battery gauge and target, distance, hours and phone battery |
| Charging | `custom:varg-charging-card` | Live and configured power, target, time left, estimated finish and plug status |
| Battery | `custom:varg-battery-card` | Minimum and maximum temperatures, pack voltage and cell imbalance |
| Compact | `custom:varg-compact-card` | Charge, power and target for an overview or mobile dashboard |

Cards follow the selected device even if its entities are renamed. Open the
editor again after replacing the device. The cards use Home Assistant's
display units. A dash means there is no reading. **Last known** means the
readings might be stale. A disconnected bike can still have cached readings.

### Example card

```yaml
type: custom:varg-overview-card
title: Trail bike
theme: factory
show_bike: true
```

With one bike, leave out `device` for automatic selection. With several, use
the visual picker or set `device` to the Home Assistant device ID from the
device page URL. The editor also accepts a custom title and an optional
`accent` such as `"#e04636"`. It overrides the preset. Only Overview uses
`show_bike`.

The `auto` preset uses your Home Assistant primary color. The other accents
are `factory` (red), `rally` (gold) and `alpine` (teal). Backgrounds and text
follow your existing light or dark theme. To set defaults in a Home Assistant
theme, add these properties to its definition:

```yaml
varg-accent: "#20a4a8"
varg-font: "system-ui, sans-serif"
```

The illustration is inline SVG. The cards load no remote fonts or images.

## Use ApexCharts instead of the native graphs

The default view uses Home Assistant history graphs for 24 hours of charge,
power and temperature. History needs Recorder data for those entities.

For an alternative view, install [ApexCharts Card](https://github.com/RomRider/apexcharts-card)
through HACS. Create a **new empty dashboard** and paste this into its raw
configuration editor. This generates the same layout with ApexCharts series.

```yaml
strategy:
  type: custom:varg-garage
  charts: apexcharts
  theme: factory
```

Omit `charts` to keep native graphs. Optionally set `device` under `strategy`
to show one bike. Reload the page after adding or renaming entities so the
strategy can rebuild the graph series. For full control over individual graphs,
place the Varg cards beside your own chart cards on an editable dashboard.

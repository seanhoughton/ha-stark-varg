// Bundled Varg Garage. Home Assistant supplies the data, theme and charts.
(function register(attempt = 0) {
  // Extra JS can run before HA installs its scoped custom element registry.
  if (!customElements.get("home-assistant") && attempt < 400) {
    setTimeout(() => register(attempt + 1), 50);
    return;
  }
  const presets = {
    auto: "var(--varg-accent, var(--primary-color, #008aaf))",
    factory: "#ff503c",
    rally: "#f6bb36",
    alpine: "#27b6c9",
  };
  const cards = {
    overview: "Overview",
    charging: "Charging",
    battery: "Battery",
    compact: "Compact",
  };
  const fieldNames = {
    soc: "Charge",
    limit_pct: "Target",
    power_w: "Power",
    charge_eta_min: "Time left",
    charge_done_at: "Finish",
    set_power_w: "Power setting",
    plugged: "Charger",
    temp_min_c: "Min temp",
    temp_max_c: "Max temp",
    pack_v: "Pack voltage",
    cell_delta_mv: "Cell spread",
    odometer_km: "Distance",
    engine_hours: "Run time",
    phone_battery: "Phone",
  };
  // Keep discovery shared across cards without retaining earlier HA snapshots.
  const snapshots = new WeakMap();
  function discover(hass) {
    if (snapshots.has(hass)) return snapshots.get(hass);
    const bikes = new Map();
    for (const [id, item] of Object.entries(hass.entities || {})) {
      if (item.platform !== "stark_varg" || !item.device_id) continue;
      const state = hass.states[id];
      if (!state) continue;
      const device = hass.devices?.[item.device_id];
      if (!bikes.has(item.device_id))
        bikes.set(item.device_id, {
          id: item.device_id,
          name: device?.name_by_user || device?.name || "Stark Varg",
          fields: {},
        });
      const key = item.translation_key;
      if (key) bikes.get(item.device_id).fields[key] = state;
    }
    const sorted = [...bikes.values()].sort((a, b) => a.id.localeCompare(b.id));
    snapshots.set(hass, sorted);
    return sorted;
  }
  function selectBike(bikes, id) {
    return id
      ? bikes.find((b) => b.id === id)
      : bikes.length === 1
        ? bikes[0]
        : undefined;
  }
  function text(value) {
    const span = document.createElement("span");
    span.textContent = value;
    return span.innerHTML;
  }
  function available(s) {
    return s && !["unknown", "unavailable", ""].includes(s.state);
  }
  function value(hass, s) {
    if (!available(s)) return "—";
    if (hass.formatEntityState) return hass.formatEntityState(s);
    return [s.state, s.attributes.unit_of_measurement]
      .filter(Boolean)
      .join(" ");
  }
  function status(f) {
    const on = (k) => f[k]?.state === "on";
    if (f.phone_online?.state === "off") return "Phone offline";
    if (f.bike_connected?.state === "off") return "Disconnected";
    if (!on("bike_connected") || !on("telemetry_fresh")) return "Last known";
    if (on("charging")) return "Charging";
    if (on("plugged")) return "Plugged in";
    return "Connected";
  }
  const art = `<svg class="bike" viewBox="0 0 400 218" aria-hidden="true">
<defs>
 <g id="wheel"><circle r="51" fill="#13171b" stroke="#292c31" stroke-width="5" stroke-dasharray="5 3"/>
 <circle r="41" fill="#242a30" stroke="#929597" stroke-width="2"/>
 <path d="M-41 0H41M0 -41V41M-29 -29L29 29M-29 29L29 -29M-38 -15L38 15M-15 -38L15 38M-38 15L38 -15M-15 38L15 -38" stroke="#a0a4a8" stroke-width="1.4"/>
 <circle r="16" stroke="#aaa" stroke-width="4" fill="#303439"/><circle r="6" fill="var(--accent)"/></g>
</defs>
<use href="#wheel" x="71" y="157"/><use href="#wheel" x="328" y="157"/>
<g stroke-linejoin="round"><path d="M72 155L195 130L204 153Z" stroke="#777f86" fill="#454d56" stroke-width="5"/>
<path d="M151 75L189 155H235L269 61Z" fill="#191e24" stroke="#777d85" stroke-width="6"/>
<path d="M184 87L211 145H231L257 86Z" fill="#3c454e"/><path d="M204 100H243M210 111H239M216 122H233" stroke="#8e999e" stroke-width="3"/>
<path d="M270 28L328 157" stroke="#b5bcc1" stroke-width="12"/><path d="M268 25L300 99" stroke="#b18b56" stroke-width="14"/>
<path d="M265 50L245 14H220" fill="none" stroke="#a1a7ad" stroke-width="7"/>
<path d="M29 40L118 50L193 68L246 45L268 57L205 103L148 84Z" fill="var(--accent)"/>
<path d="M67 39L183 55L240 37L255 44L190 70L96 53Z" fill="#242931"/>
<path d="M97 62L181 78L149 110L108 83Z" fill="#d9dddf"/>
<path d="M281 67L372 78L380 85L289 81Z" fill="var(--accent)"/>
<path d="M267 29L296 35L302 69L279 63Z" fill="#ecefed"/>
<path d="M211 71L252 54L223 79L205 85Z" fill="#fff" opacity=".9"/>
<path d="M300 101L311 96L330 147L319 150Z" fill="var(--accent)"/>
<circle cx="186" cy="139" r="18" fill="#15191c" stroke="#788189" stroke-width="5"/></g></svg>`;
  const styles = `
:host{display:block;height:100%;--accent:var(--primary-color)}
ha-card{display:flex;flex-direction:column;justify-content:center;height:100%;box-sizing:border-box;padding:18px;overflow:hidden;color:var(--primary-text-color);font-family:var(--varg-font,inherit);container-type:inline-size}
header,.line{display:flex;align-items:center;justify-content:space-between;gap:10px}
header>span{border-inline-start:3px solid var(--accent);padding-inline-start:8px}header{font-weight:650;font-size:16px;margin-bottom:14px}
em{padding:4px 9px;border-radius:99px;background:color-mix(in srgb,var(--secondary-text-color) 10%,transparent);font-style:normal;font-weight:600;font-size:12px;display:flex;align-items:center;gap:6px;white-space:nowrap}
em:before{content:"";width:8px;height:8px;background:var(--secondary-text-color);border-radius:100%}
em.live{background:color-mix(in srgb,var(--success-color,#27ab75) 10%,transparent)}em.live:before{background:var(--success-color,#27ab75)}
small{display:block;color:var(--secondary-text-color);font-size:12px;line-height:1.5}
.hero{display:grid;grid-template-columns:55% 45%;align-items:center;background:radial-gradient(ellipse at 26% 62%,color-mix(in srgb,var(--accent) 14%,transparent),transparent 58%)}
.bike{width:100%;max-height:170px;display:block}
.big{font-size:clamp(36px,15cqw,78px);font-weight:750;line-height:1.15;letter-spacing:-.05em;font-variant-numeric:tabular-nums}
button{color:inherit;background:none;border:0;padding:0;cursor:pointer;text-align:left;font:inherit;min-width:0}
button:hover{color:var(--accent)}
.track{position:relative;height:10px;background:var(--divider-color,#9994);margin:10px 0 8px;border-radius:3px}
.fill{background:var(--accent);height:100%;border-radius:3px}
i{position:absolute;top:-3px;bottom:-3px;width:2px;background:var(--primary-text-color)}
.metrics{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;border-top:1px solid var(--divider-color,#9994);padding-top:12px;margin-top:14px}
.metrics b{font-size:17px;font-weight:600;overflow-wrap:anywhere}
.metrics.three{grid-template-columns:repeat(3,minmax(0,1fr))}
@container (max-width:300px){header{flex-wrap:wrap}.metrics.three{grid-template-columns:1fr 1fr}.hero{display:block}.bike{max-height:100px}}
`;
  function render(kind, config, hass, bike) {
    const f = bike.fields,
      state = status(f);
    const active = ["Connected", "Plugged in", "Charging"].includes(state);
    const title =
      config.title ||
      (["overview", "compact"].includes(kind)
        ? bike.name
        : kind === "charging"
          ? "Charger"
          : cards[kind]);
    const label = (k) => {
      if (k === "charge_done_at" && available(f[k])) {
        const date = new Date(f[k].state);
        if (Number.isFinite(+date))
          return text(
            date.toLocaleString(hass.locale?.language || undefined, {
              month: "short",
              day: "numeric",
              hour: "numeric",
              minute: "2-digit",
            }),
          );
      }
      return text(value(hass, f[k]));
    };
    const metric = (k) =>
      `<button data-key="${k}"><small>${fieldNames[k]}</small><b>${label(k)}</b></button>`;
    const pct = (k) =>
      available(f[k]) && Number.isFinite(+f[k].state)
        ? Math.max(0, Math.min(100, +f[k].state))
        : null;
    const charge = pct("soc"),
      target = pct("limit_pct");
    const bar = `<div class="track"><div class="fill" style="width:${charge ?? 0}%"></div>${target === null ? "" : `<i style="left:${target}%"></i>`}</div>`;
    const summary = `<header><span>${text(title)}</span><em class="${active ? "live" : ""}">${state}</em></header>`;
    const timestamp = available(f.updated) ? new Date(f.updated.state) : null;
    const stamp =
      timestamp && Number.isFinite(+timestamp)
        ? timestamp.toLocaleString(hass.locale?.language || undefined, {
            dateStyle: "short",
            timeStyle: "short",
          })
        : "—";
    const updated = `<small>Updated ${text(stamp)}</small>`;
    let body;
    if (kind === "compact")
      body = `<div class="line">${metric("soc")}${metric("power_w")}${metric("limit_pct")}</div>${bar}${updated}`;
    if (kind === "overview")
      body = `<div class="${config.show_bike === false ? "" : "hero"}">${config.show_bike === false ? "" : art}
 <button data-key="soc"><small>Battery</small><div class="big">${charge === null ? "—" : charge + "%"}</div><small>Target ${label("limit_pct")}</small></button></div>${bar}${updated}
 <div class="metrics three">${["odometer_km", "engine_hours", "phone_battery"].map(metric).join("")}</div>`;
    if (kind === "charging" || kind === "battery") {
      const keys =
        kind === "charging"
          ? [
              "power_w",
              "set_power_w",
              "limit_pct",
              "charge_eta_min",
              "charge_done_at",
              "plugged",
            ]
          : ["temp_min_c", "temp_max_c", "pack_v", "cell_delta_mv"];
      body = `${updated}<div class="metrics">${keys.map(metric).join("")}</div>`;
    }
    return `<style>${styles}</style><ha-card>${summary}${body}</ha-card>`;
  }
  function emit(el, name, detail) {
    el.dispatchEvent(
      new CustomEvent(name, { detail, bubbles: true, composed: true }),
    );
  }
  class GarageCard extends HTMLElement {
    constructor() {
      super();
      this.attachShadow({ mode: "open" });
      this.shadowRoot.addEventListener("click", (e) => {
        const key = e.target.closest("button")?.dataset.key;
        const entityId = this.bike?.fields[key]?.entity_id;
        if (entityId) emit(this, "hass-more-info", { entityId });
      });
    }
    static getConfigElement() {
      return document.createElement("varg-card-editor");
    }
    static getStubConfig(hass) {
      const bikes = discover(hass);
      return bikes.length === 1 ? { device: bikes[0].id } : {};
    }
    getCardSize() {
      return { overview: 6, battery: 4, charging: 5, compact: 3 }[
        this.constructor.kind
      ];
    }
    getGridOptions() {
      return { columns: 12, min_columns: 6, rows: "auto" };
    }
    setConfig(config) {
      this.config = config;
      this.update();
    }
    set hass(hass) {
      this._hass = hass;
      this.update();
    }
    update() {
      const hass = this._hass,
        c = this.config;
      if (!hass || !c) return;
      const bikes = discover(hass);
      const b = selectBike(bikes, c.device);
      this.bike = b;
      const inputs = [
        c,
        hass.locale,
        bikes.length,
        b?.id,
        b?.name,
        ...Object.values(b?.fields || {}),
      ];
      if (
        this.previous?.length === inputs.length &&
        this.previous.every((v, i) => inputs[i] === v)
      )
        return;
      this.previous = inputs;
      this.style.setProperty(
        "--accent",
        /^#[0-9a-f]{6}$/i.test(c.accent)
          ? c.accent
          : presets[c.theme] || presets.auto,
      );
      this.shadowRoot.innerHTML = b
        ? render(this.constructor.kind, c, hass, b)
        : `<style>${styles}</style><ha-card>${bikes.length && !c.device ? "Select a motorcycle in the card editor." : "Motorcycle unavailable"}</ha-card>`;
    }
  }
  class GarageEditor extends HTMLElement {
    constructor() {
      super();
      this.attachShadow({ mode: "open" });
    }
    setConfig(config) {
      this.config = { ...config };
      this.update();
    }
    set hass(hass) {
      this._hass = hass;
      this.update();
    }
    update() {
      if (!this._hass || !this.config) return;
      const bikes = discover(this._hass);
      const c = this.config;
      const signature = JSON.stringify([bikes.map((b) => [b.id, b.name]), c]);
      if (signature === this.last) return;
      this.last = signature;
      this.shadowRoot.innerHTML = `<style>label{display:block;margin:12px 0}select,input:not([type=checkbox]){width:100%;padding:10px;box-sizing:border-box;background:var(--secondary-background-color);color:inherit;border:1px solid var(--divider-color);border-radius:6px;margin-top:4px;font:inherit}</style>
 <label>Motorcycle<select name=device></select></label>
 <label>Title<input name=title></label>
 <label>Theme<select name=theme></select></label>
 <label>Accent override (optional)<input name=accent placeholder="#db342a" pattern="#[0-9a-fA-F]{6}"></label>
 ${c.type === "custom:varg-overview-card" ? "<label><input name=show_bike type=checkbox> Show motorcycle</label>" : ""}`;
      const field = (n) => this.shadowRoot.querySelector("[name=" + n + "]");
      field("device").add(new Option("Automatic (one bike)", ""));
      for (const b of bikes)
        field("device").add(
          new Option(
            b.name + " · " + (b.fields.soc?.entity_id || b.id.slice(-6)),
            b.id,
          ),
        );
      for (const key of Object.keys(presets))
        field("theme").add(
          new Option(
            key === "auto"
              ? "Home Assistant"
              : key[0].toUpperCase() + key.slice(1),
            key,
          ),
        );
      for (const input of this.shadowRoot.querySelectorAll("select,input")) {
        if (input.type === "checkbox") input.checked = c.show_bike !== false;
        else
          input.value = c[input.name] ?? (input.name === "theme" ? "auto" : "");
        input.onchange = () => {
          if (!input.reportValidity()) return;
          if (input.type === "checkbox") c[input.name] = input.checked;
          else if (input.value) c[input.name] = input.value;
          else delete c[input.name];
          this.last = JSON.stringify([bikes.map((b) => [b.id, b.name]), c]);
          emit(this, "config-changed", { config: { ...c } });
        };
      }
    }
  }
  function garageView(bike, config, index) {
    const f = bike.fields;
    const card = (kind) => ({
      type: "custom:varg-" + kind + "-card",
      device: bike.id,
      theme: config.theme || "auto",
      accent: config.accent,
    });
    const graph = (title, keys) => {
      const ids = keys.map((k) => f[k]?.entity_id).filter(Boolean);
      if (!ids.length) return [];
      if (config.charts === "apexcharts")
        return [
          {
            type: "custom:apexcharts-card",
            header: { show: true, title },
            graph_span: "24h",
            series: ids.map((entity) => ({ entity })),
          },
        ];
      return [
        { type: "history-graph", title, hours_to_show: 24, entities: ids },
      ];
    };
    const section = (...cards) => ({ type: "grid", cards });
    const diagnostics = [
      "charging",
      "bike_connected",
      "phone_online",
      "telemetry_fresh",
      "charger",
      "fault",
      "dead_cells",
      "next_schedule",
      "control",
    ]
      .map((k) => f[k]?.entity_id)
      .filter(Boolean);
    return {
      title: bike.name + (index ? " " + (index + 1) : ""),
      type: "sections",
      max_columns: 2,
      path: "bike-" + bike.id,
      sections: [
        section(
          card("overview"),
          ...graph("Charge · 24 h", ["soc", "limit_pct"]),
        ),
        section(card("charging"), ...graph("Power · 24 h", ["power_w"])),
        section(
          card("battery"),
          ...graph("Temperature · 24 h", ["temp_min_c", "temp_max_c"]),
        ),
        ...(diagnostics.length
          ? [
              section({
                type: "entities",
                title: "Diagnostics",
                show_header_toggle: false,
                entities: diagnostics,
              }),
            ]
          : []),
      ],
    };
  }
  class GarageStrategy {
    static async generate(config, hass) {
      let bikes = discover(hass);
      if (config.device) bikes = bikes.filter((b) => b.id === config.device);
      const views = bikes.map((b, i) => garageView(b, config, i));
      if (!views.length)
        views.push({
          title: "Varg Garage",
          cards: [
            {
              type: "markdown",
              content:
                "No Varg telemetry available. Check the integration and reload this dashboard.",
            },
          ],
        });
      return { title: "Varg Garage", views };
    }
  }
  if (customElements.get("varg-overview-card")) return;
  customElements.define("varg-card-editor", GarageEditor);
  window.customCards = window.customCards || [];
  for (const [kind, name] of Object.entries(cards)) {
    const type = "varg-" + kind + "-card";
    customElements.define(
      type,
      class extends GarageCard {
        static kind = kind;
      },
    );
    window.customCards.push({
      type,
      name: "Varg " + name,
      description: "Stark Varg · " + name,
      preview: true,
    });
  }
  customElements.define(
    "ll-strategy-dashboard-varg-garage",
    class extends HTMLElement {
      static generate = GarageStrategy.generate;
    },
  );
})();

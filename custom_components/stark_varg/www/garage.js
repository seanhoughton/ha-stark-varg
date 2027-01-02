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
      if (config.bikes) bikes = bikes.filter((b) => config.bikes[b.id]);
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
  function seriesFor(fields, room) {
    const group = (...items) =>
      items
        .filter(([state]) => state?.entity_id)
        .map(([state, name, color]) => ({
          entity: state.entity_id,
          name,
          color,
        }));
    return [
      [
        "Charge",
        group(
          [fields.soc, "Battery", "#ff5846"],
          [fields.limit_pct, "Limit", "#aaaeb5"],
        ),
      ],
      [
        "Temperature",
        group(
          [room, "Garage", "#4ccfe9"],
          [fields.temp_min_c, "Min", "#eeeeee"],
          [fields.temp_max_c, "Max", "#ffbf50"],
        ),
      ],
      ["Cell Δ", group([fields.cell_delta_mv, "Spread", "#62ddbc"])],
    ].filter(([, series]) => series.length);
  }
  function graphConfig(series, hours, apex) {
    if (!apex)
      return {
        type: "history-graph",
        hours_to_show: hours,
        entities: series.map(({ entity, name }) => ({ entity, name })),
      };
    return {
      type: "custom:apexcharts-card",
      graph_span: hours + "h",
      series,
      apex_config: {
        chart: { height: 172, foreColor: "#aeb4be" },
        grid: { borderColor: "#282b31" },
        stroke: {
          width: 2,
          dashArray: series.map((s) => (s.name === "Limit" ? 5 : 0)),
        },
        legend: { show: false },
        tooltip: { theme: "dark" },
      },
    };
  }
  const proStyles = `
:host{display:block;background:#050607;color:white;container-type:inline-size;--ha-card-background:#050607;--ha-card-border-width:0px;--primary-text-color:#eee;--secondary-text-color:#abb1bc;--card-background-color:#050607;--divider-color:#292c31;color-scheme:dark}
main{max-width:1540px;margin:auto;padding:3cqw 4cqw;font:700 13px var(--varg-font,"Arial Narrow",sans-serif);text-transform:uppercase;letter-spacing:.08em}
header,footer,nav,.stats{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
header{color:#f4c364}h1{font-size:clamp(23px,4cqw,64px);letter-spacing:-.05em;line-height:1;margin:0;color:white}
.hero,#charts{display:grid;grid-template-columns:40% 56%;gap:4%;align-items:center}
figure{margin:0;text-align:center}svg,img{width:100%;max-height:34cqw;object-fit:contain}img{mix-blend-mode:lighten}img:not([hidden])+svg{display:none}
#soc{font-size:min(13cqw,205px);font-weight:900;letter-spacing:-.07em;line-height:1.12}em{color:#797f88;font:inherit;font-size:5cqw}
.track{position:relative;background:#32343a;margin:12px 0 8px}
#fill{height:20px;background:linear-gradient(to right,var(--accent) var(--level),transparent var(--level));mask:repeating-linear-gradient(to right,black 0 calc(2.5% - 2px),transparent 0 2.5%)}
#mark{position:absolute;top:-5px;bottom:-5px;width:2px;background:white}
small,button,footer,a{color:#aab0ba;font:inherit}#status{color:#f4c364;font-size:18px;margin:24px 0}
b{display:block;font-size:clamp(16px,2cqw,32px);letter-spacing:-.03em;margin-top:4px;text-transform:none}
nav{justify-content:flex-end;margin:22px 0 14px}button{cursor:pointer;background:none;padding:8px;border:none;border-bottom:3px solid transparent}
button[aria-pressed=true]{color:white;border-color:var(--accent)}
#charts{grid-template-columns:1fr 2fr 1fr;gap:2%;align-items:start}
section{min-width:0}section>*{display:block;text-transform:none;letter-spacing:normal;font-weight:400;margin-top:10px}
footer{margin-top:16px;text-transform:none;letter-spacing:normal;font-weight:400}
@container(max-width:760px){.hero,#charts{grid-template-columns:1fr;gap:20px}#soc{font-size:26cqw}em{font-size:10cqw}main{font-size:11px;padding:6cqw}svg,img{max-height:47cqw}header{margin-bottom:12px}nav{justify-content:center}}
`;
  class ProCard extends HTMLElement {
    setConfig(config) {
      this.config = config;
      this.hours = 24;
      this.key = null;
      const root = this.shadowRoot || this.attachShadow({ mode: "open" });
      root.innerHTML = `<style>${proStyles}</style><main>
      <div class="hero"><div><header><h1></h1><span id="reported"></span></header>
      <span id="soc"></span><em> %</em>
      <div class="track"><div id="fill"></div><div id="mark"></div></div>
      <small id="limit"></small><div id="status"></div><div class="stats"></div></div>
      <figure><img hidden alt="">${art}<figcaption></figcaption></figure></div>
      <nav aria-label="Graph range">${[1, 24, 168, 720].map((h, i) => `<button data-hours="${h}">${["1H", "24H", "7D", "30D"][i]}</button>`).join("")}</nav>
      <div id="charts"></div><footer></footer></main>`;
      root
        .querySelector("main")
        .style.setProperty(
          "--accent",
          presets[config.accent] || presets.factory,
        );
      const image = root.querySelector("img");
      const defaultImage = "/stark_varg/varg-pro.png";
      image.onload = () => (image.hidden = false);
      if (/^\/local\/[a-zA-Z0-9_./-]+$/.test(config.image)) {
        image.onerror = () => {
          image.onerror = null;
          image.src = defaultImage;
        };
        image.src = config.image;
      } else {
        image.src = defaultImage;
      }
      root.querySelector("nav").onclick = (e) => {
        if (!e.target.dataset.hours) return;
        this.hours = Number(e.target.dataset.hours);
        this.hass = this.current;
      };
      if (this.current) this.hass = this.current;
    }
    set hass(hass) {
      this.current = hass;
      if (!this.config || !hass) return;
      const bike = selectBike(discover(hass), this.config.device);
      const f = bike?.fields || {};
      const room = hass.states[this.config.garage_temperature];
      const sensor =
        room?.attributes.device_class === "temperature" ? room : null;
      const get = (s) => this.shadowRoot.querySelector(s);
      const show = (s) => value(hass, s);
      const pct = (s) =>
        available(s) && Number.isFinite(+s.state)
          ? Math.max(0, Math.min(100, +s.state))
          : null;
      const limit = pct(f.limit_pct),
        soc = pct(f.soc);
      get("h1").textContent = this.config.label || bike?.name || "Stark Varg";
      get("#reported").textContent = available(f.updated)
        ? "Last reported · " + show(f.updated)
        : "";
      get("#soc").textContent = soc ?? "—";
      get("#fill").style.setProperty("--level", (soc ?? 0) + "%");
      get("#mark").hidden = limit === null;
      get("#mark").style.left = limit + "%";
      get("#limit").textContent = "Limit " + show(f.limit_pct);
      get("#status").textContent =
        status(f) +
        (f.charging?.state === "on" && status(f) === "Charging"
          ? " · " + show(f.power_w)
          : "");
      const stats = [
        ["Max power", f.set_power_w],
        ["Pack min", f.temp_min_c],
      ];
      if (sensor) stats.push(["Garage", sensor]);
      const html = stats
        .map(
          ([name, s]) =>
            `<div><small>${name}</small><b>${text(show(s))}</b></div>`,
        )
        .join("");
      if (this.stats !== html || !get(".stats").childElementCount)
        get(".stats").innerHTML = html;
      this.stats = html;
      get("figcaption").textContent = [f.pack_v, f.odometer_km, f.engine_hours]
        .filter(available)
        .map(show)
        .join("   /   ");
      const unit =
        f.temp_min_c?.attributes.unit_of_measurement ||
        f.temp_max_c?.attributes.unit_of_measurement;
      const groups = seriesFor(
        f,
        !unit || sensor?.attributes.unit_of_measurement === unit
          ? sensor
          : null,
      );
      const apex = !!customElements.get("apexcharts-card");
      const key = JSON.stringify([groups, apex, this.hours]);
      if (this.key !== key) {
        this.key = key;
        for (const button of this.shadowRoot.querySelectorAll("button"))
          button.setAttribute(
            "aria-pressed",
            Number(button.dataset.hours) === this.hours,
          );
        this.buildGraphs(groups, apex, key).catch(() => {
          if (key === this.key)
            get("footer").textContent =
              "Graphs unavailable. Refresh Home Assistant.";
        });
      }
      for (const card of this.shadowRoot.querySelectorAll("section > *"))
        card.hass = hass;
    }
    async buildGraphs(groups, apex, key) {
      const helpers = await window.loadCardHelpers();
      if (this.key !== key) return;
      const charts = this.shadowRoot.querySelector("#charts");
      charts.replaceChildren();
      for (const [title, series] of groups) {
        const section = document.createElement("section");
        section.textContent = title;
        const card = helpers.createCardElement(
          graphConfig(series, this.hours, apex),
        );
        card.hass = this.current;
        section.append(card);
        charts.append(section);
      }
      this.shadowRoot.querySelector("footer").textContent = apex
        ? ""
        : "Using Home Assistant history. For styled graphs, install ApexCharts Card in HACS and refresh.";
    }
  }
  customElements.define("varg-pro-card", ProCard);
  customElements.define(
    "ll-strategy-dashboard-varg-pro",
    class extends HTMLElement {
      static async generate(config, hass) {
        const views = discover(hass)
          .filter((b) => config.bikes?.[b.id])
          .map((b) => {
            const opts = config.bikes[b.id];
            return {
              title: opts.label || b.name,
              path: b.id,
              type: "panel",
              cards: [{ ...opts, type: "custom:varg-pro-card", device: b.id }],
            };
          });
        if (!views.length)
          views.push({
            title: "Varg Pro",
            cards: [
              {
                type: "markdown",
                content:
                  "No bike telemetry. Check the integration and refresh.",
              },
            ],
          });
        return { title: "Varg Pro", views };
      }
    },
  );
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

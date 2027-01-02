import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const source = readFileSync(
  new URL("../custom_components/stark_varg/www/garage.js", import.meta.url),
  "utf8",
);
function load(strategy = "garage") {
  const elements = new Map([["home-assistant", class {}]]);
  const env = {
    HTMLElement: class {},
    window: {},
    customElements: {
      get: (n) => elements.get(n),
      define: (n, c) => elements.set(n, c),
    },
  };
  vm.runInNewContext(source, env);
  vm.runInNewContext(source, env);
  assert.equal(env.window.customCards.length, 4);
  return elements.get("ll-strategy-dashboard-varg-" + strategy);
}
function sample() {
  const hass = { entities: {}, devices: {}, states: {} };
  for (const id of ["alpha", "beta"]) {
    hass.devices[id] = { name_by_user: id };
    for (const key of ["soc", "power_w", "temp_min_c", "fault"]) {
      const eid = "sensor.renamed_" + id + "_" + key;
      hass.entities[eid] = {
        platform: "stark_varg",
        device_id: id,
        translation_key: key,
      };
      hass.states[eid] = {
        entity_id: eid,
        state: "unavailable",
        attributes: {},
      };
    }
  }
  return hass;
}
test("a separate view per device and native graphs even for unavailable states", async () => {
  const garage = await load().generate({}, sample());
  assert.equal(garage.views.length, 2);
  const [first, second] = garage.views;
  assert.equal(first.sections[0].cards[0].device, "alpha");
  assert.equal(first.sections[0].cards[1].type, "history-graph");
  assert.equal(
    first.sections[0].cards[1].entities[0],
    "sensor.renamed_alpha_soc",
  );
  assert.equal(
    second.sections[3].cards[0].entities[0],
    "sensor.renamed_beta_fault",
  );
  assert.ok(!JSON.stringify(first).includes("beta"));
});
test("ApexCharts is opt-in and the selected theme propagates", async () => {
  const garage = await load().generate(
    { device: "beta", charts: "apexcharts", theme: "factory" },
    sample(),
  );
  assert.equal(garage.views.length, 1);
  const [card, graph] = garage.views[0].sections[1].cards;
  assert.equal(card.theme, "factory");
  assert.equal(graph.type, "custom:apexcharts-card");
  assert.equal(graph.series[0].entity, "sensor.renamed_beta_power_w");
});
test("no visible bikes shows a message", async () => {
  const garage = await load().generate({ device: "missing" }, sample());
  assert.equal(garage.views[0].cards[0].type, "markdown");
});

test("each dashboard only includes opted-in bikes and Pro keeps room sensors separate", async () => {
  const garage = await load().generate({ bikes: { alpha: {} } }, sample());
  assert.equal(garage.views.length, 1);
  const pro = await load("pro").generate(
    { bikes: { beta: { garage_temperature: "sensor.room", label: "EX" } } },
    sample(),
  );
  assert.equal(pro.views.length, 1);
  const [card] = pro.views[0].cards;
  assert.equal(card.device, "beta");
  assert.equal(card.garage_temperature, "sensor.room");
  assert.equal(pro.views[0].title, "EX");
  const both = await load("pro").generate(
    { bikes: { alpha: {}, beta: { garage_temperature: "sensor.other" } } },
    sample(),
  );
  assert.equal(both.views[0].cards[0].garage_temperature, undefined);
});

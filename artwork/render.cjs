// Run from the repository root with @resvg/resvg-js 2.6.2 on NODE_PATH.
const { readFileSync, writeFileSync } = require("node:fs");
const { Resvg } = require("@resvg/resvg-js");

const source = readFileSync(__dirname + "/varg.svg");
for (const [width, file] of [
  [256, "icon.png"],
  [512, "icon@2x.png"],
]) {
  const svg = new Resvg(source, { fitTo: { mode: "width", value: width } });
  writeFileSync(
    "custom_components/stark_varg/brand/" + file,
    svg.render().asPng(),
  );
}

# Project icon

Edit the named shapes and colors in [varg.svg](varg.svg). The project README
uses this file directly. Home Assistant uses the 256 and 512 pixel PNGs.

Run these commands from the repository root to export both sizes. The renderer
stays outside the integration and only needs installing once per tools folder.

```sh
tools_dir="${TMPDIR:-/tmp}/varg-vector"
npm install --prefix "$tools_dir" --no-audit --no-fund @resvg/resvg-js@2.6.2
NODE_PATH="$tools_dir/node_modules" node artwork/render.cjs
```

Commit the source and both PNGs together.

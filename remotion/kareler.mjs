// node kareler.mjs <comp> t1 t2 ... -> out/kare_<t>.png (one bundle, many stills)
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
const [comp, ...ts] = process.argv.slice(2);
const browserExecutable = process.env.REMOTION_CHROME || "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const composition = await selectComposition({ serveUrl, id: comp, browserExecutable, chromiumOptions: { gl: "swangle" } });
for (const t of ts) {
  const output = `out/kare_${Number(t).toFixed(2)}.png`;
  await renderStill({ composition, serveUrl, output, frame: Math.round(Number(t) * composition.fps), browserExecutable, chromiumOptions: { gl: "swangle" } });
  console.log(output);
}

// node onar.mjs <comp> <frames.txt> <outdir> -> <outdir>/f_<n>.png, one clean still per listed frame (see araclar/onar.py)
import { bundle } from "@remotion/bundler";
import { openBrowser, renderStill, selectComposition } from "@remotion/renderer";
import fs from "node:fs";
import path from "node:path";
const [comp, list, outdir] = process.argv.slice(2);
const frames = fs.readFileSync(list, "utf8").split(/\s+/).filter(Boolean).map(Number);
const browserExecutable = process.env.REMOTION_CHROME || "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const chromiumOptions = { gl: "swangle" };
fs.mkdirSync(outdir, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const puppeteerInstance = await openBrowser("chrome", { browserExecutable, chromiumOptions });
const composition = await selectComposition({ serveUrl, id: comp, browserExecutable, chromiumOptions, puppeteerInstance });
for (const frame of frames) {
  const output = path.join(outdir, `f_${frame}.png`);
  await renderStill({ composition, serveUrl, output, frame, browserExecutable, chromiumOptions, puppeteerInstance });
  console.log(output);
}
await puppeteerInstance.close({ silent: true });

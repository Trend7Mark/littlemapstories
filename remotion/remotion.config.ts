/**
 * Note: When using the Node.JS APIs, the config file
 * doesn't apply. Instead, pass options directly to the APIs.
 *
 * All configuration options: https://remotion.dev/docs/config
 */

import { Config } from "@remotion/cli/config";

Config.setRspack(true);
Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
Config.setDefaultPremountInSeconds(2);
// The map ground is WebGL: software GL works without a GPU (cloud containers)
Config.setChromiumOpenGlRenderer("swangle");
if (process.env.REMOTION_CHROME) Config.setBrowserExecutable(process.env.REMOTION_CHROME);
// One tab: with several tabs on software GL some screenshots caught another frame's overlays (flicker)
Config.setConcurrency(1);

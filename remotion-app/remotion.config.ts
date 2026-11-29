import {Config} from '@remotion/cli/config';
// Sandbox has Playwright's Chromium preinstalled; reuse it instead of downloading another.
Config.setBrowserExecutable('/opt/pw-browsers/chromium');
Config.setChromiumOpenGlRenderer('angle');

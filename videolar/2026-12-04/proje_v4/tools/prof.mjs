import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'node:path';
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const be = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const scale = Number(process.env.SCALE || 2);
for (const id of (process.env.IDS || 'Reels4K').split(',')) {
  const composition = await selectComposition({serveUrl, id, browserExecutable: be, chromiumOptions: {gl: 'swangle'}});
  for (const fr of process.argv.slice(2)) {
    const t = Date.now();
    await renderStill({serveUrl, composition, frame: Number(fr), scale, output: `/tmp/claude-0/s/362725460419/scratchpad/p_${id}_${fr}.jpg`, imageFormat: 'jpeg', browserExecutable: be, chromiumOptions: {gl: 'swangle'}});
    console.log(id, fr, Date.now() - t, 'ms');
  }
}

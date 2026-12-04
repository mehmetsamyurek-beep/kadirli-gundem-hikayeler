// Kullanım: node tools/stills.mjs <çıktı_klasörü> kare1 kare2 ...
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'node:path';
const [out, ...frames] = process.argv.slice(2);
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const browserExecutable = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const composition = await selectComposition({serveUrl, id: process.env.COMP || 'Reels4K', browserExecutable, chromiumOptions: {gl: 'swangle'}});
for (const fr of frames) {
  await renderStill({serveUrl, composition, frame: Number(fr), output: `${out}/f${String(fr).padStart(4, '0')}.jpg`, imageFormat: 'jpeg', jpegQuality: 85, browserExecutable, chromiumOptions: {gl: 'swangle'}});
  console.log('ok', fr);
}

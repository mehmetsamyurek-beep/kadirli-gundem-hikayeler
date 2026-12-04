import {Config} from '@remotion/cli/config';

// Kare bazlı, deterministik render. Tarayıcı: ortamdaki Chromium headless shell.
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(95);
Config.setConcurrency(3);
Config.setChromiumOpenGlRenderer('swangle');
Config.setBrowserExecutable('/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell');
Config.setOffthreadVideoCacheSizeInBytes(2 * 1024 * 1024 * 1024);

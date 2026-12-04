import {continueRender, delayRender, staticFile} from 'remotion';

// Türkçe karakterler (ğ, ş, ı, İ, ç, ö, ü, â) latin-ext alt kümesinde; iki alt küme de yüklenir.
const LATIN = 'U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD';
const LATIN_EXT = 'U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C0, U+2113, U+2C60-2C7F, U+A720-A7FF';

type Spec = {family: string; file: string; weight: number; style: 'normal' | 'italic'};

const specs: Spec[] = [];
for (const w of [500, 600, 700, 800, 900]) {
  specs.push({family: 'Montserrat', file: `montserrat-latin-${w}-normal.woff2`, weight: w, style: 'normal'});
  specs.push({family: 'Montserrat', file: `montserrat-latin-ext-${w}-normal.woff2`, weight: w, style: 'normal'});
}
for (const w of [500, 700]) {
  specs.push({family: 'Playfair Display', file: `playfair-display-latin-${w}-italic.woff2`, weight: w, style: 'italic'});
  specs.push({family: 'Playfair Display', file: `playfair-display-latin-ext-${w}-italic.woff2`, weight: w, style: 'italic'});
}

let loaded = false;
export const ensureFonts = () => {
  if (loaded || typeof document === 'undefined') return;
  loaded = true;
  const handle = delayRender('Yazı tipleri yükleniyor');
  const faces = specs.map((s) => {
    const ff = new FontFace(s.family, `url(${staticFile('fonts/' + s.file)}) format('woff2')`, {
      weight: String(s.weight),
      style: s.style,
      unicodeRange: s.file.includes('-ext-') ? LATIN_EXT : LATIN,
    });
    document.fonts.add(ff);
    return ff.load();
  });
  Promise.all(faces)
    .then(() => continueRender(handle))
    .catch((e) => {
      console.error(e);
      continueRender(handle);
    });
};

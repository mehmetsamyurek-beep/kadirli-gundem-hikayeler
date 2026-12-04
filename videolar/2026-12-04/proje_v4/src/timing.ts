import data from './timing.json';
import {FPS} from './theme';

export type Word = {w: string; s: number; e: number};
export const WORDS: Word[] = data.words;

/** i. kelimenin başladığı kare (mutlak, video zaman çizelgesinde) */
export const ws = (i: number) => Math.round(WORDS[i].s * FPS);
/** i. kelimenin bittiği kare */
export const we = (i: number) => Math.round(WORDS[i].e * FPS);

// Sahne sınırları (kare). Kurgu kararları seslendirmeye bağlıdır; timing.json değişirse
// sınırlar kelime indekslerinden yeniden hesaplanır.
const at = (s: number) => Math.round(s * FPS);
export const SC = {
  hook: {from: 0, to: ws(16) - 2},                 // "Odun" öncesi
  sacFull: {from: ws(16) - 2, to: ws(23) - 8},     // odun kömürü … parçalanır
  malzeme: {from: ws(23) - 8, to: ws(30) - 2},      // yarım ekmek, domates, soğan
  yag: {from: ws(30) - 2, to: ws(37) - 4},          // ekmeğin ucu yağa
  tabla: {from: ws(37) - 4, to: ws(48) - 5},        // tablacılar → sucukçu
  ci: {from: ws(48) - 5, to: ws(57) - 8},           // coğrafi işaret
  donus: {from: ws(57) - 8, to: ws(64) - 6},        // ama her lezzet…
  dovme: {from: ws(64) - 6, to: ws(68) - 4},
  akit: {from: ws(68) - 4, to: ws(71) - 4},
  dogrambac: {from: ws(71) - 4, to: ws(74) - 4},
  eller: {from: ws(74) - 4, to: ws(85) - 5},
  oneri: {from: ws(85) - 5, to: ws(94) - 4},
  kultur: {from: ws(94) - 4, to: ws(99) - 6},
  final: {from: ws(99) - 6, to: at(53.5)},
};
export const TOTAL = SC.final.to;
export const dur = (k: keyof typeof SC) => SC[k].to - SC[k].from;

import {ws, we} from '../timing';

/** Her sahne, kendi Sequence'inin mutlak başlangıç karesini (base) alır.
 *  Kelime zamanları mutlak olduğundan sahne içi kare = mutlak − base. */
export type SceneProps = {base: number; dur: number; lead: number};

export const relS = (base: number) => (i: number) => ws(i) - base;
export const relE = (base: number) => (i: number) => we(i) - base;

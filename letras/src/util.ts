// util.ts : tiempos y curvas suaves de las letras
export const PAPAYA = '#FF8000';
export const TINTA = '#111214';
export const AMARILLO = '#FFD60A';
export const GEIST = '"Geist Variable", sans-serif';

export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const tr = (f: number, a: number, b: number) => clamp((f - a) / (b - a));
export const s5 = (t: number) => t * t * t * (t * (6 * t - 15) + 10);
export const sal = (t: number, k = 5) => (1 - Math.exp(-k * clamp(t))) / (1 - Math.exp(-k));
export const ent = (t: number, p = 2.6) => Math.pow(clamp(t), p);
export const mez = (a: number, b: number, t: number) => a + (b - a) * t;
// resorte: 0 -> 1 con un rebote corto ; f en cuadros
export const resorte = (f: number, w = 21, d = 11) => (f <= 0 ? 0 : 1 - Math.exp((-d * f) / 60) * Math.cos((w * f) / 60));


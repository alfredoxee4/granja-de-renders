// Tarjeta.tsx : la tarjeta clara de cada frase. Estilo fijo de Alfredo: Geist gruesa, palabra clave en naranja y, en los reels de la marca,
// la misma frase en ingles, chiquita, debajo. Si son dos renglones, quedan del mismo ancho.
import React from 'react';
import {Emoji, En} from './letras';
import {GEIST, mez, resorte, s5, tr} from './util';

export const CLARO = '#FFFCF7';
export const NEGRO = '#1C1714';
export const FUEGO = '#F25A00';
export const GRIS = '#54493F';
export const SOMBRA_T = '0 2px 6px rgba(20,12,6,.18), 0 12px 34px rgba(20,12,6,.26)';
const PESO = 720;
const AIRE = -0.02;
export const letra = (t: number, peso = PESO): React.CSSProperties => ({fontFamily: GEIST, fontWeight: peso, fontSize: t, color: NEGRO, letterSpacing: `${AIRE}em`, lineHeight: 1.14, whiteSpace: 'nowrap'});

let lienzo: CanvasRenderingContext2D | null = null;
/** ancho de un renglon en em (la fuente ya esta cargada cuando esto se dibuja) */
export const enEm = (s: string) => {
  lienzo = lienzo ?? document.createElement('canvas').getContext('2d')!;
  lienzo.font = `${PESO} 100px ${GEIST}`;
  return lienzo.measureText(s).width / 100 + AIRE * [...s].length;
};
const EMOJI = 1.06;
const HUECO = 0.22;

export type Frase = {x?: number; y: number; t?: number; texto: string | string[]; en?: string; clave?: string[]; emoji?: string};
export const Tarjeta: React.FC<Frase & {f: number; fin?: number}> = ({f, fin = 9999, x = 540, y, t = 46, texto, en, clave = [], emoji}) => {
  if (f < 0) return null;
  const b = s5(tr(f, fin, fin + 7));
  if (b >= 1) return null;
  const a = resorte(f, 16, 12);
  const R = Array.isArray(texto) ? texto : [texto];
  const w = R.map((l, i) => enEm(l) + (emoji && i === R.length - 1 ? HUECO + EMOJI : 0));
  const W = Math.max(...w);
  let n = 0;
  return (
    <En x={x} y={y}>
      <div style={{background: CLARO, borderRadius: t * 0.54, padding: `${t * 0.28}px ${t * 0.6}px ${t * 0.34}px`, boxShadow: SOMBRA_T, opacity: tr(f, -1, 4) * (1 - b), transform: `translateY(${(1 - a) * 26 + b * 12}px) scale(${mez(0.9, 1, a) - 0.05 * b})`, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        {R.map((l, i) => {
          const s = (t * W) / w[i];
          return (
            <div key={i} style={{...letra(s), display: 'flex', alignItems: 'center'}}>
              <span>
                {l.split(' ').map((p, k) => {
                  const u = resorte(f - 1 - 1.4 * n++, 17, 12);
                  return (
                    <React.Fragment key={k}>
                      {k ? ' ' : null}
                      <span style={{display: 'inline-block', transform: `translateY(${(1 - u) * s * 0.22}px)`, color: clave.includes(p) ? FUEGO : undefined}}>{p}</span>
                    </React.Fragment>
                  );
                })}
              </span>
              {emoji && i === R.length - 1 ? <Emoji c={emoji} t={s * EMOJI} style={{filter: 'none', marginLeft: s * HUECO, transform: `scale(${mez(0.4, 1, resorte(f - 4, 17, 9))}) rotate(${(1 - resorte(f - 4, 14, 8)) * -24}deg)`}} /> : null}
            </div>
          );
        })}
        {en ? <div style={{...letra(t * 0.64, 520), color: GRIS, letterSpacing: '-0.005em', marginTop: t * 0.05}}>{en}</div> : null}
      </div>
    </En>
  );
};

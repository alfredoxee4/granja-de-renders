// Titulo.tsx : el titulo del reel. Uno solo, fijo y completo desde el primer cuadro: dos renglones del mismo ancho.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {Emoji} from './letras';
import {CLARO, FUEGO, GRIS, SOMBRA_T, enEm, letra} from './Tarjeta';
import {resorte, s5, sal, tr} from './util';

const ANCHO = 520;
const UNO = 'Le dije a mi esposa';
const DOS = 'que cociné 3 horas';

export const Titulo: React.FC<{y: number; fin: number; desde?: number}> = ({y, fin, desde = 0}) => {
  const f = useCurrentFrame() + desde;
  const v = s5(tr(f, fin, fin + 9));
  if (v >= 1) return null;
  const t1 = ANCHO / enEm(UNO);
  const t2 = ANCHO / enEm(DOS);
  const raya = sal(tr(f, 62, 84), 2.6); // el subrayado se dibuja cuando la voz dice «tres horas»
  const pena = f > 66 ? 0.2 * Math.exp((-(f - 66) / 60) * 5) * Math.sin(((f - 66) / 60) * 24) : 0;
  const e = f < 0 ? resorte(f - desde + 1, 24, 21) : 1; // al final del reel entra otra vez, para que el bucle no se note
  return (
    <div style={{position: 'absolute', left: 540, top: y, width: 0, height: 0, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
      <div style={{flex: 'none', position: 'relative', background: CLARO, borderRadius: 26, padding: '12px 28px 15px', boxShadow: SOMBRA_T, opacity: tr(e, 0, 0.35) * (1 - v), transform: `translateY(${-10 * v + 8 * (1 - e)}px) scale(${(0.92 + 0.08 * e) * (1 - 0.06 * v)})`, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <div style={{...letra(t1), lineHeight: 1.16}}>{UNO}</div>
        <div style={{...letra(t2), lineHeight: 1.12}}>
          que cociné{' '}
          <span style={{color: FUEGO, position: 'relative', display: 'inline-block'}}>
            3 horas
            <svg width="100%" height={10} viewBox="0 0 300 12" preserveAspectRatio="none" style={{position: 'absolute', left: 0, bottom: -4, overflow: 'visible'}}>
              <path d="M3 8 C 70 3, 180 2.5, 297 6" fill="none" stroke={FUEGO} strokeWidth={6} strokeLinecap="round" strokeDasharray={`${300 * raya} 400`} opacity={raya > 0.01 ? 1 : 0} />
            </svg>
          </span>
        </div>
        <div style={{...letra(22, 500), color: GRIS, letterSpacing: '-0.005em', marginTop: 6}}>I told my wife I cooked for 3 hours</div>
        <Emoji c="1f92b" t={64} style={{position: 'absolute', right: -28, top: -36, filter: 'drop-shadow(0 4px 9px rgba(20,12,6,.28))', transform: `rotate(${10 + 60 * pena}deg) scale(${1 + pena})`}} />
      </div>
    </div>
  );
};

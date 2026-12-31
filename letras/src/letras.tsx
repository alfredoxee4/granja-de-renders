// letras.tsx : el emoji de Apple como imagen y el centrado de verdad, para todas las letras
import React from 'react';
import {Img, staticFile} from 'remotion';

export const Emoji: React.FC<{c: string; t: number; style?: React.CSSProperties}> = ({c, t, style}) => (
  <Img src={staticFile(`emoji/${c}.png`)} style={{width: t, height: t, display: 'inline-block', filter: 'drop-shadow(0 3px 10px rgba(0,0,0,.35))', ...style}} />
);

/** Centrado de verdad: x es el centro */
export const En: React.FC<{x?: number; y: number; giro?: number; children: React.ReactNode; style?: React.CSSProperties}> = ({x = 540, y, giro = 0, children, style}) => (
  <div style={{position: 'absolute', left: x, top: y, width: 0, height: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: giro ? `rotate(${giro}deg)` : undefined, ...style}}>
    <div style={{flex: 'none'}}>{children}</div>
  </div>
);

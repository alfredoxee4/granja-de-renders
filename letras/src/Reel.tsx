// Reel.tsx : solo las letras, sobre transparente. Van encima del montaje (montaje/base.py) con los mismos cuadros
import '@fontsource-variable/geist';
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, useCurrentFrame} from 'remotion';
import {Frase, Tarjeta} from './Tarjeta';
import {Titulo} from './Titulo';
import linea from './linea.json';

export const DURA = linea.dura;
type F = Frase & {a: number; b: number; corte?: boolean};
export const Letras: React.FC = () => {
  const f = useCurrentFrame();
  const [lista, setLista] = useState(false);
  const [h] = useState(() => delayRender('fuente'));
  useEffect(() => {
    Promise.all([500, 720].map((p) => document.fonts.load(`${p} 40px "Geist Variable"`))).then(() => {
      setLista(true);
      continueRender(h);
    });
  }, [h]);
  if (!lista) return null;
  return (
    <AbsoluteFill>
      {f < linea.titulo.fin + 10 ? <Titulo y={linea.titulo.y} fin={linea.titulo.fin} /> : null}
      {(linea.frases as F[]).map(({a, b, corte, ...q}) => (f >= a && f < b ? <Tarjeta key={a} f={f - a} fin={corte ? undefined : b - a - 7} {...q} /> : null))}
    </AbsoluteFill>
  );
};

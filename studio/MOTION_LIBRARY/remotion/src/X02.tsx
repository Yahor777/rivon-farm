// RVN-0002 «Słup, dwie belki, Trojak 3D» — Motion: one farm shot (Blender X02, 4 camera set-ups), no text except end card A over the
// continuing shot, winter garden ambience + impacts (foley_x02.py) + S1.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Composition, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame, delayRender, continueRender } from "remotion";
import { Video, Audio } from "@remotion/media";
import "@fontsource/manrope/600.css";
import "@fontsource/manrope/700.css";
import "@fontsource/manrope/latin-ext-600.css";
import "@fontsource/manrope/latin-ext-700.css";

export const X02_TOTAL = 450;
const FADE = Easing.bezier(0.45, 0, 0.2, 1);
const EASE = Easing.bezier(0.2, 0.7, 0.1, 1);
const CL = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const k = (f: number, i: number[], o: number[], fade = false) => interpolate(f, i, o, { ...CL, easing: fade ? FADE : EASE });
const FONT = "Manrope, sans-serif";
const SHADOW = "0 1px 2px rgba(0,0,0,.55), 0 2px 10px rgba(0,0,0,.5), 0 0 24px rgba(0,0,0,.25)";

const Fonts: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [h] = useState(() => delayRender("manrope"));
  useEffect(() => {
    Promise.all([document.fonts.load("600 40px Manrope", "Łączniki"), document.fonts.load("700 40px Manrope", "Łączniki")]).then(() => continueRender(h));
  }, [h]);
  return <>{children}</>;
};

const EndLogo: React.FC = () => {
  const f = useCurrentFrame();
  const o = k(f, [0, 22], [0, 1], true);   // QA r1: perceived reveal ~14 f
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(11,12,13,0) 55%, rgba(11,12,13,.40) 78%, rgba(11,12,13,.40) 100%)", opacity: o }} />
      <Img src={staticFile("logo_w.png")} style={{ position: "absolute", left: 280, top: 1346, width: 520, opacity: o, filter: `blur(${(1 - o) * 12}px)`, scale: k(f, [0, 40], [1.04, 1]) }} />
      <div style={{ position: "absolute", top: 1456, width: 1080, textAlign: "center", fontFamily: FONT, fontWeight: 600, fontSize: 30, letterSpacing: "0.04em", color: "rgba(255,255,255,.78)", opacity: k(f, [10, 24], [0, 1], true) }}>
        Łączniki konstrukcyjne do drewna
      </div>
    </AbsoluteFill>
  );
};

export const X02_CFG = { logo: 392 };   // pull-back nearly at rest; 36 f at 100 %

export const X02: React.FC = () => {
  const c = X02_CFG;
  return (
    <Fonts>
      <AbsoluteFill style={{ background: "#0b0c0d" }}>
        <Video src={staticFile("rvn0002/shot.mp4")} muted style={{ width: 1080, height: 1920 }} />
        <Sequence from={c.logo} durationInFrames={X02_TOTAL - c.logo} name="logo"><EndLogo /></Sequence>
        <Audio src={staticFile("rvn0002/mix.wav")} />
      </AbsoluteFill>
    </Fonts>
  );
};

export const X02Compositions: React.FC = () => (
  <Composition id="RVN0002" component={X02} durationInFrames={X02_TOTAL} fps={30} width={1080} height={1920} />
);

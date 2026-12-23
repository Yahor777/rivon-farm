// RVN-0018 «Drewno i stal z bliska» — Motion/ASMR: farm shot (Blender X18, hard cuts baked in), one small label in the
// pull-back, end card A over the continuing shot, foley mix (foley_x18.py + S1).
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Composition, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame, delayRender, continueRender } from "remotion";
import { Video, Audio } from "@remotion/media";
import "@fontsource/manrope/600.css";
import "@fontsource/manrope/700.css";
import "@fontsource/manrope/latin-ext-600.css";
import "@fontsource/manrope/latin-ext-700.css";

export const X18_TOTAL = 495;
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

const Label: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const o = Math.min(k(f, [0, 30], [0, 1], true), k(f, [dur - 16, dur], [1, 0], true));   // QA r2: perceived in 11 f at 22 -> 30 (14-18 f)
  return (
    <div style={{ position: "absolute", top: 300, left: 100, opacity: o, translate: `0px ${k(f, [0, 30], [16, 0])}px`, filter: `blur(${(1 - o) * 6}px)` }}>
      <div style={{ fontFamily: FONT, fontWeight: 700, fontSize: 64, letterSpacing: "-0.025em", color: "white", textShadow: SHADOW }}>Trojak 3D</div>
    </div>
  );
};

const EndLogo: React.FC = () => {
  const f = useCurrentFrame();
  const o = k(f, [0, 22], [0, 1], true);   // QA r1: perceived reveal ~14 f
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(11,12,13,0) 55%, rgba(11,12,13,.40) 78%, rgba(11,12,13,.40) 100%)", opacity: o }} />
      <Img src={staticFile("logo_w.png")} style={{ position: "absolute", left: 280, top: 1330, width: 520, opacity: o, filter: `blur(${(1 - o) * 12}px)`, scale: k(f, [0, 40], [1.04, 1]) }} />
      <div style={{ position: "absolute", top: 1440, width: 1080, textAlign: "center", fontFamily: FONT, fontWeight: 600, fontSize: 30, letterSpacing: "0.04em", color: "rgba(255,255,255,.78)", opacity: k(f, [10, 24], [0, 1], true) }}>
        Łączniki konstrukcyjne do drewna
      </div>
    </AbsoluteFill>
  );
};

export const X18_CFG = { label: [356, 430] as [number, number], logo: 436 };

export const X18: React.FC = () => {
  const c = X18_CFG;
  return (
    <Fonts>
      <AbsoluteFill style={{ background: "#0b0c0d" }}>
        <Video src={staticFile("rvn0018/shot.mp4")} muted style={{ width: 1080, height: 1920 }} />
        <Sequence from={c.label[0]} durationInFrames={c.label[1] - c.label[0]} name="label"><Label dur={c.label[1] - c.label[0]} /></Sequence>
        <Sequence from={c.logo} durationInFrames={X18_TOTAL - c.logo} name="logo"><EndLogo /></Sequence>
        <Audio src={staticFile("rvn0018/mix.wav")} />
      </AbsoluteFill>
    </Fonts>
  );
};

export const X18Compositions: React.FC = () => (
  <Composition id="RVN0018" component={X18} durationInFrames={X18_TOTAL} fps={30} width={1080} height={1920} />
);

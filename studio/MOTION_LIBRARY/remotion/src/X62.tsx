// RVN-0062 «Krokiew nie leży na belce» — Detail: one farm shot (Blender X62: rafter into Mocowanie belek 2 -> crane over the frame -> pull-back),
// voice v3 (VoxCPM2, 2 blocks), captions timed to the voice, end card A over the moving shot, frosty winter ambience + S1.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Composition, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame, delayRender, continueRender } from "remotion";
import { Video, Audio } from "@remotion/media";
import "@fontsource/manrope/600.css";
import "@fontsource/manrope/latin-ext-600.css";

export const X62_TOTAL = 480;
// timings from words.json (faster-whisper on the mastered voice)
export const X62_CFG = {
  logo: 420,
  captions: [
    { text: "Ta krokiew nie leży na belce.", start: 0.40, end: 2.10 },
    { text: "Od góry wchodzi w łącznik\nMocowanie belek 2.", start: 2.36, end: 5.05 },
    { text: "Łącznik przykręcasz\npo wewnętrznej stronie belki.", start: 5.52, end: 8.22 },
    { text: "I tak przy każdej krokwi.", start: 8.62, end: 10.15, top: 1400 },
  ],
};
const FADE = Easing.bezier(0.45, 0, 0.2, 1);
const EASE = Easing.bezier(0.2, 0.7, 0.1, 1);
const CL = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const k = (f: number, i: number[], o: number[], fade = false) => interpolate(f, i, o, { ...CL, easing: fade ? FADE : EASE });
const FONT = "Manrope, sans-serif";

const Fonts: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [h] = useState(() => delayRender("manrope"));
  useEffect(() => {
    Promise.all([document.fonts.load("600 40px Manrope", "Łączniki")]).then(() => continueRender(h));
  }, [h]);
  return <>{children}</>;
};

const Caption: React.FC<{ text: string; dur: number; top?: number }> = ({ text, dur, top = 1258 }) => {
  const f = useCurrentFrame();
  const o = Math.min(k(f, [0, 14], [0, 1]), k(f, [dur - 9, dur], [1, 0]));     // QA r1 P2: 14-frame fade-in (brand standard)
  return (
    <>
      <div style={{ position: "absolute", left: 60, top: top - 58, width: 960, height: 240, opacity: o * 0.30, background: "radial-gradient(ellipse 50% 50% at 50% 50%, rgba(11,12,13,.56), rgba(11,12,13,0) 100%)" }} />
      <div style={{ position: "absolute", top, left: 100, width: 880, textAlign: "center", fontFamily: FONT, fontWeight: 600, fontSize: 44, lineHeight: 1.25,
        color: "white", whiteSpace: "pre-line", letterSpacing: "-0.01em", textShadow: "0 2px 18px rgba(0,0,0,.72), 0 0 3px rgba(0,0,0,.55), 0 1px 1px rgba(0,0,0,.35)", opacity: o,
        translate: `0px ${k(f, [0, 8], [10, 0])}px`, filter: `blur(${(1 - Math.min(1, k(f, [0, 14], [0, 1]))) * 6}px)` }}>
        {text}
      </div>
    </>
  );
};

const EndLogo: React.FC = () => {
  const f = useCurrentFrame();
  const o = k(f, [0, 22], [0, 1], true);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(11,12,13,0) 55%, rgba(11,12,13,.42) 78%, rgba(11,12,13,.42) 100%)", opacity: o }} />
      <Img src={staticFile("logo_w.png")} style={{ position: "absolute", left: 280, top: 1346, width: 520, opacity: o, filter: `blur(${(1 - o) * 12}px)`, scale: k(f, [0, 40], [1.04, 1]) }} />
      <div style={{ position: "absolute", top: 1456, width: 1080, textAlign: "center", fontFamily: FONT, fontWeight: 600, fontSize: 30, letterSpacing: "0.04em", color: "rgba(255,255,255,.78)", opacity: k(f, [10, 24], [0, 1], true) }}>
        Łączniki konstrukcyjne do drewna
      </div>
    </AbsoluteFill>
  );
};

export const X62: React.FC = () => {
  const cfg = X62_CFG;
  const caps = cfg.captions as { text: string; start: number; end: number; top?: number }[];
  const fr = (s: number) => Math.round(s * 30);
  return (
    <Fonts>
      <AbsoluteFill style={{ background: "#0b0c0d" }}>
        <Video src={staticFile("rvn0062/shot.mp4")} muted style={{ width: 1080, height: 1920 }} />
        {caps.map((c, i) => {
          const a = fr(c.start) - 3; const b = Math.min(fr(c.end) + 8, caps[i + 1] ? fr(caps[i + 1].start) - 3 : cfg.logo - 2);     // 14-frame fade (QA r2: start 3 frames early)
          return <Sequence key={i} from={a} durationInFrames={b - a} name={`cap${i}`}><Caption text={c.text} dur={b - a} top={c.top} /></Sequence>;
        })}
        <Sequence from={cfg.logo} durationInFrames={X62_TOTAL - cfg.logo} name="logo"><EndLogo /></Sequence>
        <Audio src={staticFile("rvn0062/mix.wav")} />
      </AbsoluteFill>
    </Fonts>
  );
};

export const X62Compositions: React.FC = () => (
  <Composition id="RVN0062" component={X62} durationInFrames={X62_TOTAL} fps={30} width={1080} height={1920} />
);

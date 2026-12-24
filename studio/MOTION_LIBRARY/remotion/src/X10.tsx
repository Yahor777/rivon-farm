// RVN-0010 «Pergola na rodzinne kolacje» — Projects: one farm shot (Blender X10, blue hour, one continuous camera move),
// voice v3 (VoxCPM2, 2 blocks), captions timed to the voice (faster-whisper word timestamps), end card A over the moving shot,
// evening garden ambience + S1.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Composition, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame, delayRender, continueRender } from "remotion";
import { Video, Audio } from "@remotion/media";
import "@fontsource/manrope/600.css";
import "@fontsource/manrope/latin-ext-600.css";

export const X10_TOTAL = 525;
// voice v1_s2 + v2_s2 (VoxCPM2 v3), +0.30 s pause before «A kolacja» (pre-final r1 P1-4), starts 0.40 s; word times from faster-whisper (large-v3-turbo) on the mastered voice
export const X10_CFG = {
  logo: 465,
  captions: [
    { text: "Wieczór, długi stół\ni miejsce dla całej rodziny.", start: 0.40, end: 3.34 },
    { text: "Nad nim drewniane krokwie,", start: 3.58, end: 5.14 },
    { text: "a w narożnikach\nłączniki Trojak 3D.", start: 5.30, end: 7.42 },
    { text: "Stal ocynkowana ogniowo,\nmalowana proszkowo na czarno.", start: 7.78, end: 11.28 },
    { text: "A kolacja przeciąga się\ndo późna.", start: 11.68, end: 13.62 },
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

const Caption: React.FC<{ text: string; dur: number }> = ({ text, dur }) => {
  const f = useCurrentFrame();
  const o = Math.min(k(f, [0, 6], [0, 1]), k(f, [dur - 9, dur], [1, 0]));
  return (
    <>
      <div style={{ position: "absolute", left: 60, top: 1200, width: 960, height: 240, opacity: o * 0.85, background: "radial-gradient(ellipse 50% 50% at 50% 50%, rgba(11,12,13,.56), rgba(11,12,13,0) 100%)" }} />
      <div style={{ position: "absolute", top: 1258, left: 100, width: 880, textAlign: "center", fontFamily: FONT, fontWeight: 600, fontSize: 44, lineHeight: 1.25,
        color: "white", whiteSpace: "pre-line", letterSpacing: "-0.01em", textShadow: "0 2px 16px rgba(0,0,0,.55), 0 0 2px rgba(0,0,0,.35)", opacity: o,
        translate: `0px ${k(f, [0, 8], [10, 0])}px`, filter: `blur(${(1 - Math.min(1, k(f, [0, 6], [0, 1]))) * 6}px)` }}>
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

export const X10: React.FC = () => {
  const cfg = X10_CFG;
  const caps = cfg.captions as { text: string; start: number; end: number }[];
  const fr = (s: number) => Math.round(s * 30);
  return (
    <Fonts>
      <AbsoluteFill style={{ background: "#0b0c0d" }}>
        <Video src={staticFile("rvn0010/shot.mp4")} muted style={{ width: 1080, height: 1920 }} />
        {caps.map((c, i) => {
          const a = fr(c.start) - 2; const b = Math.min(fr(c.end) + 8, caps[i + 1] ? fr(caps[i + 1].start) - 2 : cfg.logo - 2);
          return <Sequence key={i} from={a} durationInFrames={b - a} name={`cap${i}`}><Caption text={c.text} dur={b - a} /></Sequence>;
        })}
        <Sequence from={cfg.logo} durationInFrames={X10_TOTAL - cfg.logo} name="logo"><EndLogo /></Sequence>
        <Audio src={staticFile("rvn0010/mix.wav")} />
      </AbsoluteFill>
    </Fonts>
  );
};

export const X10Compositions: React.FC = () => (
  <Composition id="RVN0010" component={X10} durationInFrames={X10_TOTAL} fps={30} width={1080} height={1920} />
);

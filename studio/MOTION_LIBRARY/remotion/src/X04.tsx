// RVN-0004 «Pusty taras, a potem pergola» — Projects: two farm shots on the same baked camera (Blender X04B "before" f1-140,
// X04 "after" f1-480), soft vertical wipe before -> after (left to right, with the image motion), voice v3 (VoxCPM2, 2 blocks),
// captions timed to the voice (faster-whisper), end card A over the moving shot, midday garden ambience + S1.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Composition, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame, delayRender, continueRender } from "remotion";
import { Video, Audio } from "@remotion/media";
import "@fontsource/manrope/600.css";
import "@fontsource/manrope/latin-ext-600.css";

export const X04_TOTAL = 480;
// voice v1_s1 (0.35 s) + v2_s3 (atempo 0.92, +0.30 s pause before «W cieniu», 5.00 s), VoxCPM2 v3; word times: faster-whisper on the mastered voice
export const X04_CFG = {
  logo: 430,
  wipe: [94, 124],
  captions: [
    { text: "Pusty taras.", start: 0.35, end: 1.14 },
    { text: "Gołe płyty\ni ani skrawka cienia.", start: 1.32, end: 3.08 },
    { text: "Słupy i belki z drewna,", start: 5.00, end: 6.50 },
    { text: "a w każdym rogu spina je\nczarny Trojak 3D.", start: 6.72, end: 9.30 },
    { text: "W cieniu krokwi\naż chce się posiedzieć.", start: 10.12, end: 12.02 },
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

const Caption: React.FC<{ text: string; dur: number; bare?: boolean }> = ({ text, dur, bare }) => {
  const f = useCurrentFrame();
  const o = Math.min(k(f, [0, 6], [0, 1]), k(f, [dur - 9, dur], [1, 0]));
  return (
    <>
      {!bare && <div style={{ position: "absolute", left: 60, top: 1200, width: 960, height: 240, opacity: o * 0.30, background: "radial-gradient(ellipse 50% 50% at 50% 50%, rgba(11,12,13,.56), rgba(11,12,13,0) 100%)" }} />}
      <div style={{ position: "absolute", top: 1258, left: 100, width: 880, textAlign: "center", fontFamily: FONT, fontWeight: 600, fontSize: 44, lineHeight: 1.25,
        color: "white", whiteSpace: "pre-line", letterSpacing: "-0.01em", textShadow: bare ? "0 0 2px rgba(20,16,12,.85), 0 1px 3px rgba(20,16,12,.75), 0 2px 10px rgba(20,16,12,.55)" : "0 2px 18px rgba(0,0,0,.72), 0 0 3px rgba(0,0,0,.55), 0 1px 1px rgba(0,0,0,.35)", opacity: o,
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

const Before: React.FC = () => {
  const f = useCurrentFrame();
  const [w0, w1] = X04_CFG.wipe;
  const x = interpolate(f, [w0, w1], [-110, 1190], { ...CL, easing: Easing.bezier(0.33, 0, 0.67, 1) });   // pre-final r1 P1-1: even sweep          // soft edge centre (px); left of it = after, right = before
  const m = `linear-gradient(90deg, rgba(0,0,0,0) ${x - 110}px, rgba(0,0,0,1) ${x + 110}px)`;
  return (
    <AbsoluteFill style={{ WebkitMaskImage: m, maskImage: m }}>
      <Video src={staticFile("rvn0004/before.mp4")} muted style={{ width: 1080, height: 1920 }} />
    </AbsoluteFill>
  );
};

export const X04: React.FC = () => {
  const cfg = X04_CFG;
  const caps = cfg.captions as { text: string; start: number; end: number }[];
  const fr = (s: number) => Math.round(s * 30);
  return (
    <Fonts>
      <AbsoluteFill style={{ background: "#0b0c0d" }}>
        <Video src={staticFile("rvn0004/shot.mp4")} muted style={{ width: 1080, height: 1920 }} />
        <Sequence from={0} durationInFrames={cfg.wipe[1] + 2} name="before"><Before /></Sequence>
        {caps.map((c, i) => {
          const a = fr(c.start) - 2; const b = Math.min(fr(c.end) + 8, caps[i + 1] ? fr(caps[i + 1].start) - 2 : cfg.logo - 2);
          return <Sequence key={i} from={a} durationInFrames={b - a} name={`cap${i}`}><Caption text={c.text} dur={b - a} bare={i < 2} /></Sequence>;
        })}
        <Sequence from={cfg.logo} durationInFrames={X04_TOTAL - cfg.logo} name="logo"><EndLogo /></Sequence>
        <Audio src={staticFile("rvn0004/mix.wav")} />
      </AbsoluteFill>
    </Fonts>
  );
};

export const X04Compositions: React.FC = () => (
  <Composition id="RVN0004" component={X04} durationInFrames={X04_TOTAL} fps={30} width={1080} height={1920} />
);

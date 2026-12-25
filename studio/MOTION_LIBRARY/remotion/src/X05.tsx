// RVN-0005 «Drewno na pergolę maluj przed montażem» — Akademia: 7 farm shots (Blender A05_1..A05_7, a05_shots.py) cut into one
// shot.mp4 (assemble_a05.sh), voice v1 (VoxCPM2 method v3) placed on the v3 timeline, captions timed to the voice
// (words_v3.json), end card A, garden ambience + synthetic brush/slide foley + S1.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Composition, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame, delayRender, continueRender } from "remotion";
import { Video, Audio } from "@remotion/media";
import "@fontsource/manrope/600.css";
import "@fontsource/manrope/latin-ext-600.css";

export const X05_TOTAL = 774;
// timings from words.json (faster-whisper on the mastered voice)
export const X05_CFG = {
  logo: 709,
  captions: [
    { text: "Tego miejsca po montażu\njuż nie pomalujesz,", start: 0.25, end: 2.51 },
    { text: "chyba że wszystko rozkręcisz.", start: 2.69, end: 4.15 },
    { text: "Końce belek chowają się\nw łącznikach,", start: 4.70, end: 6.60, top: true },
    { text: "a słup siedzi w stopie.", start: 6.70, end: 7.92, top: true },
    { text: "Pędzlem tam nie dojdziesz.", start: 8.40, end: 9.64, top: true },
    { text: "Dlatego zabezpiecz drewno\njeszcze przed montażem,", start: 10.20, end: 12.62, top: true },
    { text: "ze wszystkich stron.", start: 12.74, end: 13.78, top: true },
    { text: "Najstaranniej końce,", start: 14.75, end: 15.91 },
    { text: "bo chłoną wodę\nszybciej niż boki.", start: 15.91, end: 17.81 },
    { text: "Poczekaj, aż powłoka wyschnie.", start: 18.45, end: 20.13 },
    { text: "Dopiero wtedy skręcaj.", start: 20.75, end: 22.01 },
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

const Caption: React.FC<{ text: string; dur: number; top?: boolean }> = ({ text, dur, top }) => {
  const y0 = top ? 300 : 1258;
  const f = useCurrentFrame();
  const o = Math.min(k(f, [0, 6], [0, 1]), k(f, [dur - 9, dur], [1, 0]));
  return (
    <>
      <div style={{ position: "absolute", left: 60, top: y0 - 58, width: 960, height: 240, opacity: o * 0.95, background: "radial-gradient(ellipse 50% 50% at 50% 50%, rgba(11,12,13,.56), rgba(11,12,13,0) 100%)" }} />
      <div style={{ position: "absolute", top: y0, left: 100, width: 880, textAlign: "center", fontFamily: FONT, fontWeight: 600, fontSize: 44, lineHeight: 1.25,
        color: "white", whiteSpace: "pre-line", letterSpacing: "-0.01em", textShadow: "0 2px 18px rgba(0,0,0,.72), 0 0 3px rgba(0,0,0,.55), 0 1px 1px rgba(0,0,0,.35)", opacity: o,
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

export const X05: React.FC = () => {
  const cfg = X05_CFG;
  const caps = cfg.captions as { text: string; start: number; end: number; top?: boolean }[];
  const fr = (s: number) => Math.round(s * 30);
  return (
    <Fonts>
      <AbsoluteFill style={{ background: "#0b0c0d" }}>
        <Video src={staticFile("rvn0005/shot.mp4")} muted style={{ width: 1080, height: 1920 }} />
        {caps.map((c, i) => {
          const a = fr(c.start) - 2; const b = Math.min(fr(c.end) + 8, caps[i + 1] ? fr(caps[i + 1].start) - 2 : cfg.logo - 2);
          return <Sequence key={i} from={a} durationInFrames={b - a} name={`cap${i}`}><Caption text={c.text} dur={b - a} top={c.top} /></Sequence>;
        })}
        <Sequence from={cfg.logo} durationInFrames={X05_TOTAL - cfg.logo} name="logo"><EndLogo /></Sequence>
        <Audio src={staticFile("rvn0005/mix.wav")} />
      </AbsoluteFill>
    </Fonts>
  );
};

export const X05Compositions: React.FC = () => (
  <Composition id="RVN0005" component={X05} durationInFrames={X05_TOTAL} fps={30} width={1080} height={1920} />
);

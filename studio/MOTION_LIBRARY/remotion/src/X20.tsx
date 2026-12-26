// RVN-0020 «Wąski ogród, pełna pergola» — Projects: one farm shot (Blender X20: high along the narrow row-house garden -> corner C1 -> under the pergola to the table),
// voice v3 (VoxCPM2, 2 blocks), captions timed to the voice, end card A over the moving shot, garden ambience + S1.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Composition, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame, delayRender, continueRender } from "remotion";
import { Video, Audio } from "@remotion/media";
import "@fontsource/manrope/600.css";
import "@fontsource/manrope/latin-ext-600.css";

export const X20_TOTAL = 480;
// timings from the envelope of the mastered voice (voice/assemble_voice.py: blocks at 0.30 / 4.50 / 9.60 s; comma pause in v2 6.22-6.46 s)
export const X20_CFG = {
  logo: 420,
  captions: [
    { text: "Ogród za szeregowcem\nbywa wąski jak korytarz.", start: 0.33, end: 2.94 },
    { text: "Belki trzyma Trojak 3D,", start: 4.53, end: 6.22 },
    { text: "a krokwie Mocowanie belek 2.", start: 6.47, end: 8.20, scrim: 0.55 },   // pre-final r1 P1-4: white wall behind
    { text: "Pod pergolą ten kawałek tarasu\nto już kącik na kawę.", start: 9.63, end: 12.46 },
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

const Caption: React.FC<{ text: string; dur: number; top?: number; scrim?: number }> = ({ text, dur, top = 1258, scrim = 0.30 }) => {
  const f = useCurrentFrame();
  const o = Math.min(k(f, [0, 14], [0, 1]), k(f, [dur - 9, dur], [1, 0]));     // QA r1 P2: 14-frame fade-in (brand standard)
  return (
    <>
      <div style={{ position: "absolute", left: 60, top: top - 58, width: 960, height: 240, opacity: o * scrim, background: "radial-gradient(ellipse 50% 50% at 50% 50%, rgba(11,12,13,.56), rgba(11,12,13,0) 100%)" }} />
      <div style={{ position: "absolute", top, left: 100, width: 880, textAlign: "center", fontFamily: FONT, fontWeight: 600, fontSize: 44, lineHeight: 1.25,
        color: "white", whiteSpace: "pre-line", letterSpacing: "-0.01em", textShadow: "0 2px 18px rgba(0,0,0,.72), 0 0 3px rgba(0,0,0,.55), 0 1px 1px rgba(0,0,0,.35)", opacity: o,
        translate: `0px ${k(f, [0, 14], [24, 0])}px`, filter: `blur(${(1 - Math.min(1, k(f, [0, 14], [0, 1]))) * 8}px)` }}>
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

export const X20: React.FC = () => {
  const cfg = X20_CFG;
  const caps = cfg.captions as { text: string; start: number; end: number; top?: number; scrim?: number }[];
  const fr = (s: number) => Math.round(s * 30);
  return (
    <Fonts>
      <AbsoluteFill style={{ background: "#0b0c0d" }}>
        <Video src={staticFile("rvn0020/shot.mp4")} muted style={{ width: 1080, height: 1920 }} />
        {caps.map((c, i) => {
          const a = fr(c.start) - 3; const b = Math.min(fr(c.end) + 8, caps[i + 1] ? fr(caps[i + 1].start) - 3 : cfg.logo - 2);     // 14-frame fade (QA r2: start 3 frames early)
          return <Sequence key={i} from={a} durationInFrames={b - a} name={`cap${i}`}><Caption text={c.text} dur={b - a} top={c.top} scrim={c.scrim} /></Sequence>;
        })}
        <Sequence from={cfg.logo} durationInFrames={X20_TOTAL - cfg.logo} name="logo"><EndLogo /></Sequence>
        <Audio src={staticFile("rvn0020/mix.wav")} />
      </AbsoluteFill>
    </Fonts>
  );
};

export const X20Compositions: React.FC = () => (
  <Composition id="RVN0020" component={X20} durationInFrames={X20_TOTAL} fps={30} width={1080} height={1920} />
);

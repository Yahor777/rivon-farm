// RVN-0065 «Cały rok pod pergolą» — Motion: one farm shot (Blender X65, one camera arc, seasons change on hard cuts at
// f101/f201/f301), four season names (small, top-left safe zone), end card A over the continuing shot, foley_x65.py + S1.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Composition, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame, delayRender, continueRender } from "remotion";
import { Video, Audio } from "@remotion/media";
import "@fontsource/manrope/600.css";
import "@fontsource/manrope/700.css";
import "@fontsource/manrope/latin-ext-600.css";
import "@fontsource/manrope/latin-ext-700.css";

export const X65_TOTAL = 450;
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
  const o = k(f, [0, 14], [0, 1], true);   // QA r1 P2-1: 14-frame reveal (brand standard)
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(11,12,13,0) 40%, rgba(11,12,13,.55) 66%, rgba(11,12,13,.55) 100%)", opacity: o }} />
      <Img src={staticFile("logo_w.png")} style={{ position: "absolute", left: 280, top: 1180, width: 520,   /* pre-final r1 P1-3: above the long post shadow (y 1380-1480 at 1080) */ opacity: o, filter: `blur(${(1 - o) * 12}px)`, scale: k(f, [0, 40], [1.04, 1]) }} />
      <div style={{ position: "absolute", top: 1290, width: 1080, textAlign: "center", fontFamily: FONT, fontWeight: 600, fontSize: 30, letterSpacing: "0.04em", color: "rgba(255,255,255,.78)", opacity: k(f, [10, 24], [0, 1], true) }}>
        Łączniki konstrukcyjne do drewna
      </div>
    </AbsoluteFill>
  );
};

export const X65_CFG = { logo: 405, cuts: [1, 101, 201, 301], names: ["Zima", "Wiosna", "Lato", "Jesień"] };   // S1 at (405+5)/30 = 13.67 s

// season name: appears 4 frames after its cut (8-frame fade), leaves 8 frames before the next cut; the last one before the logo
const Season: React.FC<{ name: string; dur: number }> = ({ name, dur }) => {     // pre-final r1 P1-2: 58 px, soft local scrim, 13-frame reveal with blur
  const f = useCurrentFrame();
  const o = Math.min(k(f, [0, 13], [0, 1], true), k(f, [dur - 10, dur], [1, 0], true));
  return (
    <>
      <div style={{ position: "absolute", left: -40, top: 160, width: 600, height: 270, opacity: o * 0.26,      /* final QA r1 N1: closest-side, the gradient fades to 0 inside its box (no hard edges) */
                    background: "radial-gradient(closest-side at 40% 50%, rgba(11,12,13,1) 0%, rgba(11,12,13,.5) 45%, rgba(11,12,13,0) 100%)" }} />
      <div style={{ position: "absolute", left: 84, top: 256, fontFamily: FONT, fontWeight: 600, fontSize: 58, letterSpacing: "0.02em", color: "#fff",
                    textShadow: SHADOW, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>{name}</div>
    </>
  );
};

export const X65: React.FC = () => {
  const c = X65_CFG;
  return (
    <Fonts>
      <AbsoluteFill style={{ background: "#0b0c0d" }}>
        <Video src={staticFile("rvn0065/shot.mp4")} muted style={{ width: 1080, height: 1920 }} />
        {c.cuts.map((cf, i) => {
          const from = cf - 1 + 4; const end = i < 3 ? c.cuts[i + 1] - 1 - 8 : 382;
          return <Sequence key={i} from={from} durationInFrames={end - from} name={c.names[i]}><Season name={c.names[i]} dur={end - from} /></Sequence>;
        })}
        <Sequence from={c.logo} durationInFrames={X65_TOTAL - c.logo} name="logo"><EndLogo /></Sequence>
        <Audio src={staticFile("rvn0065/mix.wav")} />
      </AbsoluteFill>
    </Fonts>
  );
};

export const X65Compositions: React.FC = () => (
  <Composition id="RVN0065" component={X65} durationInFrames={X65_TOTAL} fps={30} width={1080} height={1920} />
);

// RVN-0013 «Gdzie są łączniki w gotowej pergoli?» — one continuous shot (Blender X13), hook question, three labels pinned
// to 3D anchors (brand §5: dot -> vertical leader -> horizontal leader -> label), the three names, end card A over the shot.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Composition, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame, delayRender, continueRender } from "remotion";
import { Video, Audio } from "@remotion/media";
import "@fontsource/manrope/600.css";
import "@fontsource/manrope/700.css";
import "@fontsource/manrope/latin-ext-600.css";
import "@fontsource/manrope/latin-ext-700.css";
import tags from "../public/rvn0013/tags.json";

const FPS = 30;
export const X13_TOTAL = 495;
const EASE = Easing.bezier(0.2, 0.7, 0.1, 1);
const FADE = Easing.bezier(0.45, 0, 0.2, 1);
const CL = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const k = (f: number, i: number[], o: number[], fade = false) => interpolate(f, i, o, { ...CL, easing: fade ? FADE : EASE });
const FONT = "Manrope, sans-serif";
const T = tags as unknown as Record<string, [number, number, number][]>;

const Fonts: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [h] = useState(() => delayRender("manrope"));
  useEffect(() => {
    Promise.all([document.fonts.load("600 40px Manrope", "Łączniki"), document.fonts.load("700 40px Manrope", "Łączniki")]).then(() => continueRender(h));
  }, [h]);
  return <>{children}</>;
};


const SHADOW = "0 1px 2px rgba(0,0,0,.55), 0 2px 10px rgba(0,0,0,.5), 0 0 24px rgba(0,0,0,.25)"; // glyph-tight (brand §2), no scrim

// Hook: question over the (darkened) sky, readable on frame 0 (motion is already on in the shot)
const Hook: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const o = Math.min(k(f, [0, 6], [0.65, 1], true), k(f, [dur - 10, dur], [1, 0], true));
  return (
    <div style={{ position: "absolute", top: 300, left: 100, width: 860, opacity: o, translate: `0px ${k(f, [0, 14], [10, 0])}px` }}>
      <div style={{ fontFamily: FONT, fontWeight: 700, fontSize: 108, lineHeight: 1.0, letterSpacing: "-0.035em", color: "white", textShadow: SHADOW }}>
        Gdzie tu są
        <br />
        łączniki?
      </div>
    </div>
  );
};

// brand §5 annotation: dot on the projected 3D point -> vertical leader to lineY -> horizontal leader to the label column
// (x = LX); the label block stays put (no sliding text), only the leader follows the part.
const LX = 120;
const Tag: React.FC<{ id: string; name: string; desc: string; at: number; dur: number; lineY: number; below?: boolean }> = ({ id, name, desc, at, dur, lineY, below = false }) => {
  const f = useCurrentFrame();
  const tr = T[id];
  const [x, y] = tr[Math.min(tr.length - 1, at + f)];
  const o = Math.min(k(f, [0, 12], [0, 1], true), k(f, [dur - 10, dur], [1, 0], true));
  const up = lineY < y;
  const V = Math.abs(y - lineY);
  const vy = k(f, [3, 13], [0, 1]);
  const hx = k(f, [11, 19], [0, 1]);
  const to = k(f, [14, 26], [0, 1], true);
  const line = { background: "rgba(255,255,255,.92)", boxShadow: "0 0 3px rgba(0,0,0,.45)" };
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, opacity: o }}>
      <div style={{ position: "absolute", left: x - 5, top: y - 5, width: 10, height: 10, borderRadius: 5, background: "white", boxShadow: "0 0 0 1px rgba(11,12,13,.3), 0 1px 6px rgba(0,0,0,.35)", scale: `${k(f, [0, 8], [0.4, 1])}` }} />
      <div style={{ position: "absolute", left: x - 1, top: up ? lineY : y + 6, width: 2, height: Math.max(0, V - 6), ...line, scale: `1 ${vy}`, transformOrigin: up ? "bottom" : "top" }} />
      <div style={{ position: "absolute", left: Math.min(LX, x), top: lineY - 1, width: Math.abs(x - LX), height: 2, ...line, scale: `${hx} 1`, transformOrigin: x > LX ? "right" : "left" }} />
      <div style={{ position: "absolute", left: LX, ...(below ? { top: lineY + 14 } : { top: lineY - 128 }), opacity: to, translate: `0px ${(1 - to) * (below ? -8 : 8)}px` }}>
        <div style={{ fontFamily: FONT, fontWeight: 700, fontSize: 52, lineHeight: 1.1, letterSpacing: "-0.02em", color: "white", whiteSpace: "nowrap", textShadow: SHADOW }}>{name}</div>
        <div style={{ marginTop: 6, fontFamily: FONT, fontWeight: 600, fontSize: 34, lineHeight: 1.2, color: "rgba(255,255,255,.92)", whiteSpace: "nowrap", textShadow: SHADOW }}>{desc}</div>
      </div>
    </div>
  );
};

const Names: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const o = Math.min(k(f, [0, 10], [0, 1], true), k(f, [dur - 8, dur], [1, 0], true));
  const lines = ["Stopa", "Trojak 3D", "Mocowanie belek 2"];
  return (
    <div style={{ position: "absolute", top: 270, left: 100, width: 860 }}>
      {lines.map((t, i) => {
        const oi = Math.min(o, k(f, [i * 3, i * 3 + 10], [0, 1], true));
        return (
          <div key={t} style={{ fontFamily: FONT, fontWeight: 700, fontSize: 72, lineHeight: 1.03, letterSpacing: "-0.03em", color: "white", opacity: oi, translate: `0px ${k(f, [i * 3, i * 3 + 14], [16, 0])}px`, textShadow: SHADOW }}>
            {t}
          </div>
        );
      })}
    </div>
  );
};

const EndLogo: React.FC = () => {
  const f = useCurrentFrame();
  const o = k(f, [0, 14], [0, 1], true);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(11,12,13,0) 55%, rgba(11,12,13,.40) 78%, rgba(11,12,13,.40) 100%)", opacity: o }} />
      <Img src={staticFile("logo_w.png")} style={{ position: "absolute", left: 280, top: 1330, width: 520, opacity: o, filter: `blur(${(1 - o) * 12}px)`, scale: k(f, [0, 40], [1.04, 1]) }} />
      <div style={{ position: "absolute", top: 1440, width: 1080, textAlign: "center", fontFamily: FONT, fontWeight: 600, fontSize: 30, letterSpacing: "0.04em", color: "rgba(255,255,255,.72)", opacity: k(f, [10, 24], [0, 1], true) }}>
        Łączniki konstrukcyjne do drewna
      </div>
    </AbsoluteFill>
  );
};

export type X13Cfg = {
  hook: [number, number];
  tags: { id: string; name: string; desc: string; from: number; to: number; lineY: number; below?: boolean }[];
  names: [number, number];
  logo: number;
};
export const X13_CFG: X13Cfg = {
  hook: [0, 66],
  tags: [
    { id: "stopa", name: "Stopa", desc: "Podstawa słupa", from: 86, to: 142, lineY: 820 },
    { id: "trojak", name: "Trojak 3D", desc: "Słup i dwie belki w narożniku", from: 204, to: 258, lineY: 560 },
    { id: "mocow", name: "Mocowanie belek 2", desc: "Krokiew do belki, od wewnątrz", from: 298, to: 352, lineY: 1150, below: true },
  ],
  names: [372, 446],
  logo: 446,
};

export const X13: React.FC<{ still: boolean }> = ({ still }) => {
  const c = X13_CFG;
  return (
    <Fonts>
      <AbsoluteFill style={{ background: "#0b0c0d" }}>
        {still ? <Img src={staticFile("rvn0013/board.jpg")} style={{ width: 1080, height: 1920 }} /> : <Video src={staticFile("rvn0013/shot.mp4")} muted style={{ width: 1080, height: 1920 }} />}
        <Sequence from={c.hook[0]} durationInFrames={c.hook[1] - c.hook[0]} name="hook"><Hook dur={c.hook[1] - c.hook[0]} /></Sequence>
        {c.tags.map((t) => (
          <Sequence key={t.id} from={t.from} durationInFrames={t.to - t.from} name={t.name}>
            <Tag id={t.id} name={t.name} desc={t.desc} at={t.from} dur={t.to - t.from} lineY={t.lineY} below={t.below} />
          </Sequence>
        ))}
        <Sequence from={c.names[0]} durationInFrames={c.names[1] - c.names[0]} name="names"><Names dur={c.names[1] - c.names[0]} /></Sequence>
        <Sequence from={c.logo} durationInFrames={X13_TOTAL - c.logo} name="logo"><EndLogo /></Sequence>
        {!still && <Audio src={staticFile("rvn0013/mix.wav")} />}
      </AbsoluteFill>
    </Fonts>
  );
};

export const X13Compositions: React.FC = () => (
  <>
    <Composition id="RVN0013" component={X13} durationInFrames={X13_TOTAL} fps={FPS} width={1080} height={1920} defaultProps={{ still: false }} />
    <Composition id="RVN0013board" component={X13} durationInFrames={X13_TOTAL} fps={FPS} width={1080} height={1920} defaultProps={{ still: true }} />
  </>
);

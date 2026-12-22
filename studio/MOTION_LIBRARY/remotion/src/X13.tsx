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
const WOOD2 = "#DCB27D";
const T = tags as unknown as Record<string, [number, number, number][]>;

const Fonts: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [h] = useState(() => delayRender("manrope"));
  useEffect(() => {
    Promise.all([document.fonts.load("600 40px Manrope", "Łączniki"), document.fonts.load("700 40px Manrope", "Łączniki")]).then(() => continueRender(h));
  }, [h]);
  return <>{children}</>;
};

const Scrim: React.FC<{ x: number; y: number; w: number; h: number; o: number }> = ({ x, y, w, h, o }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: h, opacity: o, background: "radial-gradient(ellipse 50% 50% at 50% 50%, rgba(11,12,13,.42), rgba(11,12,13,0) 100%)" }} />
);

// Hook: question over the sky, visible from frame 0 (motion is already on in the shot)
const Hook: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const o = Math.min(k(f, [0, 8], [0.0, 1], true), k(f, [dur - 10, dur], [1, 0], true));
  return (
    <>
      <Scrim x={20} y={190} w={1000} h={420} o={o * 0.7} />
      <div style={{ position: "absolute", top: 300, left: 100, width: 860, opacity: o, translate: `0px ${k(f, [0, 14], [20, 0])}px`, filter: `blur(${(1 - Math.min(1, k(f, [0, 8], [0, 1]))) * 8}px)` }}>
        <div style={{ display: "flex", alignItems: "center", gap: 16, fontFamily: FONT, fontWeight: 700, fontSize: 26, letterSpacing: "0.2em", color: "rgba(255,255,255,.92)", textTransform: "uppercase", textShadow: "0 1px 12px rgba(0,0,0,.45)" }}>
          <span style={{ width: 40, height: 2, background: WOOD2 }} />
          Pergola z bliska
        </div>
        <div style={{ marginTop: 16, fontFamily: FONT, fontWeight: 700, fontSize: 104, lineHeight: 1.0, letterSpacing: "-0.035em", color: "white", textShadow: "0 4px 30px rgba(0,0,0,.40)" }}>
          Gdzie tu są
          <br />
          łączniki?
        </div>
      </div>
    </>
  );
};

// brand §5 annotation pinned to a projected 3D point; leader goes up (or down) to lineY, then sideways; label + descriptor
const Tag: React.FC<{ id: string; name: string; desc: string; at: number; dur: number; lineY: number; side: "left" | "right"; H?: number }> = ({ id, name, desc, at, dur, lineY, side, H = 56 }) => {
  const f = useCurrentFrame();
  const tr = T[id];
  const [x, y] = tr[Math.min(tr.length - 1, at + f)];
  const o = Math.min(k(f, [0, 12], [0, 1], true), k(f, [dur - 10, dur], [1, 0], true));
  const up = lineY < y;
  const V = Math.abs(y - lineY);
  const dir = side === "right" ? 1 : -1;
  const ex = x + dir * H;
  const vy = k(f, [3, 13], [0, 1]);
  const hx = k(f, [11, 19], [0, 1]);
  const to = k(f, [14, 26], [0, 1], true);
  const textBox = side === "right" ? { left: ex + 14 } : { right: 1080 - (ex - 14) };
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, opacity: o }}>
      <Scrim x={side === "right" ? ex - 40 : ex - 640} y={lineY - 110} w={680} h={230} o={to * 0.85} />
      <div style={{ position: "absolute", left: x - 5, top: y - 5, width: 10, height: 10, borderRadius: 5, background: "white", boxShadow: "0 0 0 1px rgba(11,12,13,.3), 0 1px 6px rgba(0,0,0,.35)", scale: `${k(f, [0, 8], [0.4, 1])}` }} />
      <div style={{ position: "absolute", left: x - 1, top: up ? lineY : y + 6, width: 2, height: Math.max(0, V - 6), background: "rgba(255,255,255,.9)", boxShadow: "0 0 4px rgba(0,0,0,.35)", scale: `1 ${vy}`, transformOrigin: up ? "bottom" : "top" }} />
      <div style={{ position: "absolute", left: dir > 0 ? x : x - H, top: lineY - 1, width: H, height: 2, background: "rgba(255,255,255,.9)", boxShadow: "0 0 4px rgba(0,0,0,.35)", scale: `${hx} 1`, transformOrigin: dir > 0 ? "left" : "right" }} />
      <div style={{ position: "absolute", top: lineY - 27, ...textBox, opacity: to, textAlign: side === "right" ? "left" : "right", translate: `${(1 - to) * dir * -10}px 0px` }}>
        <div style={{ fontFamily: FONT, fontWeight: 700, fontSize: 46, lineHeight: 1.1, letterSpacing: "-0.02em", color: "white", whiteSpace: "nowrap", textShadow: "0 2px 14px rgba(0,0,0,.7), 0 0 3px rgba(0,0,0,.45)" }}>{name}</div>
        <div style={{ marginTop: 6, fontFamily: FONT, fontWeight: 600, fontSize: 32, lineHeight: 1.2, color: "rgba(255,255,255,.88)", whiteSpace: "nowrap", textShadow: "0 2px 12px rgba(0,0,0,.75), 0 0 3px rgba(0,0,0,.45)" }}>{desc}</div>
      </div>
    </div>
  );
};

const Names: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const o = Math.min(k(f, [0, 14], [0, 1], true), k(f, [dur - 10, dur], [1, 0], true));
  const lines = ["Stopa", "Trojak 3D", "Mocowanie belek 2"];
  return (
    <>
      <Scrim x={0} y={170} w={1080} h={560} o={o * 0.75} />
      <div style={{ position: "absolute", top: 300, left: 100, width: 860 }}>
        {lines.map((t, i) => {
          const oi = Math.min(o, k(f, [i * 6, i * 6 + 16], [0, 1], true));
          return (
            <div key={t} style={{ fontFamily: FONT, fontWeight: 700, fontSize: 84, lineHeight: 1.08, letterSpacing: "-0.03em", color: "white", opacity: oi, translate: `0px ${k(f, [i * 6, i * 6 + 18], [22, 0])}px`, filter: `blur(${(1 - oi) * 8}px)`, textShadow: "0 3px 26px rgba(0,0,0,.42)" }}>
              {t}
            </div>
          );
        })}
      </div>
    </>
  );
};

const EndLogo: React.FC = () => {
  const f = useCurrentFrame();
  const o = k(f, [0, 14], [0, 1], true);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(11,12,13,0) 52%, rgba(11,12,13,.55) 76%, rgba(11,12,13,.55) 100%)", opacity: o }} />
      <Img src={staticFile("logo_w.png")} style={{ position: "absolute", left: 280, top: 1370, width: 520, opacity: o, filter: `blur(${(1 - o) * 12}px)`, scale: k(f, [0, 40], [1.04, 1]) }} />
      <div style={{ position: "absolute", top: 1470, width: 1080, textAlign: "center", fontFamily: FONT, fontWeight: 600, fontSize: 30, letterSpacing: "0.04em", color: "rgba(255,255,255,.72)", opacity: k(f, [10, 24], [0, 1], true) }}>
        Łączniki konstrukcyjne do drewna
      </div>
    </AbsoluteFill>
  );
};

export type X13Cfg = {
  hook: [number, number];
  tags: { id: string; name: string; desc: string; from: number; to: number; lineY: number; side: "left" | "right" }[];
  names: [number, number];
  logo: number;
};
export const X13_CFG: X13Cfg = {
  hook: [0, 66],
  tags: [
    { id: "stopa", name: "Stopa", desc: "Podstawa słupa", from: 90, to: 162, lineY: 760, side: "right" },
    { id: "trojak", name: "Trojak 3D", desc: "Słup i dwie belki w narożniku", from: 196, to: 270, lineY: 560, side: "left" },
    { id: "mocow", name: "Mocowanie belek 2", desc: "Krokiew do belki, od wewnątrz", from: 300, to: 372, lineY: 1180, side: "right" },
  ],
  names: [384, 440],
  logo: 444,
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
            <Tag id={t.id} name={t.name} desc={t.desc} at={t.from} dur={t.to - t.from} lineY={t.lineY} side={t.side} />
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

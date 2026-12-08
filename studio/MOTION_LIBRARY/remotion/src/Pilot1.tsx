// RVN-0001 "3 pytania do sprzedawcy drewna" — edit: shots on voice timing, word-timed captions, sourced labels, end card A over the last shot.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Composition, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame, delayRender, continueRender } from "remotion";
import { Video, Audio } from "@remotion/media";
import "@fontsource/manrope/500.css";
import "@fontsource/manrope/600.css";
import "@fontsource/manrope/700.css";
import "@fontsource/manrope/latin-ext-500.css";
import "@fontsource/manrope/latin-ext-600.css";
import "@fontsource/manrope/latin-ext-700.css";
import timing from "../public/rvn0001/timing.json";
import tagsF from "../public/rvn0001/tags_F.json";

const FPS = 30;
const EASE = Easing.bezier(0.2, 0.7, 0.1, 1);
const CL = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const FADE = Easing.bezier(0.45, 0, 0.2, 1); // opacity in/out: no big one-frame jumps
const isFade = (o: number[]) => o.length === 2 && ((o[0] === 0 && o[1] === 1) || (o[0] === 1 && o[1] === 0));
const k = (f: number, i: number[], o: number[]) => interpolate(f, i, o, { ...CL, easing: isFade(o) ? FADE : EASE });
const WOOD2 = "#DCB27D";
const FONT = "Manrope, sans-serif";

type Cut = { id: string; from: number; to: number };
const cuts = timing.cuts as Record<string, number>;
const END_HOLD = 1.6; // logo over the continuing last shot
export const TOTAL = Math.ceil((timing.voice_end + END_HOLD + 0.3) * FPS);
const order = ["A", "B", "C", "D", "E", "F", "G"];
const SHOTS: Cut[] = order.map((id, i) => ({
  id,
  from: Math.round(cuts[id] * FPS),
  to: i < order.length - 1 ? Math.round(cuts[order[i + 1]] * FPS) : TOTAL,
}));
const XF = 6;
// shot F tag anchors per shot frame (1-based), projected from the Blender camera (tags_F.json)
const TRACK = tagsF as unknown as { press: [number, number][]; dip: [number, number][] };
const SAFE_R = 940; // right safe edge (px)

const Fonts: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [h] = useState(() => delayRender("manrope"));
  useEffect(() => {
    Promise.all([document.fonts.load("600 40px Manrope", "Łączyć"), document.fonts.load("700 40px Manrope", "Łączyć")]).then(() => continueRender(h));
  }, [h]);
  return <>{children}</>;
};

const Shot: React.FC<{ id: string; dur: number; still: boolean }> = ({ id, dur, still }) => {
  const f = useCurrentFrame();
  const o = Math.min(k(f, [0, XF], [0, 1]), 1);
  return (
    <AbsoluteFill style={{ opacity: id === "A" ? 1 : o }}>
      {still ? (
        <Img src={staticFile(`rvn0001/boards/${id}.jpg`)} style={{ width: 1080, height: 1920, objectFit: "cover", scale: interpolate(f, [0, dur], [1.0, 1.04]) }} />
      ) : (
        <Video src={staticFile(`rvn0001/shots/${id}.mp4`)} muted style={{ width: 1080, height: 1920 }} />
      )}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- typography
const Caption: React.FC<{ text: string; dur: number }> = ({ text, dur }) => {
  const f = useCurrentFrame();
  const o = Math.min(k(f, [0, 6], [0, 1]), k(f, [dur - 9, dur], [1, 0]));
  return (
    <>
    <div style={{ position: "absolute", left: 60, top: 1200, width: 960, height: 240, opacity: o * 0.9, background: "radial-gradient(ellipse 50% 50% at 50% 50%, rgba(11,12,13,.42), rgba(11,12,13,0) 100%)" }} />
    <div
      style={{
        position: "absolute", top: 1258, left: 100, width: 880, textAlign: "center", fontFamily: FONT, fontWeight: 600,
        fontSize: 44, lineHeight: 1.25, color: "white", whiteSpace: "pre-line", letterSpacing: "-0.01em",
        textShadow: "0 2px 16px rgba(0,0,0,.55), 0 0 2px rgba(0,0,0,.35)", opacity: o,
        translate: `0px ${k(f, [0, 8], [10, 0])}px`, filter: `blur(${(1 - Math.min(1, k(f, [0, 6], [0, 1]))) * 6}px)`,
      }}
    >
      {text}
    </div>
    </>
  );
};

const Eyebrow: React.FC<{ n: string; label: string; dur: number }> = ({ n, label, dur }) => {
  const f = useCurrentFrame();
  const o = Math.min(k(f, [0, 14], [0, 1]), k(f, [dur - 9, dur], [1, 0]));
  return (
    <div style={{ position: "absolute", top: 300, left: 120, opacity: o, translate: `0px ${k(f, [0, 16], [24, 0])}px`, filter: `blur(${(1 - o) * 8}px)` }}>
      <div style={{ display: "flex", alignItems: "center", gap: 16, fontFamily: FONT, fontWeight: 700, fontSize: 26, letterSpacing: "0.2em", color: "rgba(255,255,255,.9)", textTransform: "uppercase", textShadow: "0 1px 12px rgba(0,0,0,.5)" }}>
        <span style={{ width: 40, height: 2, background: WOOD2, scale: `${k(f, [4, 18], [0, 1])} 1`, transformOrigin: "left" }} />
        {n}
      </div>
      <div style={{ marginTop: 14, fontFamily: FONT, fontWeight: 700, fontSize: 64, lineHeight: 1.05, letterSpacing: "-0.03em", color: "white", textShadow: "0 2px 24px rgba(0,0,0,.45)", maxWidth: 800 }}>
        {label}
      </div>
    </div>
  );
};

const Fact: React.FC<{ text: string; dur: number; top?: number }> = ({ text, dur, top = 470 }) => {
  const f = useCurrentFrame();
  const o = Math.min(k(f, [0, 14], [0, 1]), k(f, [dur - 9, dur], [1, 0]));
  return (
    <div
      style={{
        position: "absolute", top, left: 120, maxWidth: 780, fontFamily: FONT, fontWeight: 700, fontSize: 56, lineHeight: 1.08, letterSpacing: "-0.025em",
        color: "rgba(255,255,255,.92)", opacity: o, translate: `0px ${k(f, [0, 16], [18, 0])}px`, textShadow: "0 2px 18px rgba(0,0,0,.5)",
        borderLeft: `3px solid ${WOOD2}`, paddingLeft: 26, whiteSpace: "pre-line",
      }}
    >
      {text}
    </div>
  );
};

const TopBackdrop: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const o = Math.min(k(f, [0, 12], [0, 1]), k(f, [dur - 10, dur], [1, 0]));
  return <div style={{ position: "absolute", left: 0, top: 120, width: 1080, height: 760, opacity: o, background: "radial-gradient(ellipse 72% 42% at 32% 46%, rgba(11,12,13,.40), rgba(11,12,13,0) 100%)", WebkitMaskImage: "linear-gradient(180deg, transparent 0%, black 22%, black 70%, transparent 100%)", maskImage: "linear-gradient(180deg, transparent 0%, black 22%, black 70%, transparent 100%)" }} />;
};

// brand §5 annotation: 10 px dot on the 3D point -> 2 px leader (vertical up to the label line, then horizontal) -> label Manrope 600 34 px
const TAG_LINE = 734; // y of the horizontal leader; labels sit above the samples on the darker wall/bench edge
const Tag: React.FC<{ text: string; track: [number, number][]; shotStart: number; side: "left" | "right"; dur: number }> = ({ text, track, shotStart, side, dur }) => {
  const f = useCurrentFrame();
  const i = Math.min(track.length - 1, Math.max(0, f + shotStart));
  const [x, y] = track[i];
  const o = Math.min(k(f, [0, 12], [0, 1]), k(f, [dur - 9, dur], [1, 0]));
  const H = 44;
  const V = Math.max(40, y - TAG_LINE);
  const ly = y - V;
  const vy = k(f, [4, 14], [0, 1]);
  const hx = k(f, [12, 20], [0, 1]);
  const dir = side === "right" ? 1 : -1;
  const ex = x + dir * H;
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, opacity: o }}>
      <div style={{ position: "absolute", left: x - 5, top: y - 5, width: 10, height: 10, borderRadius: 5, background: "white", boxShadow: "0 0 0 1px rgba(11,12,13,.3), 0 1px 6px rgba(0,0,0,.35)", scale: `${k(f, [0, 8], [0.4, 1])}` }} />
      <div style={{ position: "absolute", left: x - 1, top: ly, width: 2, height: V - 6, background: "rgba(255,255,255,.9)", boxShadow: "0 0 4px rgba(0,0,0,.35)", scale: `1 ${vy}`, transformOrigin: "bottom" }} />
      <div style={{ position: "absolute", left: dir > 0 ? x : x - H, top: ly, width: H, height: 2, background: "rgba(255,255,255,.9)", boxShadow: "0 0 4px rgba(0,0,0,.35)", scale: `${hx} 1`, transformOrigin: dir > 0 ? "left" : "right" }} />
      <div
        style={{
          position: "absolute", top: ly - 23, fontFamily: FONT, fontWeight: 600, fontSize: 34, lineHeight: 1.3, color: "white", whiteSpace: "nowrap",
          textShadow: "0 2px 14px rgba(0,0,0,.75), 0 0 3px rgba(0,0,0,.5)", opacity: k(f, [16, 26], [0, 1]),
          ...(dir > 0 ? { left: ex + 12 } : { right: 1080 - Math.min(ex - 12, SAFE_R) }),
        }}
      >
        {text}
      </div>
    </div>
  );
};

const Title: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const o = Math.min(k(f, [24, 40], [0, 1]), k(f, [dur - 10, dur], [1, 0]));
  return (
    <div style={{ position: "absolute", top: 330, left: 120, width: 840, opacity: o, translate: `0px ${k(f, [24, 44], [30, 0])}px`, filter: `blur(${(1 - o) * 10}px)` }}>
      <div style={{ fontFamily: FONT, fontWeight: 700, fontSize: 112, lineHeight: 0.98, letterSpacing: "-0.035em", color: "white", textShadow: "0 4px 30px rgba(0,0,0,.45)" }}>
        3 pytania
        <br />
        <span style={{ color: "rgba(255,255,255,.82)", fontSize: 72, letterSpacing: "-0.025em" }}>do sprzedawcy drewna</span>
      </div>
    </div>
  );
};

// small honest marker on exaggerated simulation (twist in C is amplified for readability)
const VizMark: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const o = Math.min(k(f, [0, 12], [0, 1]), k(f, [dur - 9, dur], [1, 0]));
  return (
    <div style={{ position: "absolute", left: 120, top: 548, opacity: o }}>
      <div style={{ position: "absolute", left: -40, top: -30, width: 300, height: 100, background: "radial-gradient(ellipse 50% 50% at 50% 50%, rgba(11,12,13,.55), rgba(11,12,13,0) 100%)" }} />
      <div style={{ position: "relative", fontFamily: FONT, fontWeight: 600, fontSize: 29, letterSpacing: "0.06em", color: "rgba(255,255,255,.92)", textShadow: "0 1px 3px rgba(0,0,0,.55), 0 2px 14px rgba(0,0,0,.6)" }}>wizualizacja</div>
    </div>
  );
};

const EndLogo: React.FC = () => {
  const f = useCurrentFrame();
  const o = k(f, [0, 14], [0, 1]);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(11,12,13,0) 52%, rgba(11,12,13,.55) 76%, rgba(11,12,13,.55) 100%)", opacity: o }} />
      <Img src={staticFile("logo_w.png")} style={{ position: "absolute", left: 280, top: 1370, width: 520, opacity: o, filter: `blur(${(1 - o) * 12}px)`, scale: k(f, [0, 40], [1.04, 1]) }} />
      <div style={{ position: "absolute", top: 1470, width: 1080, textAlign: "center", fontFamily: FONT, fontWeight: 600, fontSize: 30, letterSpacing: "0.04em", color: "rgba(255,255,255,.72)", opacity: k(f, [10, 24], [0, 1]) }}>
        Łączniki konstrukcyjne do drewna
      </div>
    </AbsoluteFill>
  );
};

export const Pilot1: React.FC<{ still: boolean }> = ({ still }) => {
  const s = (id: string) => SHOTS.find((x) => x.id === id)!;
  const sec = (t: number) => Math.round(t * FPS);
  const caps = timing.captions as { text: string; start: number; end: number }[];
  const endAt = sec(timing.voice_end + 0.15);
  return (
    <Fonts>
      <AbsoluteFill style={{ background: "#0b0c0d" }}>
        {SHOTS.map((c) => (
          <Sequence key={c.id} from={Math.max(0, c.from - (c.id === "A" ? 0 : XF))} durationInFrames={c.to - c.from + (c.id === "A" ? 0 : XF)} name={`shot ${c.id}`}>
            <Shot id={c.id} dur={c.to - c.from + XF} still={still} />
          </Sequence>
        ))}
        <Sequence from={s("C").from + 60} durationInFrames={s("D").from - s("C").from - 60} name="wizualizacja"><VizMark dur={s("D").from - s("C").from - 60} /></Sequence>
        <Sequence from={20} durationInFrames={s("B").from - 20} name="title backdrop"><TopBackdrop dur={s("B").from - 20} /></Sequence>
        <Sequence from={0} durationInFrames={s("B").from} name="title"><Title dur={s("B").from} /></Sequence>
        {[
          { n: "Pytanie 1", t: "Wilgotność", fact: "Suszone:\nwilgotność poniżej 20\u00A0%", from: s("B").from, to: s("C").from + sec(2.2) },
          { n: "Pytanie 2", t: "Wymiar", fact: "Po struganiu\nprzekrój mniejszy", from: s("D").from, to: s("E").from - 4 },
          { n: "Pytanie 3", t: "Impregnacja", fact: "Ciśnieniowa wnika głębiej\nniż zanurzeniowa", from: s("F").from, to: s("G").from - sec(0.2) },
        ].map((q) => {
          const swap = q.from + sec(1.6);
          return (
            <React.Fragment key={q.n}>
              <Sequence from={q.from} durationInFrames={q.to - q.from} name={q.n + " backdrop"}>
                <TopBackdrop dur={q.to - q.from} />
              </Sequence>
              <Sequence from={q.from} durationInFrames={swap - q.from + 6} name={q.n}>
                <Eyebrow n={q.n} label={q.t} dur={swap - q.from + 6} />
              </Sequence>
              <Sequence from={swap} durationInFrames={q.to - swap} name={q.n + " fact"}>
                <Fact text={q.fact} dur={q.to - swap} top={330} />
              </Sequence>
            </React.Fragment>
          );
        })}
        {(() => {
          const t0 = s("F").from + sec(1.6) + 10; // after "PYTANIE 3" has left
          const d = s("G").from - t0 - 4;
          const shotStart = t0 - (s("F").from - XF); // shot F frame index (0-based) at tag start
          return (
            <Sequence from={t0} durationInFrames={d} name="tags">
              <Tag text="ciśnieniowa" track={TRACK.press} shotStart={shotStart} side="right" dur={d} />
              <Tag text="zanurzeniowa" track={TRACK.dip} shotStart={shotStart} side="left" dur={d} />
            </Sequence>
          );
        })()}
        {caps.map((c, i) => {
          const from = sec(c.start);
          const next = caps[i + 1] ? sec(caps[i + 1].start) : endAt + 10; // logo sits lower (y 1370+), so the last caption may overlap its fade-in briefly
          const d = Math.max(12, next - from);
          return (
            <Sequence key={i} from={from} durationInFrames={d} name={`cap ${i}`}>
              <Caption text={c.text} dur={d} />
            </Sequence>
          );
        })}
        <Sequence from={endAt} durationInFrames={TOTAL - endAt} name="logo"><EndLogo /></Sequence>
        <Audio src={staticFile("rvn0001/mix.wav")} />
      </AbsoluteFill>
    </Fonts>
  );
};

export const Pilot1Compositions: React.FC = () => (
  <>
    <Composition id="RVN0001" component={Pilot1} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} defaultProps={{ still: false }} />
    <Composition id="RVN0001board" component={Pilot1} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} defaultProps={{ still: true }} />
  </>
);

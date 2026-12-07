import React, { useEffect, useState } from "react";
import {
  AbsoluteFill,
  Composition,
  Easing,
  Img,
  Sequence,
  continueRender,
  delayRender,
  interpolate,
  random,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Video } from "@remotion/media";
import "@fontsource/inter/400.css";
import "@fontsource/inter/500.css";
import "@fontsource/inter/600.css";
import "@fontsource/inter/700.css";
import "@fontsource/inter/800.css";
import "@fontsource/inter/latin-ext-400.css";
import "@fontsource/inter/latin-ext-500.css";
import "@fontsource/inter/latin-ext-600.css";
import "@fontsource/inter/latin-ext-700.css";
import "@fontsource/inter/latin-ext-800.css";
import "@fontsource/oswald/700.css";
import "@fontsource/oswald/latin-ext-700.css";

// ------------------------------------------------------------------ timing
export const SCENES = {
  hero: [0, 90],
  profile: [90, 90],
  chat: [180, 105],
  list: [285, 105],
  weekend: [390, 90],
  bez: [480, 75],
  end: [555, 80],
} as const;
export const TOTAL = 635;

const AMBER = "#F2A044";
const GOLD = "#DEB268";
const INTER = "Inter, sans-serif";
const OSWALD = "Oswald, sans-serif";
const CL = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const OUT = Easing.bezier(0.16, 1, 0.3, 1);
const INOUT = Easing.bezier(0.65, 0, 0.35, 1);

const k = (f: number, i: number[], o: number[], e = OUT) =>
  interpolate(f, i, o, { ...CL, easing: e });

// ------------------------------------------------------------------ shared pieces
const Backdrop: React.FC<{ tint?: string }> = ({ tint = "#3b2414" }) => {
  const f = useCurrentFrame();
  const bx = 50 + Math.sin(f / 47) * 14;
  const by = 40 + Math.cos(f / 61) * 8;
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(1300px 1000px at ${bx}% ${by}%, ${tint} 0%, #170e08 50%, #090605 100%)`,
      }}
    >
      <div
        style={{
          position: "absolute",
          width: 900,
          height: 900,
          borderRadius: 450,
          left: 600 + Math.sin(f / 33) * 120,
          top: 1250 + Math.cos(f / 40) * 90,
          background: "radial-gradient(circle, rgba(242,140,50,0.28), rgba(242,140,50,0) 65%)",
          filter: "blur(40px)",
        }}
      />
      <div
        style={{
          position: "absolute",
          width: 700,
          height: 700,
          borderRadius: 350,
          left: -260 + Math.cos(f / 52) * 80,
          top: 120 + Math.sin(f / 38) * 70,
          background: "radial-gradient(circle, rgba(255,190,120,0.16), rgba(255,190,120,0) 65%)",
          filter: "blur(30px)",
        }}
      />
    </AbsoluteFill>
  );
};

const Grain: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <svg width={1080} height={1920} style={{ position: "absolute", opacity: 0.11, mixBlendMode: "overlay" }}>
        <filter id={`g${f % 6}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={f % 6} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#g${f % 6})`} />
      </svg>
      <AbsoluteFill
        style={{
          background: "radial-gradient(ellipse 85% 70% at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)",
        }}
      />
    </AbsoluteFill>
  );
};

const Sub: React.FC<{ items: [number, number, string][]; y?: number }> = ({ items, y = 1470 }) => {
  const f = useCurrentFrame();
  return (
    <>
      {items.map(([a, b, t]) => {
        if (f < a - 1 || f > b + 1) return null;
        const o = Math.min(k(f, [a, a + 5], [0, 1]), k(f, [b - 5, b], [1, 0]));
        return (
          <div
            key={t}
            style={{
              position: "absolute",
              top: y,
              width: 1080,
              textAlign: "center",
              fontFamily: INTER,
              fontWeight: 600,
              fontSize: 40,
              color: "white",
              opacity: o,
              translate: `0px ${k(f, [a, a + 8], [14, 0])}px`,
              filter: `blur(${(1 - o) * 6}px)`,
              textShadow: "0 2px 18px rgba(0,0,0,0.7)",
              letterSpacing: -0.2,
            }}
          >
            {t}
          </div>
        );
      })}
    </>
  );
};

// enter/exit "lens" transition shared by scenes
const Lens: React.FC<{ dur: number; children: React.ReactNode; inF?: number; outF?: number; zoomOut?: number }> = ({
  dur,
  children,
  inF = 9,
  outF = 9,
  zoomOut = 1.35,
}) => {
  const f = useCurrentFrame();
  const a = k(f, [0, inF], [1, 0]);
  const b = k(f, [dur - outF, dur], [0, 1], Easing.bezier(0.5, 0, 0.9, 0.4));
  return (
    <AbsoluteFill
      style={{
        scale: 1 + a * -0.12 + b * (zoomOut - 1),
        filter: `blur(${a * 26 + b * 30}px)`,
        opacity: Math.min(k(f, [0, inF * 0.6], [0, 1]), 1 - b * 0.9),
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

const Glass: React.FC<{ style?: React.CSSProperties; children?: React.ReactNode; r?: number }> = ({
  style,
  children,
  r = 52,
}) => (
  <div
    style={{
      borderRadius: r,
      background: "linear-gradient(160deg, rgba(255,255,255,0.13), rgba(255,255,255,0.04) 55%, rgba(255,255,255,0.07))",
      border: "1.5px solid rgba(255,255,255,0.16)",
      boxShadow:
        "0 40px 90px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,255,255,0.22), inset 0 -30px 60px rgba(0,0,0,0.18)",
      backdropFilter: "blur(18px)",
      ...style,
    }}
  >
    {children}
  </div>
);

// ------------------------------------------------------------------ 1. hero connector
const Hero: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dur = SCENES.hero[1];
  const n = Math.min(120, 36 + Math.floor(f * 0.95));
  const tag = spring({ frame: f - 22, fps, config: { damping: 11, stiffness: 140 } });
  const out = k(f, [dur - 12, dur], [0, 1], Easing.bezier(0.6, 0, 0.9, 0.5));
  return (
    <AbsoluteFill>
      <Backdrop tint="#4a2c16" />
      <div
        style={{
          position: "absolute",
          top: 560,
          width: 1080,
          textAlign: "center",
          fontFamily: OSWALD,
          fontWeight: 700,
          fontSize: 380,
          letterSpacing: 30,
          color: "transparent",
          WebkitTextStroke: "2px rgba(255,200,140,0.20)",
          scale: k(f, [0, dur], [0.92, 1.08], Easing.linear),
          opacity: k(f, [4, 26], [0, 1]),
          filter: "blur(1.5px)",
        }}
      >
        RIVON
      </div>
      <div
        style={{
          position: "absolute",
          left: 90,
          top: 300,
          width: 900,
          height: 900,
          borderRadius: 450,
          background: "radial-gradient(circle, rgba(250,160,70,0.45), rgba(250,160,70,0) 62%)",
          opacity: k(f, [0, 20], [0, 1]) * (0.85 + 0.15 * Math.sin(f / 7)),
        }}
      />
      <Img
        src={staticFile(`trojak/f_${String(n).padStart(4, "0")}.png`)}
        style={{
          position: "absolute",
          left: -10,
          top: 230 + Math.sin(f / 14) * 10,
          width: 1100,
          height: 1100,
          scale: k(f, [0, 26], [0.5, 1]) * (1 + out * 1.6),
          filter: `blur(${k(f, [0, 18], [36, 0]) + out * 24}px) drop-shadow(0 40px 60px rgba(0,0,0,0.6))`,
          opacity: k(f, [0, 8], [0, 1]) * (1 - out),
        }}
      />
      {/* sticker */}
      <div
        style={{
          position: "absolute",
          left: 610,
          top: 380,
          padding: "20px 38px",
          borderRadius: 26,
          background: "linear-gradient(180deg,#fff,#efe7de)",
          color: "#1b120b",
          fontFamily: INTER,
          fontWeight: 800,
          fontSize: 66,
          letterSpacing: -1.5,
          rotate: `${-9 + (1 - tag) * -25}deg`,
          scale: Math.max(0, tag) * (1 - out * 0.5),
          opacity: 1 - out,
          boxShadow: "0 18px 40px rgba(0,0,0,0.45)",
        }}
      >
        Cześć!
      </div>
      <Sub
        items={[
          [8, 46, "Cześć."],
          [46, 86, "To jest RIVON."],
        ]}
      />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ 2. profile card + crack
const crackLines = (() => {
  const lines: string[] = [];
  const cx = 610;
  const cy = 790;
  for (let i = 0; i < 17; i++) {
    let ang = (i / 17) * Math.PI * 2 + random(`a${i}`) * 0.35;
    let x = cx;
    let y = cy;
    let d = `M${cx} ${cy}`;
    const len = 380 + random(`l${i}`) * 900;
    let s = 0;
    while (s < len) {
      const step = 40 + random(`s${i}${s}`) * 90;
      ang += (random(`j${i}${s}`) - 0.5) * 0.5;
      x += Math.cos(ang) * step;
      y += Math.sin(ang) * step;
      d += ` L${x.toFixed(1)} ${y.toFixed(1)}`;
      s += step;
    }
    lines.push(d);
  }
  for (let r = 0; r < 3; r++) {
    const rad = 90 + r * 120;
    let d = "";
    for (let a = 0; a <= 26; a++) {
      const t = (a / 26) * Math.PI * 2;
      const rr = rad + (random(`r${r}${a}`) - 0.5) * 40;
      d += `${a === 0 ? "M" : "L"}${(cx + Math.cos(t) * rr).toFixed(1)} ${(cy + Math.sin(t) * rr).toFixed(1)} `;
    }
    lines.push(d);
  }
  return lines;
})();

const Crack: React.FC<{ at: number }> = ({ at }) => {
  const f = useCurrentFrame() - at;
  if (f < 0) return null;
  const draw = k(f, [0, 5], [0, 1]);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill
        style={{
          background: "radial-gradient(circle at 56% 41%, rgba(255,240,220,0.9), rgba(255,180,100,0) 40%)",
          opacity: k(f, [0, 2, 7], [0, 1, 0]),
        }}
      />
      <svg width={1080} height={1920} style={{ position: "absolute", filter: "drop-shadow(0 0 6px rgba(255,255,255,0.8))" }}>
        {crackLines.map((d, i) => (
          <path
            key={i}
            d={d}
            fill="none"
            stroke="rgba(255,255,255,0.92)"
            strokeWidth={i >= 17 ? 1.6 : 2.6 - (i % 3) * 0.6}
            pathLength={1}
            strokeDasharray={1}
            strokeDashoffset={1 - draw}
          />
        ))}
      </svg>
    </AbsoluteFill>
  );
};

const Profile: React.FC = () => {
  const f = useCurrentFrame();
  const dur = SCENES.profile[1];
  const name = "RIVON, 2026";
  const chars = Math.floor(k(f, [12, 32], [0, name.length], Easing.linear));
  const caret = f > 10 && f < 50 && Math.floor(f / 6) % 2 === 0;
  const crackAt = 70;
  const shake = f > crackAt && f < crackAt + 8 ? (random(`sh${f}`) - 0.5) * 18 : 0;
  const breakOut = k(f, [dur - 7, dur], [0, 1], Easing.in(Easing.cubic));
  return (
    <AbsoluteFill style={{ translate: `${shake}px ${shake * 0.6}px` }}>
      <Backdrop tint="#3d2413" />
      <Lens dur={dur} inF={10} outF={1}>
        <Img
          src={staticFile("logo_w.png")}
          style={{
            position: "absolute",
            left: 60 + k(f, [0, dur], [40, -40], Easing.linear),
            top: 430,
            width: 960,
            opacity: 0.22,
            filter: "blur(9px)",
            rotate: "-6deg",
          }}
        />
        <AbsoluteFill style={{ perspective: 1700 }}>
          <div
            style={{
              position: "absolute",
              left: 90,
              top: 690,
              width: 900,
              transformStyle: "preserve-3d",
              rotate: `x ${k(f, [0, 30], [26, 9]) - f * 0.03}deg`,
              transform: `rotateY(${k(f, [0, 32], [-48, -12]) + f * 0.06}deg) translateZ(${k(f, [0, 30], [-700, 0])}px)`,
            }}
          >
            <Glass style={{ height: 260, display: "flex", alignItems: "center", padding: "0 34px", gap: 34 }}>
              <div
                style={{
                  width: 192,
                  height: 192,
                  borderRadius: 44,
                  background: "linear-gradient(140deg,#F7A84A,#C8602A)",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  boxShadow: "inset 0 2px 0 rgba(255,255,255,0.35), 0 12px 30px rgba(220,110,40,0.45)",
                  flexShrink: 0,
                }}
              >
                <Img src={staticFile("icon_w.png")} style={{ width: 118 }} />
              </div>
              <div style={{ fontFamily: INTER, color: "white" }}>
                <div style={{ fontSize: 64, fontWeight: 600, letterSpacing: -1.5, height: 76 }}>
                  {name.slice(0, chars)}
                  <span style={{ opacity: caret ? 1 : 0, color: AMBER }}>|</span>
                </div>
                <div
                  style={{
                    fontSize: 34,
                    color: "rgba(255,255,255,0.62)",
                    marginTop: 6,
                    opacity: k(f, [34, 42], [0, 1]),
                    translate: `${k(f, [34, 44], [-20, 0])}px 0px`,
                  }}
                >
                  Łączniki do pergoli
                </div>
                <div
                  style={{
                    fontSize: 26,
                    color: "rgba(255,255,255,0.55)",
                    marginTop: 18,
                    opacity: k(f, [44, 52], [0, 1]),
                    display: "flex",
                    alignItems: "center",
                    gap: 12,
                  }}
                >
                  <span
                    style={{
                      width: 14,
                      height: 14,
                      borderRadius: 7,
                      background: AMBER,
                      boxShadow: `0 0 ${10 + 6 * Math.sin(f / 4)}px ${AMBER}`,
                    }}
                  />
                  Online
                </div>
              </div>
            </Glass>
          </div>
        </AbsoluteFill>
        <Sub
          items={[
            [4, 52, "Robimy łączniki do drewnianych pergoli."],
            [52, 84, "Takie, które robią całą robotę."],
          ]}
        />
        <Crack at={crackAt} />
      </Lens>
      <AbsoluteFill style={{ background: "#fff4e6", opacity: breakOut * 0.8 }} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ 3. chat
const Bubble: React.FC<{
  side: "l" | "r";
  text: string;
  time: string;
  at: number;
  typingFrom?: number;
  top: number;
}> = ({ side, text, time, at, typingFrom, top }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const start = typingFrom ?? at;
  const pop = spring({ frame: f - start, fps, config: { damping: 13, stiffness: 170 } });
  const typing = typingFrom !== undefined && f < at;
  const reveal = k(f, [at, at + 10], [0, 1]);
  if (f < start) return null;
  const isL = side === "l";
  return (
    <div
      style={{
        position: "absolute",
        top,
        left: isL ? 70 : undefined,
        right: isL ? undefined : 70,
        display: "flex",
        alignItems: "flex-end",
        gap: 22,
        flexDirection: isL ? "row" : "row-reverse",
        scale: pop,
        transformOrigin: isL ? "left bottom" : "right bottom",
      }}
    >
      {isL && (
        <div
          style={{
            width: 104,
            height: 104,
            borderRadius: 52,
            background: "linear-gradient(140deg,#F7A84A,#C8602A)",
            color: "#1a0f08",
            fontFamily: INTER,
            fontWeight: 800,
            fontSize: 62,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            boxShadow: "0 10px 30px rgba(230,120,40,0.45)",
            flexShrink: 0,
          }}
        >
          ?
        </div>
      )}
      <div
        style={{
          maxWidth: 690,
          padding: typing ? "34px 40px" : "30px 38px 26px",
          borderRadius: 46,
          borderBottomLeftRadius: isL ? 12 : 46,
          borderBottomRightRadius: isL ? 46 : 12,
          background: isL
            ? "linear-gradient(160deg, rgba(255,255,255,0.16), rgba(255,255,255,0.07))"
            : "linear-gradient(150deg,#F7AE55,#D9762E)",
          border: isL ? "1.5px solid rgba(255,255,255,0.16)" : "none",
          boxShadow: isL ? "0 30px 70px rgba(0,0,0,0.5)" : "0 26px 70px rgba(220,110,40,0.4)",
          color: isL ? "white" : "#1c1009",
          fontFamily: INTER,
          fontWeight: isL ? 500 : 700,
          fontSize: 50,
          lineHeight: 1.2,
          letterSpacing: -0.8,
        }}
      >
        {typing ? (
          <div style={{ display: "flex", gap: 14 }}>
            {[0, 1, 2].map((i) => (
              <div
                key={i}
                style={{
                  width: 22,
                  height: 22,
                  borderRadius: 11,
                  background: "rgba(255,255,255,0.8)",
                  opacity: 0.35 + 0.65 * Math.max(0, Math.sin((f - i * 4) / 3.2)),
                  translate: `0px ${-6 * Math.max(0, Math.sin((f - i * 4) / 3.2))}px`,
                }}
              />
            ))}
          </div>
        ) : (
          <div style={{ opacity: reveal, filter: `blur(${(1 - reveal) * 8}px)` }}>
            {text}
            <span
              style={{
                fontSize: 26,
                fontWeight: 500,
                marginLeft: 18,
                opacity: 0.55,
                letterSpacing: 0,
              }}
            >
              {time}
            </span>
          </div>
        )}
      </div>
    </div>
  );
};

const Chat: React.FC = () => {
  const f = useCurrentFrame();
  const dur = SCENES.chat[1];
  const lift = k(f, [44, 60], [0, -170]) + k(f, [70, 84], [0, -150]);
  return (
    <AbsoluteFill>
      <Backdrop tint="#382214" />
      <Lens dur={dur}>
        <AbsoluteFill style={{ perspective: 1600 }}>
          <AbsoluteFill
            style={{
              transformStyle: "preserve-3d",
              transform: `rotateY(${-11 + f * 0.05}deg) rotateX(${9 - f * 0.03}deg) translateZ(${k(f, [0, 24], [-300, 0])}px) translateY(${lift}px)`,
            }}
          >
            <div style={{ filter: `blur(${k(f, [50, 64], [0, 3])}px)`, opacity: k(f, [70, 90], [1, 0.45]) }}>
              <Bubble side="l" text="Da się postawić pergolę bez spawania?" time="18:42" typingFrom={4} at={24} top={640} />
            </div>
            <Bubble side="r" text="Da się. 3 części i wkrętarka." time="18:43" at={48} top={930} />
            <Bubble side="l" text="Serio? Pokaż." time="18:43" typingFrom={70} at={84} top={1210} />
          </AbsoluteFill>
        </AbsoluteFill>
        <Sub
          items={[
            [6, 46, "Klienci pytają nas o to codziennie."],
            [48, 100, "A odpowiedź jest prosta."],
          ]}
          y={1580}
        />
      </Lens>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ 4. checklist
const Row: React.FC<{ img: string; name: string; desc: string; at: number; i: number }> = ({ img, name, desc, at, i }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const inn = k(f, [6 + i * 6, 20 + i * 6], [0, 1]);
  const chk = spring({ frame: f - at, fps, config: { damping: 12, stiffness: 180 } });
  const draw = k(f, [at + 2, at + 10], [0, 1]);
  return (
    <div
      style={{
        display: "flex",
        alignItems: "center",
        gap: 34,
        padding: "26px 0",
        borderTop: i ? "1.5px solid rgba(255,255,255,0.08)" : "none",
        opacity: inn,
        translate: `0px ${(1 - inn) * 40}px`,
      }}
    >
      <div
        style={{
          width: 176,
          height: 176,
          borderRadius: 36,
          flexShrink: 0,
          background: "radial-gradient(circle at 50% 40%, #4a2e1a, #1a110b 75%)",
          border: "1.5px solid rgba(255,255,255,0.10)",
          overflow: "hidden",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        <Img src={staticFile(img)} style={{ width: 210, scale: 1 + chk * 0.06 }} />
      </div>
      <div style={{ flex: 1, fontFamily: INTER }}>
        <div style={{ fontSize: 50, fontWeight: 700, color: "white", letterSpacing: -1 }}>{name}</div>
        <div style={{ fontSize: 30, color: "rgba(255,255,255,0.55)", marginTop: 8 }}>{desc}</div>
      </div>
      <div
        style={{
          width: 72,
          height: 72,
          borderRadius: 36,
          border: `3px solid ${chk > 0.05 ? AMBER : "rgba(255,255,255,0.35)"}`,
          background: chk > 0.05 ? AMBER : "transparent",
          scale: 1 + Math.sin(Math.min(1, Math.max(0, chk)) * Math.PI) * 0.25,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          boxShadow: chk > 0.05 ? `0 0 30px rgba(242,160,68,0.7)` : "none",
          flexShrink: 0,
        }}
      >
        <svg width={40} height={40} viewBox="0 0 40 40">
          <path
            d="M8 21 L17 30 L33 11"
            fill="none"
            stroke="#1c1009"
            strokeWidth={5.5}
            strokeLinecap="round"
            strokeLinejoin="round"
            pathLength={1}
            strokeDasharray={1}
            strokeDashoffset={1 - draw}
          />
        </svg>
      </div>
    </div>
  );
};

const List: React.FC = () => {
  const f = useCurrentFrame();
  const dur = SCENES.list[1];
  return (
    <AbsoluteFill>
      <Backdrop tint="#3c2514" />
      <Lens dur={dur}>
        <AbsoluteFill style={{ perspective: 1800 }}>
          <div
            style={{
              position: "absolute",
              left: 70,
              top: 380,
              width: 940,
              transform: `rotateX(${k(f, [0, 26], [28, 8]) - f * 0.04}deg) rotateY(${k(f, [0, 26], [16, -4]) - f * 0.05}deg) translateZ(${k(f, [0, 26], [-500, 0])}px)`,
            }}
          >
            <Glass style={{ padding: "48px 50px 30px" }}>
              <div style={{ fontFamily: INTER, display: "flex", alignItems: "baseline", justifyContent: "space-between" }}>
                <div style={{ fontSize: 66, fontWeight: 800, color: "white", letterSpacing: -2 }}>
                  Zestaw <span style={{ color: AMBER }}>RIVON</span>
                </div>
                <div style={{ fontSize: 28, color: "rgba(255,255,255,0.5)" }}>3 elementy</div>
              </div>
              <div style={{ height: 22 }} />
              <Row i={0} img="stopa.png" name="Stopa" desc="słup stoi pewnie na fundamencie" at={26} />
              <Row i={1} img="trojak_thumb.png" name="Trojak 3D" desc="narożnik: słup + dwie belki" at={44} />
              <Row i={2} img="mocow.png" name="Mocowanie belek" desc="krokwie trzymają się belki" at={62} />
            </Glass>
          </div>
        </AbsoluteFill>
        <Sub
          items={[
            [4, 40, "Cały zestaw to trzy elementy."],
            [40, 100, "Stopa. Trojak 3D. Mocowanie belek."],
          ]}
          y={1560}
        />
      </Lens>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ 5. weekend timeline
const Weekend: React.FC = () => {
  const f = useCurrentFrame();
  const dur = SCENES.weekend[1];
  const shift = k(f, [8, 80], [0, -470], INOUT);
  const days = ["CZW", "PT", "SOB", "NIEDZ", "PON", "WT"];
  const label = f < 50 ? "SOB · 9:00" : "NIEDZ · 17:00";
  const flip = k(f, [46, 50, 54], [1, 0.6, 1]);
  return (
    <AbsoluteFill>
      <Backdrop tint="#3e2513" />
      <Lens dur={dur}>
        <div
          style={{
            position: "absolute",
            top: 210,
            width: 1080,
            textAlign: "center",
            fontFamily: INTER,
            fontWeight: 800,
            fontSize: 190,
            letterSpacing: -8,
            color: "white",
            filter: `blur(${k(f, [0, 14], [18, 0])}px)`,
            opacity: k(f, [0, 10], [0, 1]),
            scale: k(f, [0, dur], [0.94, 1.04], Easing.linear),
            textShadow: "0 20px 60px rgba(0,0,0,0.5)",
          }}
        >
          1 weekend
        </div>
        {/* ruler */}
        <div
          style={{
            position: "absolute",
            top: 560,
            left: 0,
            width: 1080,
            height: 140,
            maskImage: "linear-gradient(90deg, transparent, black 22%, black 78%, transparent)",
            WebkitMaskImage: "linear-gradient(90deg, transparent, black 22%, black 78%, transparent)",
          }}
        >
          <div style={{ position: "absolute", left: 540 - 2 * 470 + shift + 40, top: 0, width: 470 * 6, height: 140 }}>
            {Array.from({ length: 6 * 10 }).map((_, i) => (
              <div
                key={i}
                style={{
                  position: "absolute",
                  left: i * 47,
                  top: i % 10 === 0 ? 12 : 30,
                  width: 3,
                  height: i % 10 === 0 ? 50 : 22,
                  background: i % 10 === 0 ? "rgba(255,255,255,0.75)" : "rgba(255,255,255,0.28)",
                  borderRadius: 2,
                }}
              />
            ))}
            {days.map((d, i) => (
              <div
                key={d}
                style={{
                  position: "absolute",
                  left: i * 470 - 100,
                  width: 200,
                  textAlign: "center",
                  top: 78,
                  fontFamily: INTER,
                  fontWeight: 600,
                  fontSize: 36,
                  color: d === "SOB" || d === "NIEDZ" ? "white" : "rgba(255,255,255,0.4)",
                }}
              >
                {d}
              </div>
            ))}
          </div>
        </div>
        {/* video card */}
        <AbsoluteFill style={{ perspective: 1700 }}>
          <div
            style={{
              position: "absolute",
              left: 200,
              top: 770,
              width: 680,
              height: 1000,
              borderRadius: 44,
              overflow: "hidden",
              border: "2px solid rgba(255,255,255,0.18)",
              boxShadow: "0 50px 100px rgba(0,0,0,0.6)",
              transform: `rotateY(${k(f, [0, 24], [-30, -10]) + f * 0.08}deg) rotateX(${k(f, [0, 24], [20, 6])}deg) translateZ(${k(f, [0, 24], [-400, 0])}px)`,
            }}
          >
            <Video src={staticFile("clips/timelapse.mp4")} muted style={{ width: 680, height: 1209, marginTop: -100 }} />
            <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.25), rgba(0,0,0,0) 30%, rgba(0,0,0,0) 70%, rgba(0,0,0,0.45))" }} />
          </div>
        </AbsoluteFill>
        {/* playhead */}
        <div
          style={{
            position: "absolute",
            left: 537,
            top: 548,
            width: 6,
            height: k(f, [6, 24], [0, 980]),
            background: `linear-gradient(180deg, ${AMBER}, rgba(242,160,68,0))`,
            boxShadow: `0 0 20px ${AMBER}`,
            borderRadius: 3,
          }}
        />
        <div
          style={{
            position: "absolute",
            top: 480,
            left: 0,
            width: 1080,
            display: "flex",
            justifyContent: "center",
            scale: k(f, [4, 16], [0.4, 1]) * flip,
            opacity: k(f, [4, 12], [0, 1]),
          }}
        >
          <div
            style={{
              padding: "16px 34px",
              borderRadius: 18,
              background: "linear-gradient(180deg,#F7AE55,#E0812F)",
              color: "#1c1009",
              fontFamily: INTER,
              fontWeight: 800,
              fontSize: 38,
              boxShadow: "0 0 40px rgba(242,160,68,0.6)",
            }}
          >
            {label}
          </div>
        </div>
        <Sub
          items={[
            [6, 48, "Montaż w jeden weekend."],
            [48, 86, "Sam. Bez ekipy."],
          ]}
          y={1810}
        />
      </Lens>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ 6. BEZ SPAWANIA
const Word: React.FC<{ text: string; at: number; size: number; top: number; grad?: boolean }> = ({
  text,
  at,
  size,
  top,
  grad,
}) => {
  const f = useCurrentFrame();
  return (
    <div
      style={{
        position: "absolute",
        top,
        width: 1080,
        display: "flex",
        justifyContent: "center",
        fontFamily: OSWALD,
        fontWeight: 700,
        fontSize: size,
        lineHeight: 1,
        letterSpacing: 2,
      }}
    >
      {text.split("").map((c, i) => {
        const p = k(f, [at + i * 2, at + i * 2 + 12], [0, 1]);
        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              translate: `0px ${(1 - p) * 160}px`,
              opacity: p,
              filter: `blur(${(1 - p) * 14}px)`,
              color: grad ? "transparent" : "white",
              backgroundImage: grad ? "linear-gradient(180deg,#FFD9A0,#F2A044 55%,#C8602A)" : undefined,
              WebkitBackgroundClip: grad ? "text" : undefined,
              backgroundClip: grad ? "text" : undefined,
              textShadow: grad ? undefined : "0 18px 50px rgba(0,0,0,0.5)",
            }}
          >
            {c}
          </span>
        );
      })}
    </div>
  );
};

const Bez: React.FC = () => {
  const f = useCurrentFrame();
  const dur = SCENES.bez[1];
  return (
    <AbsoluteFill>
      <Lens dur={dur} zoomOut={1.25}>
        <AbsoluteFill
          style={{
            filter: `blur(${k(f, [0, 30], [26, 7])}px) brightness(${k(f, [0, 30], [0.4, 0.62])}) saturate(1.1)`,
            scale: k(f, [0, dur], [1.15, 1.05], Easing.linear),
          }}
        >
          <Video src={staticFile("clips/hero2.mp4")} muted style={{ width: 1080, height: 1920 }} />
        </AbsoluteFill>
        <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(40,20,8,0.1), rgba(10,6,4,0.75))" }} />
        <AbsoluteFill style={{ scale: k(f, [0, dur], [1, 1.07], Easing.linear) }}>
          <Word text="BEZ" at={4} size={330} top={560} />
          <Word text="SPAWANIA" at={12} size={212} top={905} grad />
        </AbsoluteFill>
        <Sub items={[[10, 72, "Tylko drewno, wkręty i RIVON."]]} y={1300} />
      </Lens>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ 7. end card
const End: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const icon = spring({ frame: f - 4, fps, config: { damping: 14, stiffness: 120 } });
  const wipe = k(f, [12, 32], [0, 100], INOUT);
  const btn = spring({ frame: f - 34, fps, config: { damping: 12, stiffness: 150 } });
  const shine = k(f, [44, 64], [-40, 140], Easing.linear);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ filter: "blur(22px) brightness(0.42)", scale: 1.12 }}>
        <Video src={staticFile("clips/dining.mp4")} muted style={{ width: 1080, height: 1920 }} />
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          background: "radial-gradient(ellipse at 50% 42%, rgba(60,34,16,0.35), rgba(8,5,3,0.8))",
          opacity: k(f, [0, 10], [0, 1]),
        }}
      />
      <Lens dur={200} inF={8}>
        <div
          style={{
            position: "absolute",
            left: 340,
            top: 440,
            width: 400,
            height: 400,
            borderRadius: 200,
            background: "radial-gradient(circle, rgba(242,160,68,0.45), rgba(242,160,68,0) 65%)",
            opacity: icon,
          }}
        />
        <Img
          src={staticFile("icon_w.png")}
          style={{ position: "absolute", left: 540 - 105, top: 530, width: 210, scale: icon, opacity: Math.min(1, icon * 1.5) }}
        />
        <Img
          src={staticFile("logo_w.png")}
          style={{
            position: "absolute",
            left: 160,
            top: 800,
            width: 760,
            clipPath: `inset(0 ${100 - wipe}% 0 0)`,
            filter: `drop-shadow(0 0 ${k(f, [12, 40], [30, 6])}px rgba(255,200,140,0.6))`,
          }}
        />
        <div
          style={{
            position: "absolute",
            top: 950,
            width: 1080,
            textAlign: "center",
            fontFamily: INTER,
            fontSize: 36,
            color: "rgba(255,255,255,0.7)",
            opacity: k(f, [26, 36], [0, 1]),
            translate: `0px ${k(f, [26, 36], [16, 0])}px`,
          }}
        >
          Łączniki do konstrukcji drewnianych
        </div>
        <div style={{ position: "absolute", top: 1090, width: 1080, display: "flex", justifyContent: "center" }}>
          <div
            style={{
              position: "relative",
              overflow: "hidden",
              padding: "30px 64px",
              borderRadius: 60,
              background: `linear-gradient(180deg,#F0CD8E,${GOLD} 50%,#C9944A)`,
              color: "#1c1009",
              fontFamily: INTER,
              fontWeight: 700,
              fontSize: 46,
              scale: Math.max(0, btn),
              boxShadow: "0 20px 60px rgba(222,178,104,0.45)",
            }}
          >
            Zapytaj o zestaw
            <div
              style={{
                position: "absolute",
                top: 0,
                left: `${shine}%`,
                width: 120,
                height: "100%",
                background: "linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.65), rgba(255,255,255,0))",
                rotate: "18deg",
              }}
            />
          </div>
        </div>
        <div
          style={{
            position: "absolute",
            top: 1270,
            width: 1080,
            textAlign: "center",
            fontFamily: INTER,
            fontSize: 30,
            color: "rgba(255,255,255,0.55)",
            opacity: k(f, [44, 54], [0, 1]),
          }}
        >
          Napisz do nas na Facebooku lub Instagramie
        </div>
      </Lens>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ root
const FontGate: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [h] = useState(() => delayRender("fonts"));
  useEffect(() => {
    Promise.all([
      document.fonts.load("400 40px Inter"),
      document.fonts.load("500 40px Inter"),
      document.fonts.load("600 40px Inter"),
      document.fonts.load("700 40px Inter"),
      document.fonts.load("800 40px Inter"),
      document.fonts.load("700 40px Oswald"),
      document.fonts.load("700 40px Inter", "ŁąćęńóśźżŻ"),
    ]).then(() => continueRender(h));
  }, [h]);
  return <>{children}</>;
};

export const Reel: React.FC = () => {
  const seq = (key: keyof typeof SCENES, C: React.FC) => (
    <Sequence key={key} from={SCENES[key][0]} durationInFrames={SCENES[key][1]} name={key}>
      <C />
    </Sequence>
  );
  return (
    <FontGate>
      <AbsoluteFill style={{ background: "#0b0705" }}>
        {seq("hero", Hero)}
        {seq("profile", Profile)}
        {seq("chat", Chat)}
        {seq("list", List)}
        {seq("weekend", Weekend)}
        {seq("bez", Bez)}
        {seq("end", End)}
        <Grain />
      </AbsoluteFill>
    </FontGate>
  );
};

export const MyComposition = () => (
  <Composition id="RivonReel" component={Reel} durationInFrames={TOTAL} fps={30} width={1080} height={1920} />
);

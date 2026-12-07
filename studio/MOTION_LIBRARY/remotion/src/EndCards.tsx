// RIVON motion library — end-card signatures (brand_standard.md §6).
// Logo over the last shot, video keeps playing, 1–2 s, inside safe zones. No buttons.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Composition, Easing, Img, interpolate, staticFile, useCurrentFrame, delayRender, continueRender } from "remotion";
import { Video } from "@remotion/media";
import "@fontsource/manrope/600.css";
import "@fontsource/manrope/700.css";
import "@fontsource/manrope/latin-ext-600.css";
import "@fontsource/manrope/latin-ext-700.css";

export const BRAND = {
  ink: "#0B0C0D", paper: "#F4F3F0", mute: "#A7ACAF", wood: "#B98B57", wood2: "#DCB27D",
  ease: Easing.bezier(0.2, 0.7, 0.1, 1), font: "Manrope, sans-serif",
};
const CL = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const k = (f: number, i: number[], o: number[], e = BRAND.ease) => interpolate(f, i, o, { ...CL, easing: e });

const Fonts: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [h] = useState(() => delayRender("manrope"));
  useEffect(() => {
    Promise.all([document.fonts.load("700 40px Manrope"), document.fonts.load("600 40px Manrope", "Łączniki")]).then(() => continueRender(h));
  }, [h]);
  return <>{children}</>;
};

// Last shot: a slow, continuing push-in so the picture never "stops" under the logo.
const LastShot: React.FC<{ src: string }> = ({ src }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ scale: interpolate(f, [0, 90], [1.0, 1.05]) }}>
      <Video src={staticFile(src)} muted style={{ width: 1080, height: 1920, objectFit: "cover" }} />
    </AbsoluteFill>
  );
};

const Scrim: React.FC<{ at: number; strength?: number }> = ({ at, strength = 0.55 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(180deg, rgba(11,12,13,0) 45%, rgba(11,12,13,${strength}) 82%, rgba(11,12,13,${strength * 0.8}) 100%)`,
        opacity: k(f, [at, at + 18], [0, 1]),
      }}
    />
  );
};

const Descriptor: React.FC<{ at: number; top: number }> = ({ at, top }) => {
  const f = useCurrentFrame();
  return (
    <div
      style={{
        position: "absolute", top, width: 1080, textAlign: "center", fontFamily: BRAND.font, fontWeight: 600,
        fontSize: 30, letterSpacing: "0.04em", color: "rgba(255,255,255,0.72)",
        opacity: k(f, [at, at + 14], [0, 1]), translate: `0px ${k(f, [at, at + 14], [16, 0])}px`,
      }}
    >
      Łączniki konstrukcyjne do drewna
    </div>
  );
};

// A — wordmark signature
export const EndA: React.FC<{ src: string }> = ({ src }) => {
  const f = useCurrentFrame();
  const at = 20;
  return (
    <Fonts>
      <AbsoluteFill>
        <LastShot src={src} />
        <Scrim at={at - 8} />
        <Img
          src={staticFile("logo_w.png")}
          style={{
            position: "absolute", left: 280, top: 1230, width: 520,
            opacity: k(f, [at, at + 14], [0, 1]), filter: `blur(${k(f, [at, at + 14], [12, 0])}px)`,
            scale: k(f, [at, at + 40], [1.04, 1]),
          }}
        />
        <Descriptor at={at + 12} top={1340} />
      </AbsoluteFill>
    </Fonts>
  );
};

// B — mark + name with mask reveal
export const EndB: React.FC<{ src: string }> = ({ src }) => {
  const f = useCurrentFrame();
  const at = 18;
  const wipe = k(f, [at + 8, at + 26], [0, 100], Easing.bezier(0.45, 0, 0.2, 1));
  return (
    <Fonts>
      <AbsoluteFill>
        <LastShot src={src} />
        <Scrim at={at - 6} strength={0.6} />
        <Img
          src={staticFile("icon_w.png")}
          style={{
            position: "absolute", left: 540 - 62, top: 1080, width: 124,
            opacity: k(f, [at, at + 12], [0, 1]), translate: `0px ${k(f, [at, at + 14], [20, 0])}px`,
          }}
        />
        <Img
          src={staticFile("logo_w.png")}
          style={{ position: "absolute", left: 300, top: 1250, width: 480, clipPath: `inset(0 ${100 - wipe}% 0 0)` }}
        />
        <div
          style={{
            position: "absolute", top: 1345, left: 540 - 60, width: 120, height: 2, background: BRAND.wood2,
            scale: `${k(f, [at + 22, at + 36], [0, 1])} 1`,
          }}
        />
      </AbsoluteFill>
    </Fonts>
  );
};

// C — product mark: macro of the RIVON marking on the real Trojak (STEP render) pulls back, wordmark follows
export const EndC: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.min(120, 1 + Math.floor(f * 0.5));
  return (
    <Fonts>
      <AbsoluteFill style={{ background: "radial-gradient(1200px 1100px at 50% 40%, #f7f5f1 0%, #e6e2db 60%, #cfc9bf 100%)" }}>
        <Img
          src={staticFile(`trojak/f_${String(n).padStart(4, "0")}.png`)}
          style={{
            position: "absolute", left: 40, top: 330, width: 1000, height: 1000,
            scale: k(f, [0, 40], [2.3, 1.0], Easing.bezier(0.45, 0, 0.2, 1)),
            filter: "drop-shadow(0 50px 50px rgba(40,30,20,0.28))",
          }}
        />
        <Img
          src={staticFile("logo_w.png")}
          style={{
            position: "absolute", left: 290, top: 1300, width: 500, filter: "invert(1) brightness(0.12)",
            opacity: k(f, [34, 48], [0, 1]), translate: `0px ${k(f, [34, 48], [18, 0])}px`,
          }}
        />
        <div
          style={{
            position: "absolute", top: 1405, width: 1080, textAlign: "center", fontFamily: BRAND.font, fontWeight: 600,
            fontSize: 30, letterSpacing: "0.04em", color: "#5a5f62", opacity: k(f, [44, 58], [0, 1]),
          }}
        >
          Łączniki konstrukcyjne do drewna
        </div>
      </AbsoluteFill>
    </Fonts>
  );
};

export const EndCardCompositions: React.FC = () => (
  <>
    <Composition id="EndA" component={EndA} durationInFrames={75} fps={30} width={1080} height={1920} defaultProps={{ src: "clips/hero.mp4" }} />
    <Composition id="EndB" component={EndB} durationInFrames={75} fps={30} width={1080} height={1920} defaultProps={{ src: "clips/dining.mp4" }} />
    <Composition id="EndC" component={EndC} durationInFrames={80} fps={30} width={1080} height={1920} />
  </>
);

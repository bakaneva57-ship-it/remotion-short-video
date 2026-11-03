import React from "react";
import {
  AbsoluteFill,
  Audio,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { CUTS, PUNCHES, SFX, ULTRA_FRAMES } from "./timing";

// Весь «кадр камеры»: микро-наезд на каждом плане + толчки punch-in на ударных.
export const UltraCamera: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const frame = useCurrentFrame();

  // Микро-наезд: каждый план медленно приближается 1.00 -> 1.06.
  const bounds = [0, ...CUTS, ULTRA_FRAMES];
  let push = 1;
  for (let i = 0; i < bounds.length - 1; i++) {
    if (frame >= bounds[i] && frame < bounds[i + 1]) {
      push = interpolate(frame, [bounds[i], bounds[i + 1]], [1, 1.06]);
    }
  }

  // Толчок: резкий всплеск и затухание за ~10 кадров.
  let punch = 0;
  let shake = 0;
  for (const p of PUNCHES) {
    const d = frame - p.f;
    if (d >= 0 && d < 24) {
      const k = Math.exp(-d / 4.5);
      punch += p.amp * k;
      if (p.amp >= 0.08) shake += k * 14 * Math.sin(d * 2.4);
    }
  }

  return (
    <AbsoluteFill
      style={{
        transform: `translate(${shake}px, ${-shake * 0.6}px) scale(${push + punch})`,
        transformOrigin: "50% 45%",
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

// Тёплая световая вспышка на склейках (анаморфный блик) + финальное затемнение.
export const UltraFlash: React.FC = () => {
  const frame = useCurrentFrame();
  let amount = 0;
  for (const c of CUTS) {
    const d = frame - c;
    if (d >= 0 && d < 9) amount = Math.max(amount, Math.exp(-d / 2.5));
  }
  const fadeOut = interpolate(frame, [ULTRA_FRAMES - 24, ULTRA_FRAMES - 1], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <>
      <AbsoluteFill
        style={{
          opacity: amount * 0.85,
          mixBlendMode: "screen",
          background:
            "radial-gradient(ellipse 110% 14% at 50% 50%, #fff 0%, rgba(255,168,0,0.9) 30%, rgba(255,94,0,0.35) 65%, transparent 100%), rgba(255,200,140,0.35)",
        }}
      />
      <AbsoluteFill style={{ background: "#000", opacity: fadeOut }} />
    </>
  );
};

// Звуки под каждый вылет слов и карточек.
export const UltraSfx: React.FC = () => (
  <>
    {SFX.map((c, i) => (
      <Sequence key={i} from={c.f} layout="none" durationInFrames={150}>
        <Audio src={staticFile(`assets/sfx/${c.file}`)} volume={c.vol ?? 0.6} />
      </Sequence>
    ))}
  </>
);

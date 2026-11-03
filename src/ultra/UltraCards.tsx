import React from "react";
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { BIG_FONT, SMALL_FONT } from "./fonts";

// Базовая плашка из матового стекла с неоновой рамкой.
const Glass: React.FC<{
  children: React.ReactNode;
  neon: string;
  style?: React.CSSProperties;
  duration: number;
  /** Куда плашка прилетает: смещение по X при входе. */
  fromX?: number;
}> = ({ children, neon, style, duration, fromX = -300 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame, fps, config: { damping: 13, stiffness: 110 } });
  const out = interpolate(frame, [duration - 8, duration], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <div
      style={{
        position: "absolute",
        display: "flex",
        alignItems: "center",
        gap: 18,
        padding: "20px 30px",
        borderRadius: 32,
        background: "rgba(255,255,255,0.14)",
        backdropFilter: "blur(16px)",
        WebkitBackdropFilter: "blur(16px)",
        border: `2px solid ${neon}`,
        boxShadow: `0 0 28px ${neon}66, inset 0 0 18px rgba(255,255,255,0.12), 0 14px 30px rgba(0,0,0,0.35)`,
        color: "#fff",
        opacity: Math.min(1, e * 1.5) * out,
        transform: `translateX(${(1 - e) * fromX}px) translateY(${Math.sin(frame / 18) * 6}px) rotateY(${
          -8 + Math.sin(frame / 30) * 3
        }deg) scale(${0.85 + 0.15 * e})`,
        ...style,
      }}
    >
      {children}
    </div>
  );
};

const NEON_CYAN = "#00F0FF";
const NEON_FIRE = "#FF8A00";
const NEON_PINK = "#FF2EA6";

// ---- неоновые 3D-иконки (картинки из public/assets/ultra/icons, фон прозрачный) ----

const Icon: React.FC<{ file: string; size: number; transform?: string; glow: string }> = ({
  file,
  size,
  transform,
  glow,
}) => (
  <Img
    src={staticFile(`assets/ultra/icons/${file}`)}
    style={{
      width: size,
      height: size,
      objectFit: "contain",
      transform,
      filter: `drop-shadow(0 0 12px ${glow})`,
      // края картинки плавно гаснут, чтобы свечение не обрезалось линией
      WebkitMaskImage: "radial-gradient(circle at 50% 50%, #000 50%, transparent 70%)",
      maskImage: "radial-gradient(circle at 50% 50%, #000 50%, transparent 70%)",
    }}
  />
);

export const StopwatchIcon: React.FC<{ size?: number; color?: string }> = ({
  size = 64,
  color = NEON_CYAN,
}) => {
  const frame = useCurrentFrame();
  return <Icon file="stopwatch.png" size={size} glow={color} transform={`rotate(${Math.sin(frame / 8) * 6}deg)`} />;
};

export const SoundWaveIcon: React.FC<{ size?: number; color?: string }> = ({
  size = 64,
  color = NEON_CYAN,
}) => {
  const frame = useCurrentFrame();
  return (
    <Icon file="soundwave.png" size={size} glow={color} transform={`scaleY(${0.9 + Math.abs(Math.sin(frame / 3)) * 0.15})`} />
  );
};

export const HeartIcon: React.FC<{ size?: number; color?: string }> = ({
  size = 64,
  color = NEON_PINK,
}) => {
  const frame = useCurrentFrame();
  const beat = 1 + Math.max(0, Math.sin(frame / 4.5)) * 0.1;
  return <Icon file="heart.png" size={size} glow={color} transform={`scale(${beat})`} />;
};

// ---- карточки ----

// 📍 АУДИТОРИЯ 404 + пульсирующая красная точка.
export const AuditoriumBadge: React.FC<{ duration: number }> = ({ duration }) => {
  const frame = useCurrentFrame();
  const pulse = 0.5 + 0.5 * Math.sin(frame / 4);
  return (
    <Glass neon={NEON_CYAN} duration={duration} style={{ left: 54, top: 150 }}>
      <div
        style={{
          width: 22,
          height: 22,
          borderRadius: 11,
          background: "#FF2D2D",
          boxShadow: `0 0 ${10 + pulse * 18}px #FF2D2D`,
          opacity: 0.6 + pulse * 0.4,
        }}
      />
      <span style={{ fontFamily: SMALL_FONT, fontWeight: 700, fontSize: 36, letterSpacing: 2 }}>
        📍 АУДИТОРИЯ 404
      </span>
    </Glass>
  );
};

// Секундомер + бейдж «ılı 128 BPM» со звуковой волной.
export const PacingWidget: React.FC<{ duration: number }> = ({ duration }) => (
  <>
    <Glass neon={NEON_CYAN} duration={duration} style={{ right: 50, top: 170, padding: 4 }} fromX={300}>
      <StopwatchIcon size={150} />
    </Glass>
    <Glass neon={NEON_FIRE} duration={duration} style={{ left: 54, top: 160 }}>
      <SoundWaveIcon size={90} color={NEON_FIRE} />
      <span style={{ fontFamily: SMALL_FONT, fontWeight: 700, fontSize: 34 }}>128 BPM</span>
    </Glass>
  </>
);

// ❤️ 450,000 со счётчиком, который набегает.
export const CounterCard: React.FC<{ duration: number; target?: number }> = ({
  duration,
  target = 450000,
}) => {
  const frame = useCurrentFrame();
  const value = Math.round(
    interpolate(frame, [4, 40], [0, target], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: (t) => 1 - Math.pow(1 - t, 3),
    }),
  );
  return (
    <Glass neon={NEON_PINK} duration={duration} style={{ right: 54, top: 170 }} fromX={320}>
      <HeartIcon size={96} />
      <span style={{ fontFamily: BIG_FONT, fontWeight: 900, fontSize: 56, letterSpacing: 1 }}>
        {value.toLocaleString("en-US")}
      </span>
    </Glass>
  );
};

// Большое парящее неоновое сердце для романтичного финала.
export const FloatingHeart: React.FC<{ duration: number }> = ({ duration }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame, fps, config: { damping: 9, stiffness: 90 } });
  const out = interpolate(frame, [duration - 8, duration], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <div
      style={{
        position: "absolute",
        left: "50%",
        top: 330,
        opacity: out,
        transform: `translate(-50%, ${Math.sin(frame / 12) * 14}px) scale(${e}) rotate(${Math.sin(frame / 20) * 6}deg)`,
      }}
    >
      <HeartIcon size={260} />
    </div>
  );
};

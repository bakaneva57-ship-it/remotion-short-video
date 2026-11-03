import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { BIG_FONT, SMALL_FONT } from "./fonts";

export type UltraTone = "fire" | "cyan" | "pink" | "white";

const GRADIENTS: Record<UltraTone, string> = {
  fire: "linear-gradient(180deg, #FFA800 0%, #FF5E00 100%)",
  cyan: "linear-gradient(180deg, #E6FFFF 0%, #00F0FF 100%)",
  pink: "linear-gradient(180deg, #FFD0F2 0%, #FF2EA6 100%)",
  white: "linear-gradient(180deg, #FFFFFF 0%, #D8D8E8 100%)",
};
const GLOW: Record<UltraTone, string> = {
  fire: "255, 94, 0",
  cyan: "0, 240, 255",
  pink: "255, 46, 166",
  white: "255, 255, 255",
};

type Props = {
  small?: string;
  big: string;
  tone: UltraTone;
  /** Положение центра блока по вертикали, доля высоты кадра. */
  y?: number;
  /** Наклон перспективы в градусах: [rotateX, rotateY]. */
  tilt?: [number, number];
  /** Длительность показа внутри Sequence, в кадрах; в конце текст уходит. */
  duration: number;
  /** Максимальный кегль огромного слова. */
  maxSize?: number;
};

const OUT = 8;

// Двухуровневая фраза, висящая в 3D: мелкая строка + огромное слово.
// Кадры берутся локальные (оборачивать в <Sequence>).
export const UltraTypography: React.FC<Props> = ({
  small,
  big,
  tone,
  y = 0.62,
  tilt = [14, -10],
  duration,
  maxSize = 190,
}) => {
  const frame = useCurrentFrame();
  const { fps, width } = useVideoConfig();

  const enter = (delay: number) =>
    spring({ frame: frame - delay, fps, config: { damping: 11, stiffness: 120, mass: 0.7 } });
  const e1 = enter(0);
  const e2 = enter(5);

  const out = interpolate(frame, [duration - OUT, duration], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  // Медленный дрейф в пространстве, чтобы буквы «парили».
  const driftX = Math.sin(frame / 22) * 2.2;
  const driftY = Math.cos(frame / 27) * 3;
  const floatY = Math.sin(frame / 14) * 8;

  const fitSize = Math.min(maxSize, (width - 280) / (big.length * 0.86));
  const smallSize = Math.min(54, (width - 160) / (Math.max(small?.length ?? 1, 1) * 0.95));
  const glow = GLOW[tone];

  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        top: `${y * 100}%`,
        transform: "translateY(-50%)",
        perspective: 1200,
        opacity: out,
      }}
    >
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          transformStyle: "preserve-3d",
          transform: `translateY(${floatY + (1 - e1) * 160}px) rotateX(${
            tilt[0] + driftX + (1 - e1) * 55
          }deg) rotateY(${tilt[1] + driftY}deg) scale(${(0.7 + 0.3 * e1) * (1 + (1 - out) * 0.2)})`,
        }}
      >
        {small ? (
          <div
            style={{
              fontFamily: SMALL_FONT,
              fontWeight: 700,
              fontSize: smallSize,
              letterSpacing: 6,
              color: "#fff",
              textShadow: `0 0 18px rgba(${glow}, 0.9), 0 4px 14px rgba(0,0,0,0.6)`,
              opacity: Math.min(1, e1 * 1.4),
              transform: `translateZ(40px) translateY(${(1 - e1) * -30}px)`,
              marginBottom: 6,
            }}
          >
            {small}
          </div>
        ) : null}
        <div
          style={{
            opacity: Math.min(1, e2 * 1.4),
            transform: `translateZ(90px) scale(${0.6 + 0.4 * e2})`,
            filter: `drop-shadow(0 0 22px rgba(${glow}, 0.75)) drop-shadow(0 10px 18px rgba(0,0,0,0.65))`,
          }}
        >
          <div
            style={{
              fontFamily: BIG_FONT,
              fontWeight: 900,
              fontSize: fitSize,
              lineHeight: 1,
              whiteSpace: "nowrap",
              backgroundImage: GRADIENTS[tone],
              backgroundClip: "text",
              WebkitBackgroundClip: "text",
              color: "transparent",
            }}
          >
            {big}
          </div>
        </div>
      </div>
    </div>
  );
};

import React, { createContext, useContext } from "react";
import { useCurrentFrame } from "remotion";
import { LottieEmoji } from "./LottieEmoji";
import { useAppear, useExit } from "./useAppear";

// Высота (от верха кадра), на которой стоят наклейки; меняется вместе с раскладкой.
export const PopContext = createContext<{ readonly anchorY: number }>({ anchorY: 240 });

const OUTLINE =
  "drop-shadow(7px 0 0 #fff) drop-shadow(-7px 0 0 #fff) drop-shadow(0 7px 0 #fff) drop-shadow(0 -7px 0 #fff) drop-shadow(0 18px 24px rgba(0,0,0,0.35))";

// Наклейка поверх видео: анимированный эмодзи с белой обводкой, подпрыгивает при появлении.
export const StickerPop: React.FC<{
  readonly emoji: string;
  readonly side: "left" | "right";
  readonly size?: number;
}> = ({ emoji, side, size = 360 }) => {
  const { anchorY } = useContext(PopContext);
  const frame = useCurrentFrame();
  const appear = useAppear(0);
  const exit = useExit(6);
  const wobble = Math.sin(frame / 5) * 4;
  const tilt = side === "left" ? -10 : 10;

  return (
    <div
      style={{
        position: "absolute",
        top: anchorY,
        [side]: 40,
        width: size,
        height: size,
        filter: OUTLINE,
        opacity: exit,
        transform: `scale(${appear * exit}) rotate(${tilt + wobble}deg)`,
      }}
    >
      <LottieEmoji name={emoji} size={size} />
    </div>
  );
};

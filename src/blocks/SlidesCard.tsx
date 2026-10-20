import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { COLORS } from "../tokens/layout";
import { useAppear, useExit } from "./useAppear";

const SLIDE_WIDTH = 620;
const SLIDE_HEIGHT = 349;
const STAGGER_FRAMES = 9;

// Положение слайдов каскадом: смещение и поворот, как разложенные листы.
const PLACES = [
  { x: -150, y: -170, rotate: -5 },
  { x: 130, y: -20, rotate: 3.5 },
  { x: -110, y: 130, rotate: -2.5 },
  { x: 150, y: 270, rotate: 4 },
] as const;

const Slide: React.FC<{ readonly image: string; readonly index: number }> = ({
  image,
  index,
}) => {
  const appear = useAppear(index * STAGGER_FRAMES);
  const place = PLACES[index % PLACES.length];

  return (
    <div
      style={{
        position: "absolute",
        width: SLIDE_WIDTH,
        height: SLIDE_HEIGHT,
        borderRadius: 28,
        overflow: "hidden",
        border: "var(--img-border)",
        boxShadow: "var(--shadow)",
        opacity: appear,
        transform: `translate(${place.x}px, ${place.y + (1 - appear) * 120}px) rotate(${place.rotate * (0.4 + 0.6 * appear)}deg) scale(${0.85 + 0.15 * appear})`,
      }}
    >
      <Img
        src={staticFile(image)}
        style={{ width: "100%", height: "100%", objectFit: "cover" }}
      />
    </div>
  );
};

// Слайды презентации веером; подпись-плашка вверху.
export const SlidesCard: React.FC<{
  readonly chip: string;
  readonly slides: readonly string[];
}> = ({ chip, slides }) => {
  const exit = useExit();
  const chipAppear = useAppear(0);

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        opacity: exit,
        fontFamily: "var(--font-body)",
        fontWeight: "var(--weight)" as React.CSSProperties["fontWeight"],
      }}
    >
      <div
        style={{
          position: "absolute",
          top: 24,
          zIndex: 5,
          padding: "14px 40px",
          borderRadius: 999,
          fontSize: 48,
          color: COLORS.onAccent,
          backgroundColor: COLORS.accent,
          boxShadow: "var(--shadow)",
          opacity: chipAppear,
          transform: `translateY(${(1 - chipAppear) * -30}px)`,
        }}
      >
        {chip}
      </div>
      {slides.map((image, index) => (
        <Slide key={image} image={image} index={index} />
      ))}
    </AbsoluteFill>
  );
};

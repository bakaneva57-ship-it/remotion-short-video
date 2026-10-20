import React from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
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

const chipStyle: React.CSSProperties = {
  padding: "14px 40px",
  borderRadius: 999,
  fontSize: 48,
  color: COLORS.onAccent,
  backgroundColor: COLORS.accent,
  boxShadow: "var(--shadow)",
};

// Слайды веером; подпись-плашка вверху.
const FanSlides: React.FC<{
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
          ...chipStyle,
          position: "absolute",
          top: 24,
          zIndex: 5,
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

const ENTER_FRAMES = 9;

const slideBox: React.CSSProperties = {
  position: "absolute",
  inset: 0,
  borderRadius: 32,
  overflow: "hidden",
  border: "var(--img-border)",
  boxShadow: "var(--shadow)",
};
const slideImage: React.CSSProperties = { width: "100%", height: "100%", objectFit: "cover" };

// Слайды по одному, листаются: слайд въезжает справа, предыдущий уходит. Ничего не накладывается.
const CarouselSlides: React.FC<{
  readonly chip: string;
  readonly slides: readonly string[];
}> = ({ chip, slides }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const exit = useExit();
  const chipAppear = useAppear(0);

  const slot = durationInFrames / slides.length;
  const index = Math.min(slides.length - 1, Math.floor(frame / slot));
  const local = frame - index * slot;
  const enter = interpolate(local, [0, ENTER_FRAMES], [0, 1], {
    extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        flexDirection: "column",
        gap: 26,
        opacity: exit,
        fontFamily: "var(--font-body)",
        fontWeight: "var(--weight)" as React.CSSProperties["fontWeight"],
      }}
    >
      <div
        style={{
          ...chipStyle,
          flexShrink: 0,
          opacity: chipAppear,
          transform: `translateY(${(1 - chipAppear) * -30}px)`,
        }}
      >
        {chip}
      </div>
      <div style={{ position: "relative", width: 760, height: 428, flexShrink: 0 }}>
        {index > 0 && enter < 1 ? (
          // Предыдущий слайд остаётся под новым, пока тот наезжает: пустого места между слайдами нет
          <div style={slideBox}>
            <Img src={staticFile(slides[index - 1])} style={slideImage} />
          </div>
        ) : null}
        <div
          style={{
            ...slideBox,
            opacity: index === 0 ? enter : 1,
            transform: `translateX(${(1 - enter) * 140}px) scale(${0.96 + 0.04 * enter})`,
          }}
        >
          <Img src={staticFile(slides[index])} style={slideImage} />
        </div>
      </div>
      <div style={{ display: "flex", gap: 14, flexShrink: 0 }}>
        {slides.map((image, dot) => (
          <div
            key={image}
            style={{
              width: 14,
              height: 14,
              borderRadius: 7,
              backgroundColor: dot === index ? COLORS.accent : COLORS.cardBorder,
            }}
          />
        ))}
      </div>
    </AbsoluteFill>
  );
};

export const SlidesCard: React.FC<{
  readonly chip: string;
  readonly slides: readonly string[];
  // fan: веером (прежний вид); carousel: по одному, листаются
  readonly mode?: "fan" | "carousel";
}> = ({ chip, slides, mode = "fan" }) =>
  mode === "carousel" ? (
    <CarouselSlides chip={chip} slides={slides} />
  ) : (
    <FanSlides chip={chip} slides={slides} />
  );

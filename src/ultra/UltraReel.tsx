import React from "react";
import { AbsoluteFill, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from "remotion";
import { AuditoriumBadge, CounterCard, FloatingHeart, PacingWidget } from "./UltraCards";
import { UltraCamera, UltraFlash, UltraSfx } from "./UltraCamera";
import { UltraOccluder } from "./UltraOccluder";
import { UltraTypography } from "./UltraTypography";
import { DROP } from "./timing";

// Нагнетание перед дропом: затемнение и виньетка растут.
const Tension: React.FC = () => {
  const frame = useCurrentFrame();
  const t = interpolate(frame, [228, DROP - 1, DROP], [0, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill
      style={{
        opacity: t,
        background: "radial-gradient(ellipse at 50% 45%, transparent 25%, rgba(0,0,0,0.75) 100%)",
      }}
    />
  );
};

export const UltraReel: React.FC = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    <UltraCamera>
      <OffthreadVideo
        src={staticFile("ultra-source.mp4")}
        style={{ width: "100%", height: "100%", objectFit: "cover" }}
      />

      {/* 0.0–3.0: вход в аудиторию */}
      <Sequence from={0} durationInFrames={90} layout="none">
        <UltraTypography small="ЭТО БЫЛО" big="НА ПАРЕ" tone="fire" duration={90} />
        <Sequence from={12} layout="none">
          <AuditoriumBadge duration={78} />
        </Sequence>
      </Sequence>

      {/* 3.1–7.6: подход к парте */}
      <Sequence from={93} durationInFrames={135} layout="none">
        <UltraTypography small="ПРОСТОЙ" big="МОМЕНТ" tone="cyan" tilt={[12, 12]} duration={135} />
        <Sequence from={10} layout="none">
          <PacingWidget duration={125} />
        </Sequence>
      </Sequence>

      {/* 7.6–11.4: нагнетание */}
      <Sequence from={228} durationInFrames={57} layout="none">
        <UltraTypography big="ВЗГЛЯД" tone="white" y={0.55} tilt={[8, -6]} duration={57} />
      </Sequence>
      <Sequence from={285} durationInFrames={57} layout="none">
        <UltraTypography big="СЕКУНДА" tone="white" y={0.55} tilt={[8, 6]} duration={57} maxSize={210} />
      </Sequence>

      {/* 11.4–15.4: ДРОП */}
      <Sequence from={DROP} durationInFrames={120} layout="none">
        <UltraTypography big="ТЫ ГРЯЗНАЯ" tone="fire" y={0.245} tilt={[10, -8]} duration={120} maxSize={150} />
        <UltraOccluder offset={DROP} />
        <Sequence from={30} layout="none">
          <UltraTypography small="БУХАЛИ МЫ" big="НА ПАРЕ" tone="cyan" y={0.68} tilt={[14, 10]} duration={90} />
        </Sequence>
        <Sequence from={28} layout="none">
          <CounterCard duration={92} />
        </Sequence>
      </Sequence>

      {/* 15.4–18.0: романтичный финал, часть 1 */}
      <Sequence from={462} durationInFrames={78} layout="none">
        <UltraTypography small="МЫ НЕЖНО" big="ЦЕЛОВАЛИСЬ" tone="pink" y={0.66} tilt={[10, -8]} duration={78} />
        <Sequence from={10} layout="none">
          <FloatingHeart duration={68} />
        </Sequence>
      </Sequence>

      {/* 18.0–20.4: финальный удар */}
      <Sequence from={540} durationInFrames={73} layout="none">
        <UltraTypography small="ХОЧУ ТЕБЯ ВИДЕТЬ" big="РАЗДЕТОЙ" tone="fire" y={0.64} tilt={[12, 8]} duration={73} />
      </Sequence>
      <Tension />
    </UltraCamera>
    <UltraFlash />
    <UltraSfx />
  </AbsoluteFill>
);

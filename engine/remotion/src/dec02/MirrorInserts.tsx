import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CardShell } from "../blocks/CardShell";
import { ChecklistCard } from "../blocks/ChecklistCard";
import { StatCard } from "../blocks/StatCard";
import { useAppear } from "../blocks/useAppear";
import { COLORS } from "../tokens/layout";
import { ThemeProvider } from "../tokens/theme";

const Stage: React.FC<{ readonly badge: string; readonly children: React.ReactNode }> = ({
  badge,
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const badgePop = spring({ frame, fps, config: { damping: 14 } });

  return (
    <ThemeProvider name="dark">
      <AbsoluteFill
        style={{
          background: "radial-gradient(120% 80% at 50% 10%, #162432 0%, #090d14 75%)",
          justifyContent: "center",
          alignItems: "center",
          padding: 48,
          fontFamily: "var(--font-body)",
          color: COLORS.text,
        }}
      >
        <div
          style={{
            position: "absolute",
            top: 130,
            padding: "14px 34px",
            borderRadius: 999,
            border: "2px solid rgba(57, 229, 8, 0.45)",
            backgroundColor: "rgba(57, 229, 8, 0.12)",
            color: "#39E508",
            fontSize: 34,
            fontWeight: 700,
            letterSpacing: "0.06em",
            transform: `scale(${interpolate(badgePop, [0, 1], [0.85, 1])})`,
            opacity: badgePop,
          }}
        >
          {badge}
        </div>
        {children}
      </AbsoluteFill>
    </ThemeProvider>
  );
};

const Bubble: React.FC<{
  readonly text: string;
  readonly fromBot?: boolean;
  readonly delay: number;
}> = ({ text, fromBot = false, delay }) => {
  const appear = useAppear(delay);
  return (
    <div
      style={{
        alignSelf: fromBot ? "flex-start" : "flex-end",
        maxWidth: "88%",
        padding: "26px 32px",
        borderRadius: 30,
        backgroundColor: fromBot ? "rgba(57, 229, 8, 0.14)" : "rgba(255, 255, 255, 0.10)",
        border: fromBot ? "2px solid rgba(57, 229, 8, 0.4)" : "2px solid rgba(255, 255, 255, 0.16)",
        fontSize: 40,
        lineHeight: 1.28,
        color: "#ffffff",
        opacity: appear,
        transform: `translateY(${(1 - appear) * 28}px)`,
      }}
    >
      {fromBot ? (
        <div style={{ fontSize: 26, color: "#39E508", marginBottom: 8, fontWeight: 700 }}>
          MIRROR BOT
        </div>
      ) : null}
      {text}
    </div>
  );
};

export const MirrorChat: React.FC = () => (
  <Stage badge="MIRROR · ВОПРОСЫ В МОМЕНТЕ">
    <CardShell title="Диалог с ботом" width={940}>
      <div style={{ display: "flex", flexDirection: "column", gap: 24, width: "100%" }}>
        <Bubble delay={2} text="Хочу прямо сейчас сорваться к бывшему..." />
        <Bubble
          delay={22}
          fromBot
          text="Стоп. Что именно тебя к этому подтолкнуло прямо сейчас?"
        />
        <Bubble
          delay={48}
          fromBot
          text="Какой старый сценарий включается и на что ты хочешь его заменить?"
        />
      </div>
    </CardShell>
  </Stage>
);

export const MirrorTracking: React.FC = () => (
  <Stage badge="01 · ТРЕКИНГ СОСТОЯНИЙ">
    <ChecklistCard
      title="5 минут — и отпускает"
      items={[
        "Записала, что случилось",
        "Нашла корень триггера",
        "Получила чёткую инструкцию",
        "Переключилась без накрута",
      ]}
    />
  </Stage>
);

export const MirrorEvening: React.FC = () => (
  <Stage badge="02 · ВЕЧЕРНЯЯ ПОДДЕРЖКА">
    <StatCard
      title="Итог дня от Миррор"
      value="5 мин"
      label="вместо целого дня тревоги — ты сегодня справилась лучше, чем вчера"
    />
  </Stage>
);

export const MirrorPatterns: React.FC = () => {
  const q1 = useAppear(12);
  const q2 = useAppear(30);
  const q3 = useAppear(48);
  return (
    <Stage badge="03 · ПОДСВЕТКА ПАТТЕРНОВ">
      <CardShell title="Повторяющийся сценарий" width={940}>
        <div style={{ display: "flex", flexDirection: "column", gap: 26, width: "100%" }}>
          <div
            style={{
              padding: "20px 26px",
              borderRadius: 24,
              backgroundColor: "rgba(255, 77, 77, 0.16)",
              border: "2px solid rgba(255, 77, 77, 0.55)",
              color: "#FF8A8A",
              fontSize: 36,
              fontWeight: 700,
              opacity: q1,
            }}
          >
            ⚠ Тебе это было привычно: 4 совпадения за месяц
          </div>
          {[
            { op: q2, txt: "1. Это факт или старая тревожная реакция?" },
            { op: q3, txt: "2. Как бы ты поступила из спокойного состояния?" },
          ].map((item, idx) => (
            <div
              key={idx}
              style={{
                padding: "24px 28px",
                borderRadius: 24,
                backgroundColor: "rgba(255, 255, 255, 0.06)",
                border: "2px solid rgba(255, 255, 255, 0.14)",
                fontSize: 40,
                lineHeight: 1.25,
                opacity: item.op,
                transform: `translateY(${(1 - item.op) * 20}px)`,
              }}
            >
              {item.txt}
            </div>
          ))}
        </div>
      </CardShell>
    </Stage>
  );
};


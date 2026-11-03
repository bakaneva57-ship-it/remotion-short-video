import React, { createElement } from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { useFrameAt } from "../reel80/clock";
import { PropScene } from "../reel80/plan";
import { clamp, CREAM, Cursor, GlassCard, GREEN, MUTED, ORANGE, Title, VideoClipsCard } from "../reel80/props";
import { SFX, Sfx, VOLUME } from "../reel80/sound";

// Карточки для ролика заказчика «Крипто» в стиле «Кореи» (ролик p2all, Reel80): стеклянные интерфейсные карточки,
// события внутри привязаны к словам (времена в секундах public/crypto1.mp4 до вырезания пауз). Без стоковых денег.

const Row: React.FC<{ readonly at: number; readonly children: React.ReactNode; readonly mark?: string }> = ({ at, children, mark = "✓" }) => {
  const frame = useCurrentFrame();
  const t = useFrameAt()(at);
  const p = interpolate(frame, [t, t + 8], [0, 1], clamp);
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 22, fontSize: 50, fontWeight: 600, marginTop: 18, opacity: p, transform: `translateX(${(1 - p) * 30}px)` }}>
      <Sfx src={SFX.click} volume={VOLUME.click * 0.6} atFrame={t} maxFrames={10} />
      <div style={{ width: 56, height: 56, borderRadius: 28, backgroundColor: GREEN, color: "#0f1a10", display: "flex", justifyContent: "center", alignItems: "center", fontSize: 34, fontWeight: 800 }}>
        {mark}
      </div>
      <div>{children}</div>
    </div>
  );
};

// «Всё шло очень хорошо. Первые мои большие деньги, первые покупки»: статус и список, пункты на словах
const GoodStartCard: React.FC = () => (
  <GlassCard>
    <Title>Первый бизнес</Title>
    <Row at={0.8}>всё идёт хорошо</Row>
    <Row at={2.6}>первые большие деньги</Row>
    <Row at={3.74}>первые покупки</Row>
  </GlassCard>
);

// «Мысль: как зарабатывать ещё больше» — фраза печатается
const ThoughtCard: React.FC<{ readonly from: number; readonly text: string; readonly title: string }> = ({ from, text, title }) => {
  const frame = useCurrentFrame();
  const t = useFrameAt()(from);
  const n = Math.round(interpolate(frame, [t, t + text.length * 1.6], [0, text.length], clamp));
  return (
    <GlassCard>
      <Title>{title}</Title>
      <div style={{ fontSize: 64, fontWeight: 700, lineHeight: 1.12, minHeight: 150 }}>
        {text.slice(0, n)}
        <span style={{ opacity: Math.floor(frame / 8) % 2 ? 1 : 0, color: ORANGE }}>|</span>
      </div>
    </GlassCard>
  );
};

// «Не нашлось идеи лучше, кроме как начать»: курсор жмёт «Начать» на слове «начать?»
const StartCard: React.FC<{ readonly clickAt: number }> = ({ clickAt }) => {
  const frame = useCurrentFrame();
  const click = useFrameAt()(clickAt);
  const arrive = 1 - Math.pow(1 - interpolate(frame, [click - 24, click - 2], [0, 1], clamp), 3);
  const pressed = interpolate(frame, [click, click + 3, click + 8], [0, 1, 0], clamp);
  const done = frame >= click + 6;
  return (
    <GlassCard>
      <Sfx src={SFX.mouseClick} volume={VOLUME.click} atFrame={click} maxFrames={12} />
      <Title>Идей лучше не нашлось</Title>
      <div style={{ position: "relative", height: 150 }}>
        <div
          style={{
            position: "absolute",
            inset: 0,
            borderRadius: 75,
            background: done ? GREEN : `linear-gradient(135deg, #ffa24d, ${ORANGE})`,
            color: "#1b1210",
            fontSize: 54,
            fontWeight: 700,
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
            transform: `scale(${1 - 0.04 * pressed})`,
          }}
        >
          {done ? "Поехали ✓" : "Начать"}
        </div>
        <Cursor x={560 - 320 * (1 - arrive)} y={60 + 140 * (1 - arrive)} press={pressed} />
      </div>
    </GlassCard>
  );
};

// «Больше денег → больше процент доходности → больше зарабатываешь»: три строки со стрелкой вверх
const MoreCard: React.FC = () => (
  <GlassCard>
    <Title>Как это работает</Title>
    <Row at={21.72} mark="↑">больше денег</Row>
    <Row at={23.48} mark="↑">выше доходность</Row>
    <Row at={25.93} mark="↑">больше заработок</Row>
  </GlassCard>
);

// «Чистой прибыли»: линия графика растёт
const ProfitCard: React.FC<{ readonly from: number }> = ({ from }) => {
  const frame = useCurrentFrame();
  const t = useFrameAt()(from);
  const p = interpolate(frame, [t, t + 30], [0, 1], clamp);
  const pts = [0, 0.12, 0.08, 0.3, 0.26, 0.5, 0.62, 0.85, 1];
  const W = 700;
  const H = 230;
  const path = pts.map((v, i) => `${i ? "L" : "M"}${(i / (pts.length - 1)) * W},${H - v * H}`).join(" ");
  return (
    <GlassCard>
      <Sfx src={SFX.sweep} volume={VOLUME.cardSweep * 1.5} atFrame={t} maxFrames={30} />
      <Title>Чистая прибыль</Title>
      <svg width={W} height={H + 10} style={{ overflow: "visible" }}>
        <path d={path} fill="none" stroke={GREEN} strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
      </svg>
    </GlassCard>
  );
};

// «Как мне казалось, всё очень очевидно и просто»: две галочки (затемнение кадра даёт Reel-вариант)
const SimpleCard: React.FC = () => (
  <GlassCard>
    <Title>Как мне казалось</Title>
    <Row at={32.05}>очевидно</Row>
    <Row at={32.81}>просто</Row>
  </GlassCard>
);

// «Ну а чем эта история продолжилась?»
const NextCard: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <GlassCard>
      <div style={{ fontSize: 60, fontWeight: 700, display: "flex", justifyContent: "space-between", alignItems: "center", color: CREAM }}>
        <span>Продолжение</span>
        <span style={{ color: ORANGE, transform: `translateX(${Math.sin(frame / 5) * 10}px)` }}>→</span>
      </div>
      <div style={{ fontSize: 34, color: MUTED, marginTop: 12 }}>в следующей серии</div>
    </GlassCard>
  );
};

export const CRYPTO_PROPS: readonly PropScene[] = [
  { fromSec: 0.1, toSec: 4.95, render: () => createElement(GoodStartCard) },
  {
    fromSec: 6.2,
    toSec: 10.1,
    render: () =>
      createElement(VideoClipsCard, {
        clips: [
          { src: "assets/stock/video/crypto-atv.mp4", label: "квадроциклы", fromAt: 6.25 },
          { src: "assets/stock/video/crypto-moto.mp4", label: "мотоциклы", fromAt: 7.35 },
          { src: "assets/stock/video/crypto-plane.mp4", label: "путешествия", fromAt: 8.76 },
        ],
      }),
  },
  { fromSec: 11.3, toSec: 14.8, render: () => createElement(ThoughtCard, { from: 11.6, title: "Мысль", text: "Как заработать ещё больше?" }) },
  { fromSec: 16.5, toSec: 20.9, render: () => createElement(StartCard, { clickAt: 19.27 }) },
  { fromSec: 21.1, toSec: 27.2, render: () => createElement(MoreCard) },
  { fromSec: 27.8, toSec: 30.2, render: () => createElement(ProfitCard, { from: 27.94 }) },
  { fromSec: 30.37, toSec: 33.3, render: () => createElement(SimpleCard) },
  { fromSec: 33.45, toSec: 35.25, render: () => createElement(NextCard) },
];

// Смысловой удар: кадр затемняется (не чёрно-белое: по регламенту ч/б нельзя)
export const CRYPTO_DIMS: readonly (readonly [number, number])[] = [[30.37, 33.2]];

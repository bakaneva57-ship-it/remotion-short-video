import React from "react";
import { AbsoluteFill, interpolate, spring } from "remotion";
import { Card, EMOJI, FacesCtx, Icon, Props, Sel, prog, useT } from "./Overlay";
import { Card3D, Glyph, Stage } from "./Scene3D";
import { FontGate } from "./Fonts";

const RED = "#E5352B";
const GREEN = "#12975B";
const ORANGE = "#E5352B";

// «Правило №N» сначала плашкой рядом с тобой, потом полноэкранная 3D-сцена
const Head: React.FC<{ at: number; end: number; n: number; title: string }> = ({ at, end, n, title }) => (
  <Card at={at} end={end} top={150}>
    <div style={{ fontSize: 34, fontWeight: 700, color: ORANGE }}>Правило №{n}</div>
    <div style={{ fontSize: 56, fontWeight: 800, lineHeight: 1.05, marginTop: 6 }}>{title}</div>
  </Card>
);

// длинная лента: много блоков, нужный подсвечен
const Strip: React.FC<{ n: number; lit: number[]; at: number; pulse?: number }> = ({ n, lit, at, pulse = 0 }) => {
  const { s } = useT();
  return (
    <div style={{ display: "flex", gap: 6 }}>
      {Array.from({ length: n }, (_, i) => {
        const on = lit.includes(i);
        const p = prog(s, at + i * 0.02, at + i * 0.02 + 0.2);
        return (
          <div
            key={i}
            style={{
              flex: 1,
              height: 90,
              borderRadius: 8,
              background: on ? ORANGE : "rgba(20,18,16,.16)",
              opacity: p,
              transform: `scaleY(${0.6 + 0.4 * p}) ${on ? `translateY(${-pulse * 14}px)` : ""}`,
              boxShadow: on ? `0 0 ${20 + pulse * 30}px ${ORANGE}` : "none",
            }}
          />
        );
      })}
    </div>
  );
};

export const Rule1: React.FC<{ t: Record<string, number>; end: number }> = ({ t, end }) => {
  const { s } = useT();
  const pulse = Math.max(0, Math.sin((s - t.min) * 6)) * prog(s, t.min, t.min + 0.2);
  return (
    <Stage t0={t.stage} t1={end}>
      <Card3D at={t.stage} x={0} y={-230} z={-40} ry={0} w={1400} h={190} idx={0} accent={ORANGE}>
        <div style={{ fontSize: 30, fontWeight: 500, color: "#6b655b", marginBottom: 14 }}>Весь ролик</div>
        <Strip n={40} lit={[0, 1]} at={t.stage} pulse={pulse} />
      </Card3D>
      <Card3D at={t.min} x={-420} y={90} z={160} ry={14} w={560} h={250} idx={1} accent={ORANGE}>
        <div style={{ fontFamily: EMOJI, fontSize: 70 }}>🎯</div>
        <div style={{ fontSize: 66, fontWeight: 800, lineHeight: 1 }}>1 минута</div>
        <div style={{ fontSize: 30, fontWeight: 500, color: "#6b655b", marginTop: 8 }}>маленький отрезок для нейронки</div>
      </Card3D>
      <Card3D at={t.site} x={360} y={130} z={60} ry={-12} w={740} h={380} idx={2} accent="#141210">
        <div style={{ display: "flex", gap: 8, marginBottom: 12 }}>
          {[RED, "#FEBC2E", GREEN].map((c) => (
            <div key={c} style={{ width: 14, height: 14, borderRadius: 7, background: c }} />
          ))}
        </div>
        <div
          style={{
            height: 190,
            borderRadius: 14,
            background: "linear-gradient(135deg,#141210,#EC7AB2)",
            border: "4px solid #fff",
            boxShadow: `0 0 ${24 + 20 * prog(s, t.screen, t.screen + 0.4)}px #141210`,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: 42,
            fontWeight: 800,
          }}
        >
          первый экран сайта
        </div>
        <div style={{ display: "flex", gap: 10, marginTop: 14, opacity: 0.55 }}>
          {[0, 1, 2].map((i) => (
            <div key={i} style={{ flex: 1, height: 64, borderRadius: 10, background: "rgba(20,18,16,.2)" }} />
          ))}
        </div>
        <div style={{ fontSize: 28, fontWeight: 700, marginTop: 12, color: "#6b655b" }}>по нему монтируем все остальные</div>
      </Card3D>
    </Stage>
  );
};

// правило 2: вырезаем паузы и взгляд вниз
const Wave: React.FC<{ at: number; cut: number }> = ({ at, cut }) => {
  const { s } = useT();
  const bars = Array.from({ length: 56 }, (_, i) => {
    const gap = (i >= 10 && i < 18) || (i >= 30 && i < 38) || (i >= 46 && i < 50);
    const h = gap ? 8 : 30 + ((Math.sin(i * 12.9898) * 43758.5453) % 1 + 1) % 1 * 90;
    return { gap, h };
  });
  const k = prog(s, cut, cut + 0.8);
  return (
    <div style={{ display: "flex", gap: 5, alignItems: "center", height: 150 }}>
      {bars.map((b, i) => {
        const p = prog(s, at + i * 0.012, at + i * 0.012 + 0.2);
        const w = b.gap ? 14 * (1 - k) : 14;
        return (
          <div
            key={i}
            style={{
              width: w,
              marginRight: b.gap ? -5 * k : 0,
              height: b.h,
              borderRadius: 7,
              background: b.gap ? RED : "#8d8478",
              opacity: p * (b.gap ? 1 - k * 0.9 : 1),
            }}
          />
        );
      })}
    </div>
  );
};

export const Rule2: React.FC<{ t: Record<string, number>; end: number }> = ({ t, end }) => {
  const { f, fps } = useT();
  const snip = spring({ frame: f - t.cut * fps, fps, config: { damping: 9 } });
  return (
    <Stage t0={t.stage} t1={end}>
      <Card3D at={t.stage} x={0} y={-170} z={0} ry={-6} w={1300} h={260} idx={0} accent={RED}>
        <div style={{ fontSize: 30, fontWeight: 500, color: "#6b655b", marginBottom: 6 }}>звук записи</div>
        <Wave at={t.stage} cut={t.cut} />
      </Card3D>
      <Card3D at={t.cut} x={-380} y={190} z={140} ry={12} w={560} h={200} idx={1} accent={RED}>
        <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
          <div style={{ fontFamily: EMOJI, fontSize: 86, transform: `rotate(${snip * -20}deg)` }}>✂️</div>
          <div style={{ fontSize: 56, fontWeight: 800, lineHeight: 1 }}>паузы вон</div>
        </div>
      </Card3D>
      <Card3D at={t.down} x={340} y={200} z={80} ry={-12} w={640} h={200} idx={2} accent={ORANGE}>
        <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
          <div style={{ fontFamily: EMOJI, fontSize: 80 }}>👀</div>
          <div>
            <div style={{ fontSize: 30, fontWeight: 500, color: "#6b655b" }}>и взгляд вниз в экран</div>
            <div style={{ fontSize: 48, fontWeight: 800 }}>
              <Sel at={t.down + 0.3}>вырезаем</Sel>
            </div>
          </div>
        </div>
      </Card3D>
    </Stage>
  );
};

// правило 3: хук собираем из лучших частей
export const Rule3: React.FC<{ t: Record<string, number>; end: number }> = ({ t, end }) => {
  const { s } = useT();
  const fly = prog(s, t.best, t.best + 0.9);
  const lit = [6, 15, 24];
  return (
    <Stage t0={t.stage} t1={end}>
      <Card3D at={t.stage} x={0} y={-60} z={-30} ry={0} w={1400} h={190} idx={0} accent={ORANGE}>
        <div style={{ fontSize: 30, fontWeight: 500, color: "#6b655b", marginBottom: 14 }}>вся запись</div>
        <Strip n={36} lit={lit} at={t.stage} pulse={prog(s, t.hook, t.hook + 0.3)} />
      </Card3D>
      <Card3D at={t.hook} x={-400} y={-300} z={140} ry={10} w={540} h={170} idx={1} accent={ORANGE}>
        <div style={{ fontSize: 30, fontWeight: 500, color: "#6b655b" }}>начало ролика</div>
        <div style={{ fontSize: 66, fontWeight: 800 }}>
          <span style={{ fontFamily: EMOJI }}>🪝</span> Хук
        </div>
      </Card3D>
      {lit.map((i, k) => (
        <Card3D
          key={i}
          at={t.best + k * 0.15}
          x={interpolate(fly, [0, 1], [-640 + i * 38, -380 + k * 280])}
          y={interpolate(fly, [0, 1], [-60, 250])}
          z={60}
          ry={0}
          w={250}
          h={110}
          idx={k + 3}
          accent={ORANGE}
        >
          <div style={{ fontSize: 34, fontWeight: 800 }}>лучшее #{k + 1}</div>
        </Card3D>
      ))}
      <Card3D at={t.notstart} x={420} y={250} z={100} ry={-12} w={640} h={150} idx={7} accent={RED}>
        <div style={{ fontSize: 42, fontWeight: 800 }}>
          не с самого <span style={{ textDecoration: "line-through", textDecorationColor: RED }}>начала</span>
        </div>
      </Card3D>
    </Stage>
  );
};

// правило 4: титры только на ключевых мыслях
export const Rule4: React.FC<{ t: Record<string, number>; end: number }> = ({ t, end }) => {
  const { s } = useT();
  const words = ["мы", "ставим", "только", "на", "самых", "ключевых", "мыслях"];
  return (
    <Stage t0={t.stage} t1={end}>
      <Card3D at={t.stage} x={0} y={-30} z={20} ry={-8} w={1100} h={330} idx={0} accent="#141210">
        <div style={{ display: "flex", flexWrap: "wrap", gap: "10px 16px", fontSize: 52, fontWeight: 700 }}>
          {words.map((w, i) => {
            const key = w === "ключевых" || w === "мыслях";
            return (
              <span key={i} style={{ opacity: key ? 1 : 0.35 }}>
                {key ? <Sel at={t.key + (w === "мыслях" ? 0.35 : 0)}>{w}</Sel> : w}
              </span>
            );
          })}
        </div>
        <div style={{ fontSize: 30, fontWeight: 500, color: "#6b655b", marginTop: 26, opacity: prog(s, t.key, t.key + 0.4) }}>
          титры — точечно, а не сплошным текстом
        </div>
      </Card3D>
      <Card3D at={t.stage + 0.2} x={-430} y={260} z={140} ry={14} w={420} h={130} idx={1} accent={RED}>
        <div style={{ fontSize: 34, fontWeight: 700 }}>
          <span style={{ fontFamily: EMOJI }}>🚫</span> сплошные субтитры
        </div>
      </Card3D>
    </Stage>
  );
};

// правило 5: платное только после моего «да»
export const Rule5: React.FC<{ t: Record<string, number>; end: number }> = ({ t, end }) => {
  const { f, fps, s } = useT();
  const yes = spring({ frame: f - t.yes * fps, fps, config: { damping: 8, stiffness: 120 } });
  const burn = prog(s, t.burn, t.burn + 0.5);
  return (
    <Stage t0={t.stage} t1={end}>
      <Card3D at={t.stage} x={-330} y={-60} z={60} ry={14} w={700} h={330} idx={0} accent={ORANGE}>
        <div style={{ fontSize: 32, fontWeight: 500, color: "#6b655b" }}>платная генерация</div>
        <div
          style={{
            marginTop: 16,
            background: "#EFE7D6",
            borderRadius: 24,
            padding: "26px 30px",
            fontSize: 46,
            fontWeight: 800,
            opacity: 1 - yes * 0.1,
          }}
        >
          Сгенерировать
        </div>
        <div style={{ fontSize: 36, fontWeight: 700, marginTop: 18, color: ORANGE }}>
          <span style={{ fontFamily: EMOJI }}>🪙</span> кредиты
        </div>
      </Card3D>
      <Card3D at={t.wait} x={390} y={-110} z={150} ry={-12} w={560} h={260} idx={1} accent={RED}>
        <div style={{ fontFamily: EMOJI, fontSize: 90, lineHeight: 1 }}>✋</div>
        <div style={{ fontSize: 42, fontWeight: 800, marginTop: 8 }}>стоп, пока я не скажу</div>
      </Card3D>
      <Card3D at={t.yes} x={380} y={200} z={220} ry={-10} w={460} h={190} idx={2} accent={GREEN}>
        <div style={{ transform: `scale(${0.8 + 0.3 * yes})`, fontSize: 96, fontWeight: 800, color: GREEN, textAlign: "center" }}>
          ✓ Да
        </div>
      </Card3D>
      <Card3D at={t.burn} x={-340} y={270} z={110} ry={12} w={620} h={140} idx={3} accent={RED}>
        <div style={{ fontSize: 38, fontWeight: 800, transform: `translateX(${Math.sin(s * 40) * 4 * (1 - burn)}px)` }}>
          <span style={{ fontFamily: EMOJI }}>🔥</span> не сжечь кучу кредитов
        </div>
      </Card3D>
    </Stage>
  );
};

export type Overlay3Props = Props & { total?: number };

export const Overlay3: React.FC<Props> = ({ ev, faces = [] }) => (
  <FacesCtx.Provider value={faces}>
    <FontGate>
    <AbsoluteFill>
      <Head at={ev.r1.t.head} end={ev.r1.t.stage} n={1} title="Начинаем с одной минуты" />
      <Head at={ev.r2.t.head} end={ev.r2.t.stage} n={2} title="Вырезаем паузы и взгляд вниз" />
      <Head at={ev.r3.t.head} end={ev.r3.t.stage} n={3} title="Хук — из лучших частей" />
      <Head at={ev.r4.t.head} end={ev.r4.t.stage} n={4} title="Титры — точечно" />
      <Head at={ev.r5.t.head} end={ev.r5.t.stage} n={5} title="Платное — только после «да»" />
      <Rule1 t={ev.r1.t} end={ev.r1.end} />
      <Rule2 t={ev.r2.t} end={ev.r2.end} />
      <Rule3 t={ev.r3.t} end={ev.r3.end} />
      <Rule4 t={ev.r4.t} end={ev.r4.end} />
      <Rule5 t={ev.r5.t} end={ev.r5.end} />
    </AbsoluteFill>
    </FontGate>
  </FacesCtx.Provider>
);

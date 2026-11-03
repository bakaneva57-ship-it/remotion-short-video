import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, spring, staticFile, useVideoConfig } from "remotion";
import { EMOJI, prog, useT } from "./Overlay";

const FONT = 'Display, Onest, sans-serif';

// Полноэкранная графическая вставка: тёмный фон, пол-сетка, парящие объёмные карточки,
// камера медленно подъезжает. Голос и звук идут поверх как обычно.
export const Stage: React.FC<{ t0: number; t1: number; children: React.ReactNode }> = ({ t0, t1, children }) => {
  const { s } = useT();
  if (s < t0 - 0.05 || s > t1 + 0.3) return null;
  const fadeIn = prog(s, t0 - 0.05, t0 + 0.2);
  const fadeOut = 1 - prog(s, t1, t1 + 0.25);
  const camZ = interpolate(s, [t0, t1], [-60, 30], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const sway = Math.sin(s * 0.8) * 1.6;
  return (
    <AbsoluteFill style={{ opacity: Math.min(fadeIn, fadeOut), fontFamily: FONT, color: "#141210" }}>
      <AbsoluteFill
        style={{
          background: "#F6EEDF",
          backgroundImage:
            "linear-gradient(rgba(20,18,16,.07) 1.5px, transparent 1.5px), linear-gradient(90deg, rgba(20,18,16,.07) 1.5px, transparent 1.5px), radial-gradient(ellipse at 50% 45%, rgba(255,255,255,.55) 0%, rgba(246,238,223,0) 70%)",
          backgroundSize: "230px 250px, 230px 250px, 100% 100%",
          backgroundPosition: `${(s * 6) % 230}px 0, 0 0, 0 0`,
        }}
      />
      <AbsoluteFill style={{ perspective: 1800, perspectiveOrigin: "50% 50%" }}>
        <div style={{ position: "absolute", inset: 0, transformStyle: "preserve-3d", transform: `scale(1.15) translateZ(${camZ}px) rotateY(${sway}deg)` }}>
          {children}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// объёмная карточка: влетает из глубины, потом парит
export const Card3D: React.FC<{
  at: number;
  x: number;
  y: number;
  z?: number;
  ry?: number;
  w: number;
  h?: number;
  idx?: number;
  accent?: string;
  children: React.ReactNode;
}> = ({ at, x, y, z = 0, ry = 0, w, h, idx = 0, accent = "#E5352B", children }) => {
  const { f, fps, s } = useT();
  if (s < at) return null;
  const p = spring({ frame: f - at * fps, fps, config: { damping: 13, stiffness: 90, mass: 1.1 } });
  const bob = Math.sin(s * 1.8 + idx * 1.3) * 10;
  return (
    <div
      style={{
        position: "absolute",
        left: 960 - w / 2,
        top: 540 - (h ?? 200) / 2,
        width: w,
        height: h,
        opacity: Math.min(1, p * 2),
        transform: `translate3d(${x}px, ${y + bob}px, ${z - (1 - p) * 1800}px) rotateY(${ry + (1 - p) * 40}deg) rotateX(${(1 - p) * -12}deg)`,
        transformStyle: "preserve-3d",
        background: "#FFFDF6",
        borderRadius: 28,
        border: "4px solid #141210",
        boxShadow: `12px 12px 0 ${accent}, 0 40px 70px rgba(20,18,16,.18)`,
        padding: 28,
        color: "#141210",
        overflow: "hidden",
      }}
    >
      {children}
    </div>
  );
};

export const Glyph: React.FC<{ children: string; size?: number }> = ({ children, size = 96 }) => (
  <div style={{ fontFamily: EMOJI, fontSize: size, lineHeight: 1, filter: "drop-shadow(0 12px 18px rgba(0,0,0,.5))" }}>
    {children}
  </div>
);

// Сцена 1: чужой ролик → нейронка → части → приёмы → повторяем
export const FlowScene: React.FC<{ t: Record<string, number>; end: number }> = ({ t, end }) => (
  <Stage t0={t.video - 0.3} t1={end}>
    <Card3D at={t.video} x={-330} y={-60} z={0} ry={14} w={760} idx={0} accent="#E5352B">
      <Img src={staticFile("yt/ref-davinci.jpg")} style={{ width: "100%", borderRadius: 18, display: "block" }} />
      <div style={{ fontSize: 30, fontWeight: 800, marginTop: 14 }}>
        <span style={{ fontFamily: EMOJI }}>▶️</span> Чужой ролик с YouTube
      </div>
    </Card3D>
    <Card3D at={t.ai} x={-10} y={-270} z={-160} ry={10} w={430} h={280} idx={1} accent="#EC7AB2">
      <Glyph>🧠</Glyph>
      <div style={{ fontSize: 44, fontWeight: 800, marginTop: 14 }}>Нейронка</div>
    </Card3D>
    <Card3D at={t.parts} x={390} y={-20} z={-320} ry={-10} w={450} h={290} idx={2} accent="#12975B">
      <Glyph>🧩</Glyph>
      <div style={{ fontSize: 44, fontWeight: 800, marginTop: 14 }}>Разобрать на части</div>
    </Card3D>
    <Card3D at={t.mech} x={690} y={-330} z={-520} ry={-18} w={450} h={290} idx={3} accent="#E5352B">
      <Glyph>🎯</Glyph>
      <div style={{ fontSize: 44, fontWeight: 800, marginTop: 14 }}>Приёмы автора</div>
    </Card3D>
    <Card3D at={t.repeat} x={40} y={330} z={120} ry={0} w={860} h={160} idx={4} accent="#141210">
      <div style={{ fontSize: 64, fontWeight: 800, textAlign: "center" }}>
        <span style={{ fontFamily: EMOJI }}>🔁</span> Повторяем у себя
      </div>
    </Card3D>
  </Stage>
);

// Сцена 2: монтажёр и режиссёр
export const RolesScene: React.FC<{ edit: number; dir: number; end: number }> = ({ edit, dir, end }) => (
  <Stage t0={edit - 0.3} t1={end}>
    <Card3D at={edit} x={-360} y={-190} z={-80} ry={16} w={820} h={320} idx={0} accent="#EC7AB2">
      <div style={{ display: "flex", alignItems: "center", gap: 28 }}>
        <Glyph size={120}>🤖</Glyph>
        <div>
          <div style={{ fontSize: 34, fontWeight: 500, color: "#6b655b" }}>ИИ — теперь мой</div>
          <div style={{ fontSize: 92, fontWeight: 800 }}>монтажёр</div>
        </div>
      </div>
    </Card3D>
    <Card3D at={dir} x={260} y={150} z={140} ry={-14} w={960} h={340} idx={1} accent="#12975B">
      <div style={{ display: "flex", alignItems: "center", gap: 28 }}>
        <Glyph size={120}>🎬</Glyph>
        <div>
          <div style={{ fontSize: 34, fontWeight: 500, color: "#6b655b" }}>а я остаюсь</div>
          <div style={{ fontSize: 88, fontWeight: 800 }}>режиссёром</div>
        </div>
      </div>
    </Card3D>
  </Stage>
);

// ---------- новые сцены: мемы, кнопка, заголовок ----------

const Meme: React.FC<{ file: string; w: number; at: number }> = ({ file, w, at }) => {
  const { fps } = useVideoConfig();
  return (
    <div style={{ borderRadius: 22, overflow: "hidden", lineHeight: 0, width: w }}>
      <Sequence from={Math.round(at * fps)} layout="none">
        <OffthreadVideo src={staticFile(`yt/memes/${file}`)} muted style={{ width: "100%", display: "block" }} />
      </Sequence>
    </div>
  );
};

// мем на всю сцену: карточка влетает из глубины, подпись по смыслу
export const MemeStage: React.FC<{
  t0: number;
  t1: number;
  file: string;
  caption: string;
  w?: number;
  ry?: number;
  accent?: string;
}> = ({ t0, t1, file, caption, w = 760, ry = -10, accent = "#E5352B" }) => (
  <Stage t0={t0} t1={t1}>
    <Card3D at={t0} x={0} y={-60} z={40} ry={ry} w={w + 56} idx={0} accent={accent}>
      <Meme file={file} w={w} at={t0} />
    </Card3D>
    <Card3D at={t0 + 0.12} x={-20} y={300} z={160} ry={0} w={900} h={130} idx={2} accent={accent}>
      <div style={{ fontSize: 60, fontWeight: 800, textAlign: "center" }}>{caption}</div>
    </Card3D>
  </Stage>
);

// сцена «кнопки нет»: типографика на весь кадр, без шаблонной кнопки
export const ButtonScene: React.FC<{ t: Record<string, number>; end: number }> = ({ t, end }) => {
  const { f, fps, s } = useT();
  const pop = (at: number, damp = 11) => spring({ frame: f - at * fps, fps, config: { damping: damp, stiffness: 130 } });
  const p1 = pop(t.say);
  const strike = prog(s, t.no - 0.05, t.no + 0.3);
  const p2 = pop(t.no, 9);
  const shake = s > t.no && s < t.no + 0.35 ? Math.sin(s * 90) * 7 : 0;
  const p3 = prog(s, t.instead, t.instead + 0.35);
  return (
    <Stage t0={t.say - 0.2} t1={end}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 170, textAlign: "center", transform: "translateZ(40px)" }}>
        <div
          style={{
            display: "inline-block",
            position: "relative",
            fontSize: 190,
            fontWeight: 800,
            lineHeight: 1,
            opacity: p1,
            transform: `translateY(${(1 - p1) * 60}px) scale(${0.85 + 0.15 * p1})`,
          }}
        >
          «Одна кнопка»
          <div style={{ position: "absolute", left: -20, right: -20, top: "54%", height: 18, background: "#E5352B", transformOrigin: "left", transform: `scaleX(${strike}) rotate(-2deg)` }} />
        </div>
      </div>
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 395,
          textAlign: "center",
          fontSize: 360,
          fontWeight: 800,
          lineHeight: 0.95,
          opacity: p2,
          transform: `translateZ(120px) translateX(${shake}px) scale(${1.7 - 0.7 * p2}) rotate(${(1 - p2) * -4}deg)`,
        }}
      >
        Кнопки <span style={{ color: "#E5352B" }}>нет</span>
      </div>
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 830,
          textAlign: "center",
          fontSize: 64,
          fontWeight: 500,
          opacity: p3,
          transform: `translateY(${(1 - p3) * 24}px)`,
        }}
      >
        но вот что есть вместо неё
      </div>
      <Card3D at={t.no + 0.25} x={640} y={300} z={80} ry={-10} w={340} idx={3} accent="#EC7AB2">
        <Meme file="f_travolta.mp4" w={284} at={t.no + 0.25} />
      </Card3D>
    </Stage>
  );
};

// заголовок блока на всю сцену
export const TitleStage: React.FC<{ t0: number; t1: number; icon: string; title: string; sub?: string }> = ({
  t0,
  t1,
  icon,
  title,
  sub,
}) => (
  <Stage t0={t0} t1={t1}>
    <Card3D at={t0} x={0} y={-30} z={60} ry={-8} w={1000} h={380} idx={0} accent="#E5352B">
      <div style={{ display: "flex", alignItems: "center", gap: 36 }}>
        <Glyph size={190}>{icon}</Glyph>
        <div>
          <div style={{ fontSize: 130, fontWeight: 800, lineHeight: 1 }}>{title}</div>
          {sub && <div style={{ fontSize: 44, fontWeight: 500, color: "#6b655b", marginTop: 12 }}>{sub}</div>}
        </div>
      </div>
    </Card3D>
  </Stage>
);

// Сцена «Раньше»: футажи про ручной монтаж идут параллельно со списком шагов
export const BeforeScene: React.FC<{ t: Record<string, number>; end: number }> = ({ t, end }) => {
  const { f, fps, s } = useT();
  const clips = ["b1.mp4", "b2.mp4", "b3.jpg"];
  const span = (end - t.head) / clips.length;
  const items: [string, string, number][] = [
    ["🎥", "Съёмка", t.shoot],
    ["✂️", "CapCut", t.capcut],
    ["💬", "Субтитры", t.subs],
    ["🎞️", "Нарезка", t.cut],
    ["🧩", "Вставки", t.inserts],
  ];
  const strike = spring({ frame: f - t.time * fps, fps, config: { damping: 20 } });
  return (
    <Stage t0={t.head - 0.1} t1={end}>
      {clips.map((c, i) => {
        const a = t.head + i * span;
        return (
          <Card3D key={c} at={a} x={-290} y={-20 + i * 12} z={20 - i * 30} ry={14 - i * 6} w={900} idx={i} accent="#E5352B">
            {s < a + span + 0.25 && (
              <div style={{ borderRadius: 20, overflow: "hidden", lineHeight: 0 }}>
                {c.endsWith(".jpg") ? (
                  <Img
                    src={staticFile(`yt/stock/${c}`)}
                    style={{ width: "100%", display: "block", transform: `scale(${1 + 0.06 * prog(s, a, a + span)})` }}
                  />
                ) : (
                  <Sequence from={Math.round(a * fps)} layout="none">
                    <OffthreadVideo src={staticFile(`yt/stock/${c}`)} muted style={{ width: "100%", display: "block" }} />
                  </Sequence>
                )}
              </div>
            )}
          </Card3D>
        );
      })}
      <Card3D at={t.head} x={520} y={-190} z={-60} ry={-14} w={560} idx={5} accent="#141210">
        <div style={{ fontSize: 44, fontWeight: 800, color: "#E5352B", marginBottom: 8 }}>Раньше — всё руками</div>
        {items.map(([ic, name, at]) => {
          const p = prog(s, at, at + 0.25);
          return (
            <div
              key={name}
              style={{
                display: p > 0 ? "flex" : "none",
                alignItems: "center",
                gap: 16,
                marginTop: 10,
                padding: "10px 18px",
                borderRadius: 18,
                background: "rgba(20,18,16,.1)",
                opacity: p,
                transform: `translateX(${(1 - p) * 40}px)`,
                position: "relative",
              }}
            >
              <span style={{ fontFamily: EMOJI, fontSize: 34 }}>{ic}</span>
              <span style={{ fontSize: 34, fontWeight: 700 }}>{name}</span>
              {strike > 0.02 && (
                <span
                  style={{ position: "absolute", left: 14, top: "50%", height: 4, width: `calc(${strike * 100}% - 28px)`, background: "#E5352B", borderRadius: 2 }}
                />
              )}
            </div>
          );
        })}
      </Card3D>
      <Card3D at={t.time} x={500} y={250} z={80} ry={-10} w={640} h={150} idx={6} accent="#E5352B">
        <div style={{ fontSize: 46, fontWeight: 800 }}>
          <span style={{ fontFamily: EMOJI }}>⏳</span> Уйма времени
        </div>
        <div style={{ height: 14, background: "rgba(20,18,16,.14)", borderRadius: 7, overflow: "hidden", marginTop: 16 }}>
          <div style={{ width: `${prog(s, t.time, end - 0.1) * 100}%`, height: "100%", background: "#E5352B", borderRadius: 7 }} />
        </div>
      </Card3D>
    </Stage>
  );
};

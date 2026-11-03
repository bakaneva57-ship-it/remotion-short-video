import React from "react";
import {
  interpolate,
  OffthreadVideo,
  Sequence,
  staticFile,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { useFrameAt } from "./clock";
import { SFX, Sfx, VOLUME } from "./sound";

export const CREAM = "#f6ead7";
export const MUTED = "rgba(246, 234, 215, 0.55)";
export const ORANGE = "#ff8a3d";
export const GREEN = "#34c759";

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// Стеклянная карточка в стиле интерфейса: тёмная, с тонкой рамкой, появляется и исчезает мягко.
export const GlassCard: React.FC<{
  readonly width?: number;
  readonly pad?: number;
  readonly children: React.ReactNode;
}> = ({ width = 780, pad = 34, children }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 17, stiffness: 160 } });
  const exit = interpolate(frame, [durationInFrames - 8, durationInFrames], [1, 0], clamp);

  return (
    <div
      style={{
        width,
        padding: pad,
        borderRadius: 40,
        background: "linear-gradient(160deg, rgba(46, 41, 43, 0.9), rgba(24, 21, 23, 0.86))",
        border: "1.5px solid rgba(255, 255, 255, 0.15)",
        boxShadow: "0 40px 90px rgba(0, 0, 0, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.09)",
        color: CREAM,
        fontFamily: "var(--r80-font)",
        opacity: Math.min(enter, exit),
        transform: `translateY(${(1 - enter) * 50}px) scale(${0.92 + 0.08 * enter})`,
      }}
    >
      <Sfx src={SFX.popWhoosh} volume={VOLUME.cardEnter} maxFrames={20} />
      <Sfx src={SFX.sweep} volume={VOLUME.cardSweep} maxFrames={24} />
      {children}
    </div>
  );
};

export const Title: React.FC<{ readonly children: React.ReactNode }> = ({ children }) => (
  <div style={{ fontSize: 30, fontWeight: 500, color: MUTED, marginBottom: 24, letterSpacing: "0.01em" }}>
    {children}
  </div>
);

export const Cursor: React.FC<{ readonly x: number; readonly y: number; readonly press: number }> = ({
  x,
  y,
  press,
}) => (
  <svg
    width={54}
    height={54}
    viewBox="0 0 30 30"
    style={{
      position: "absolute",
      left: x,
      top: y,
      transform: `scale(${1 - 0.12 * press})`,
      filter: "drop-shadow(0 6px 8px rgba(0,0,0,0.5))",
      zIndex: 5,
    }}
  >
    <path d="M4 2 L4 23 L9.5 18 L13 26 L16.5 24.5 L13 16.5 L21 16.5 Z" fill="#fff" stroke="#111" strokeWidth={1.4} strokeLinejoin="round" />
  </svg>
);

// "по одной кнопке": курсор жмёт кнопку, она превращается в "Готово"
export const GenerateCard: React.FC<{ readonly clickAt: number }> = ({ clickAt }) => {
  const frame = useCurrentFrame();
  const at = useFrameAt();
  const click = at(clickAt);
  const arrive = interpolate(frame, [click - 26, click - 2], [0, 1], clamp);
  const eased = 1 - Math.pow(1 - arrive, 3);
  const pressed = interpolate(frame, [click, click + 3, click + 8], [0, 1, 0], clamp);
  const done = interpolate(frame, [click + 4, click + 34], [0, 1], clamp);
  const ripple = interpolate(frame, [click, click + 16], [0, 1], clamp);

  return (
    <GlassCard>
      <Sfx src={SFX.mouseClick} volume={VOLUME.click} atFrame={click} maxFrames={12} />
      <Sfx src={SFX.toggle} volume={VOLUME.click * 0.7} atFrame={click + 34} maxFrames={14} />
      <Title>Нейросеть</Title>
      <div style={{ position: "relative", height: 150 }}>
        <div
          style={{
            position: "absolute",
            inset: 0,
            borderRadius: 75,
            background: done > 0.98 ? GREEN : `linear-gradient(135deg, #ffa24d, ${ORANGE})`,
            color: "#1b1210",
            fontSize: 50,
            fontWeight: 700,
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
            transform: `scale(${1 - 0.04 * pressed})`,
            boxShadow: `0 0 ${30 + 30 * pressed}px rgba(255, 138, 61, 0.35)`,
          }}
        >
          {done > 0.98 ? "Готово ✓" : "Создать видео"}
        </div>
        {ripple > 0 && ripple < 1 ? (
          <div
            style={{
              position: "absolute",
              left: "50%",
              top: "50%",
              width: 320 * ripple,
              height: 320 * ripple,
              marginLeft: -160 * ripple,
              marginTop: -160 * ripple,
              borderRadius: "50%",
              border: "4px solid rgba(255, 255, 255, 0.6)",
              opacity: 1 - ripple,
            }}
          />
        ) : null}
        <Cursor x={560 - 320 * (1 - eased)} y={60 + 140 * (1 - eased)} press={pressed} />
      </div>
      <div style={{ height: 14, borderRadius: 7, backgroundColor: "rgba(255,255,255,0.1)", marginTop: 30, overflow: "hidden" }}>
        <div style={{ width: `${done * 100}%`, height: "100%", backgroundColor: GREEN, borderRadius: 7 }} />
      </div>
    </GlassCard>
  );
};

const AVATARS = [
  { label: "идеи", color: "#ff8a3d" },
  { label: "текст", color: "#5ac8fa" },
  { label: "картинки", color: "#bf5af2" },
  { label: "видео", color: "#34c759" },
] as const;

// "сотрудник или команда сотрудников": сначала один, потом вся команда
export const TeamCard: React.FC<{ readonly teamAt: number }> = ({ teamAt }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const at = useFrameAt();
  const switchFrame = at(teamAt);
  const team = frame >= switchFrame;

  return (
    <GlassCard>
      <Sfx src={SFX.popWhoosh} volume={VOLUME.cardEnter} atFrame={switchFrame} maxFrames={20} />
      <Title>{team ? "ИИ: команда" : "ИИ: сотрудник"}</Title>
      <div style={{ display: "flex", gap: 26, justifyContent: "space-between", alignItems: "flex-end" }}>
        {AVATARS.map((avatar, i) => {
          const shown = i === 0 ? 1 : spring({ frame: frame - switchFrame - i * 5, fps, config: { damping: 13, stiffness: 190 } });
          return (
            <div key={avatar.label} style={{ textAlign: "center", opacity: Math.min(1, shown * 1.3), transform: `scale(${0.6 + 0.4 * shown})` }}>
              <div
                style={{
                  width: 130,
                  height: 130,
                  borderRadius: 65,
                  background: `linear-gradient(145deg, ${avatar.color}, rgba(0,0,0,0.35))`,
                  boxShadow: `0 0 30px ${avatar.color}55`,
                  display: "flex",
                  justifyContent: "center",
                  alignItems: "center",
                  fontSize: 52,
                  fontWeight: 700,
                  color: "#fff",
                }}
              >
                {i === 0 && !team ? "ИИ" : avatar.label.charAt(0).toUpperCase()}
              </div>
              <div style={{ fontSize: 28, color: MUTED, marginTop: 12 }}>{avatar.label}</div>
            </div>
          );
        })}
      </div>
    </GlassCard>
  );
};

const CHANNELS = ["биты", "барабан", "гитара", "вокал"] as const;
const BASE_LEVEL = [0.62, 0.8, 0.7, 0.55] as const;

// Микшер из четырёх каналов: каналы загораются по очереди, а когда "не умеешь управлять" — перегруз
export const MixerCard: React.FC<{
  readonly activeAt: readonly (readonly [number, number])[];
  readonly chaosAt: number;
}> = ({ activeAt, chaosAt }) => {
  const frame = useCurrentFrame();
  const at = useFrameAt();
  const chaos = frame >= at(chaosAt);
  const chaosProgress = interpolate(frame, [at(chaosAt), at(chaosAt) + 12], [0, 1], clamp);

  return (
    <GlassCard>
      <Sfx src={SFX.alert} volume={VOLUME.alert} atFrame={at(chaosAt)} maxFrames={30} />
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <Title>Микшер</Title>
        <div
          style={{
            padding: "6px 22px",
            borderRadius: 999,
            fontSize: 26,
            fontWeight: 700,
            marginBottom: 24,
            color: chaos ? "#fff" : "#1b1210",
            backgroundColor: chaos ? "#ff453a" : GREEN,
          }}
        >
          {chaos ? "перегруз" : "в норме"}
        </div>
      </div>
      <div style={{ display: "flex", gap: 22 }}>
        {CHANNELS.map((name, i) => {
          const active = activeAt[i] !== undefined && frame >= at(activeAt[i][0]) && frame < at(activeAt[i][1]);
          const calm = BASE_LEVEL[i] + 0.06 * Math.sin(frame * 0.3 + i * 2) + (active ? 0.12 : 0);
          const wild = 0.5 + 0.45 * Math.sin(frame * (0.55 + i * 0.17) + i * 1.7) * Math.sin(frame * 0.21 + i);
          const level = Math.max(0.08, Math.min(1, calm * (1 - chaosProgress) + wild * chaosProgress));
          return (
            <div key={name} style={{ flex: 1, textAlign: "center" }}>
              <div
                style={{
                  height: 200,
                  borderRadius: 24,
                  backgroundColor: "rgba(255,255,255,0.08)",
                  position: "relative",
                  overflow: "hidden",
                  border: active ? `2px solid ${ORANGE}` : "2px solid transparent",
                  boxShadow: active ? "0 0 30px rgba(255, 138, 61, 0.45)" : "none",
                }}
              >
                <div
                  style={{
                    position: "absolute",
                    left: 0,
                    right: 0,
                    bottom: 0,
                    height: `${level * 100}%`,
                    background: chaos ? "linear-gradient(0deg, #ff453a, #ffb199)" : `linear-gradient(0deg, ${ORANGE}, #ffd3a8)`,
                    opacity: active || chaos ? 1 : 0.55,
                  }}
                />
              </div>
              <div style={{ fontSize: 28, marginTop: 12, color: active ? CREAM : MUTED }}>{name}</div>
            </div>
          );
        })}
      </div>
    </GlassCard>
  );
};

// "нейронка выдаст картинку, но вкус и смысл твои": запрос, результат и две подсвечивающиеся метки
export const PromptCard: React.FC<{ readonly tasteAt: number; readonly meaningAt: number }> = ({
  tasteAt,
  meaningAt,
}) => {
  const frame = useCurrentFrame();
  const at = useFrameAt();
  const shimmer = (frame * 9) % 900;
  const chips = [
    { label: "вкус", on: frame >= at(tasteAt) },
    { label: "смысл", on: frame >= at(meaningAt) },
  ];

  return (
    <GlassCard>
      <Sfx src={SFX.click} volume={VOLUME.click} atFrame={at(tasteAt)} maxFrames={10} />
      <Sfx src={SFX.click} volume={VOLUME.click} atFrame={at(meaningAt)} maxFrames={10} />
      <div
        style={{
          alignSelf: "flex-end",
          marginLeft: "auto",
          width: "fit-content",
          padding: "14px 28px",
          borderRadius: 28,
          backgroundColor: "rgba(255,255,255,0.12)",
          fontSize: 32,
          marginBottom: 22,
        }}
      >
        нарисуй красивую картинку
      </div>
      <div
        style={{
          position: "relative",
          height: 230,
          borderRadius: 28,
          overflow: "hidden",
          background:
            "radial-gradient(circle at 25% 35%, #ff8a3d 0%, transparent 45%), radial-gradient(circle at 75% 60%, #7a5cff 0%, transparent 50%), #2a2429",
        }}
      >
        <div
          style={{
            position: "absolute",
            top: 0,
            bottom: 0,
            left: shimmer - 200,
            width: 120,
            background: "linear-gradient(90deg, transparent, rgba(255,255,255,0.28), transparent)",
            transform: "skewX(-20deg)",
          }}
        />
      </div>
      <div style={{ display: "flex", gap: 16, marginTop: 22 }}>
        {chips.map((chip) => (
          <div
            key={chip.label}
            style={{
              padding: "10px 30px",
              borderRadius: 999,
              fontSize: 34,
              fontWeight: 700,
              color: chip.on ? "#1b1210" : MUTED,
              backgroundColor: chip.on ? "#ffd3a8" : "rgba(255,255,255,0.1)",
              boxShadow: chip.on ? "0 0 30px rgba(255, 211, 168, 0.55)" : "none",
            }}
          >
            {chip.label}
          </div>
        ))}
      </div>
    </GlassCard>
  );
};

// "получается херня и непонятно почему": уведомление об ошибке, вздрагивает
export const ErrorCard: React.FC<{ readonly shakeAt: number }> = ({ shakeAt }) => {
  const frame = useCurrentFrame();
  const at = useFrameAt();
  const t = frame - at(shakeAt);
  const shake = t >= 0 && t < 18 ? Math.sin(t * 1.9) * (18 - t) * 0.9 : 0;

  return (
    <div style={{ transform: `translateX(${shake}px)` }}>
      <GlassCard>
        <Sfx src={SFX.alert} volume={VOLUME.alert} atFrame={at(shakeAt)} maxFrames={30} />
        <div style={{ display: "flex", alignItems: "center", gap: 26 }}>
          <div
            style={{
              width: 96,
              height: 96,
              borderRadius: 48,
              backgroundColor: "#ff9f0a",
              color: "#1b1210",
              fontSize: 64,
              fontWeight: 700,
              display: "flex",
              justifyContent: "center",
              alignItems: "center",
              flexShrink: 0,
            }}
          >
            !
          </div>
          <div>
            <div style={{ fontSize: 44, fontWeight: 700 }}>Что-то пошло не так</div>
            <div style={{ fontSize: 30, color: MUTED, marginTop: 6 }}>результат совсем не тот</div>
          </div>
        </div>
      </GlassCard>
    </div>
  );
};

const BUTTON_GLYPHS = ["▶", "✦", "↻", "♪", "⚙", "✂", "★", "⌘"] as const;
const BUTTON_ORDER = [1, 5, 2, 6, 3] as const;

// "тыкать на кнопки": курсор перескакивает по кнопкам
export const ButtonsCard: React.FC<{ readonly clicksAt: readonly number[] }> = ({ clicksAt }) => {
  const frame = useCurrentFrame();
  const at = useFrameAt();
  const COLS = 4;
  const CELL = 150;
  const GAP = 22;

  let current = -1;
  for (let i = 0; i < clicksAt.length; i++) {
    if (frame >= at(clicksAt[i])) {
      current = i;
    }
  }
  const targetIndex = current >= 0 ? BUTTON_ORDER[current] : 0;
  const targetX = (targetIndex % COLS) * (CELL + GAP) + CELL / 2 - 8;
  const targetY = Math.floor(targetIndex / COLS) * (CELL + GAP) + CELL / 2 - 4;
  const sinceClick = current >= 0 ? frame - at(clicksAt[current]) : 99;
  const press = interpolate(sinceClick, [0, 3, 9], [0, 1, 0], clamp);

  return (
    <GlassCard>
      {clicksAt.map((clickAt) => (
        <Sfx key={clickAt} src={SFX.mouseClick} volume={VOLUME.click} atFrame={at(clickAt)} maxFrames={12} />
      ))}
      <Title>Кнопки</Title>
      <div style={{ position: "relative", display: "grid", gridTemplateColumns: `repeat(${COLS}, ${CELL}px)`, gap: GAP }}>
        {BUTTON_GLYPHS.map((glyph, i) => {
          const hit = current >= 0 && BUTTON_ORDER[current] === i && sinceClick < 12;
          return (
            <div
              key={glyph}
              style={{
                height: CELL,
                borderRadius: 34,
                backgroundColor: hit ? ORANGE : "rgba(255,255,255,0.1)",
                color: hit ? "#1b1210" : CREAM,
                fontSize: 60,
                display: "flex",
                justifyContent: "center",
                alignItems: "center",
                transform: `scale(${hit ? 0.94 : 1})`,
                boxShadow: hit ? "0 0 36px rgba(255, 138, 61, 0.5)" : "none",
              }}
            >
              {glyph}
            </div>
          );
        })}
        <Cursor x={targetX} y={targetY} press={press} />
      </div>
    </GlassCard>
  );
};

// "умение ими управлять": ползунок плавно ведут до 90%
export const SliderCard: React.FC<{ readonly fromAt: number; readonly toAt: number }> = ({
  fromAt,
  toAt,
}) => {
  const frame = useCurrentFrame();
  const at = useFrameAt();
  const p = interpolate(frame, [at(fromAt), at(toAt)], [0.08, 0.9], clamp);
  const eased = 1 - Math.pow(1 - p, 2);

  return (
    <GlassCard>
      <Title>Управление</Title>
      <div style={{ position: "relative", height: 70, display: "flex", alignItems: "center" }}>
        <div style={{ width: "100%", height: 14, borderRadius: 7, backgroundColor: "rgba(255,255,255,0.12)" }} />
        <div style={{ position: "absolute", left: 0, width: `${eased * 100}%`, height: 14, borderRadius: 7, background: `linear-gradient(90deg, #ffd3a8, ${ORANGE})` }} />
        <div
          style={{
            position: "absolute",
            left: `calc(${eased * 100}% - 70px)`,
            padding: "10px 24px",
            borderRadius: 999,
            backgroundColor: "#f6ead7",
            color: "#1b1210",
            fontSize: 34,
            fontWeight: 700,
            boxShadow: "0 0 30px rgba(255, 214, 160, 0.5)",
          }}
        >
          {Math.round(eased * 100)}%
        </div>
      </div>
    </GlassCard>
  );
};

// "читай описание": переключатель включается
export const ToggleCard: React.FC<{ readonly onAt: number }> = ({ onAt }) => {
  const frame = useCurrentFrame();
  const at = useFrameAt();
  const p = interpolate(frame, [at(onAt), at(onAt) + 8], [0, 1], clamp);

  return (
    <GlassCard>
      <Sfx src={SFX.toggle} volume={VOLUME.click} atFrame={at(onAt)} maxFrames={14} />
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <div style={{ fontSize: 46, fontWeight: 700 }}>Читай описание</div>
          <div style={{ fontSize: 28, color: MUTED, marginTop: 6 }}>там всё про обучение</div>
        </div>
        <div
          style={{
            width: 140,
            height: 80,
            borderRadius: 40,
            padding: 6,
            backgroundColor: p > 0.5 ? GREEN : "rgba(255,255,255,0.18)",
            boxShadow: p > 0.5 ? "0 0 30px rgba(52, 199, 89, 0.5)" : "none",
          }}
        >
          <div style={{ width: 68, height: 68, borderRadius: 34, backgroundColor: "#fff", transform: `translateX(${p * 60}px)` }} />
        </div>
      </div>
    </GlassCard>
  );
};

export type ClipItem = {
  readonly src: string;
  readonly label: string;
  readonly fromAt: number;
};

// Видео-вставки: ролик меняется на каждом слове ("биты", "барабан", "гитара", "поёт")
export const VideoClipsCard: React.FC<{ readonly clips: readonly ClipItem[] }> = ({ clips }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const at = useFrameAt();

  let active = 0;
  for (let i = 0; i < clips.length; i++) {
    if (frame >= at(clips[i].fromAt)) {
      active = i;
    }
  }
  const sinceSwap = frame - at(clips[active].fromAt);
  const chip = spring({ frame: sinceSwap - 3, fps, config: { damping: 14, stiffness: 200 } });
  const pop = interpolate(sinceSwap, [0, 5], [1.05, 1], clamp);

  return (
    <GlassCard pad={10}>
      {clips.map((clip) => (
        <Sfx key={clip.src} src={SFX.whoosh} volume={VOLUME.whoosh} atFrame={at(clip.fromAt)} maxFrames={22} />
      ))}
      <div style={{ position: "relative", width: "100%", height: 430, borderRadius: 32, overflow: "hidden", backgroundColor: "#000" }}>
        {clips.map((clip, i) => (
          <Sequence
            key={clip.src}
            from={Math.max(0, Math.round(at(clip.fromAt)))}
            durationInFrames={Math.max(
              1,
              Math.round((i + 1 < clips.length ? at(clips[i + 1].fromAt) : at(clip.fromAt) + 90) - at(clip.fromAt)),
            )}
            layout="none"
          >
            <OffthreadVideo
              src={staticFile(clip.src)}
              // у вставок из библиотеки оставляем свой звук тихо (3%), как в регламенте: вставки не должны быть немыми
              muted={!clip.src.includes("/library/")}
              volume={VOLUME.insertAmbient}
              style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", transform: `scale(${i === active ? pop : 1})` }}
            />
          </Sequence>
        ))}
        <div
          style={{
            position: "absolute",
            left: 24,
            bottom: 22,
            padding: "10px 30px",
            borderRadius: 999,
            fontSize: 38,
            fontWeight: 700,
            color: "#1b1210",
            backgroundColor: "#ffd3a8",
            boxShadow: "0 0 30px rgba(255, 211, 168, 0.5)",
            opacity: Math.min(1, chip * 1.3),
            transform: `translateY(${(1 - chip) * 24}px)`,
          }}
        >
          {clips[active].label}
        </div>
      </div>
    </GlassCard>
  );
};

// "останутся не у дел": статус специалиста меняется с "в сети" на "не у дел"
export const StatusCard: React.FC<{ readonly offAt: number }> = ({ offAt }) => {
  const frame = useCurrentFrame();
  const at = useFrameAt();
  const off = frame >= at(offAt);
  const fade = interpolate(frame, [at(offAt), at(offAt) + 8], [0, 1], clamp);

  return (
    <GlassCard>
      <Sfx src={SFX.alert} volume={VOLUME.alert} atFrame={at(offAt)} maxFrames={30} />
      <div style={{ display: "flex", alignItems: "center", gap: 28 }}>
        <div
          style={{
            width: 120,
            height: 120,
            borderRadius: 60,
            background: "linear-gradient(145deg, #ff8a3d, #6b3a1f)",
            filter: `grayscale(${fade})`,
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
            fontSize: 52,
            fontWeight: 700,
            color: "#fff",
          }}
        >
          Я
        </div>
        <div style={{ flex: 1 }}>
          <div style={{ fontSize: 46, fontWeight: 700 }}>Специалист</div>
          <div style={{ display: "flex", alignItems: "center", gap: 14, marginTop: 10 }}>
            <div style={{ width: 22, height: 22, borderRadius: 11, backgroundColor: off ? "#ff453a" : GREEN, boxShadow: `0 0 18px ${off ? "#ff453a" : GREEN}` }} />
            <div style={{ fontSize: 34, color: off ? "#ff9d96" : MUTED }}>{off ? "не у дел" : "в деле"}</div>
          </div>
        </div>
      </div>
    </GlassCard>
  );
};

// "не замена человеку": "Замена" зачёркивается, "Помощник" отмечается
export const CompareCard: React.FC<{ readonly strikeAt: number; readonly okAt: number }> = ({
  strikeAt,
  okAt,
}) => {
  const frame = useCurrentFrame();
  const at = useFrameAt();
  const strike = interpolate(frame, [at(strikeAt), at(strikeAt) + 10], [0, 1], clamp);
  const ok = interpolate(frame, [at(okAt), at(okAt) + 8], [0, 1], clamp);

  return (
    <GlassCard>
      <Sfx src={SFX.click} volume={VOLUME.click} atFrame={at(strikeAt)} maxFrames={10} />
      <Sfx src={SFX.toggle} volume={VOLUME.click * 0.7} atFrame={at(okAt)} maxFrames={14} />
      <div style={{ position: "relative", display: "inline-block", marginBottom: 26 }}>
        <div style={{ fontSize: 60, fontWeight: 700, color: strike > 0.5 ? MUTED : CREAM }}>ИИ заменит человека</div>
        <div style={{ position: "absolute", left: 0, top: "52%", height: 8, width: `${strike * 100}%`, borderRadius: 4, backgroundColor: "#ff453a" }} />
      </div>
      <div style={{ display: "flex", alignItems: "center", gap: 20, opacity: 0.35 + 0.65 * ok }}>
        <div
          style={{
            width: 62,
            height: 62,
            borderRadius: 31,
            backgroundColor: ok > 0.5 ? GREEN : "rgba(255,255,255,0.15)",
            color: "#1b1210",
            fontSize: 40,
            fontWeight: 700,
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
          }}
        >
          {ok > 0.5 ? "✓" : ""}
        </div>
        <div style={{ fontSize: 60, fontWeight: 700 }}>ИИ — сотрудник</div>
      </div>
    </GlassCard>
  );
};

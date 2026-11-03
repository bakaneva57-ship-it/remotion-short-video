import React from "react";
import { AbsoluteFill, Audio, OffthreadVideo, Sequence, staticFile, useCurrentFrame, interpolate } from "remotion";
import { REEL_FONT } from "../reel80/font";

// «Почему в лифте пропадает связь?»: один непрерывный рендер из Blender (blender/lift/build_set.py + build_anim.py,
// ~/Movies/lift-work/scenes/lift.blend). Подписи как в Vibe-reel: фраза целиком сверху, ключевые слова синие.
// Озвучка — голос пользователя (voice/v3, 3 файла подряд), тайминг фраз по GigaAM — voice/v3/dur.json.
const FPS = 30;
const BLUE = "#4FA3FF";

type Line = { voice: string; start: number; sec: number; text: string; hl: string[] };
const LINES: Line[] = [
  { voice: "01", start: 0.0, sec: 4.49, text: "Замечала, что в лифте связь часто пропадает? Дело не обязательно в операторе.", hl: ["лифте", "связь", "пропадает?"] },
  { voice: "02", start: 4.87, sec: 3.71, text: "Телефон связывается с ближайшей базовой станцией с помощью радиоволн.", hl: ["базовой", "станцией", "радиоволн."] },
  { voice: "03", start: 9.32, sec: 2.38, text: "Но сигналу ещё нужно добраться до телефона.", hl: ["добраться"] },
  { voice: "04", start: 12.83, sec: 2.82, text: "А лифт окружён металлическими конструкциями.", hl: ["металлическими", "конструкциями."] },
  { voice: "05", start: 15.84, sec: 6.01, text: "Они могут отражать и ослаблять радиосигнал, а сама шахта и стены дополнительно мешают его распространению.", hl: ["отражать", "ослаблять", "шахта"] },
  { voice: "06", start: 22.79, sec: 6.95, text: "Поэтому внутри кабины сигнал может стать слишком слабым или нестабильным — особенно если вокруг толстые стены и плохое покрытие снаружи.", hl: ["слабым", "нестабильным", "толстые", "стены"] },
  { voice: "07", start: 31.75, sec: 3.55, text: "Вот почему связь иногда возвращается сразу, как только двери открываются.", hl: ["возвращается", "двери", "открываются."] },
  { voice: "08", start: 36.03, sec: 4.15, text: "Лифт не блокирует сигнал магически — просто радиоволнам становится труднее пройти.", hl: ["магически", "труднее", "пройти."] },
  { voice: "09", start: 41.41, sec: 4.0, text: "Подпишись, если хочешь больше таких роликов, и читай описание.", hl: ["Подпишись,", "описание."] },
];
export const LIFT_FRAMES = 1375;

const Caption: React.FC<{ l: Line }> = ({ l }) => {
  const f = useCurrentFrame();
  const appear = interpolate(f, [0, 5], [0, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ alignItems: "center", fontFamily: REEL_FONT }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 560, background: "linear-gradient(rgba(0,0,0,0.5), rgba(0,0,0,0.25) 55%, rgba(0,0,0,0))" }} />
      <div style={{ marginTop: 200, width: 900, textAlign: "center", fontSize: 46, fontWeight: 700, lineHeight: 1.2, color: "#fff", textShadow: "0 3px 12px rgba(0,0,0,0.85), 0 0 3px rgba(0,0,0,0.9)", opacity: appear }}>
        {l.text.split(" ").map((w, i) => (
          <span key={i} style={{ color: l.hl.indexOf(w) >= 0 ? BLUE : "#fff" }}>{w} </span>
        ))}
      </div>
    </AbsoluteFill>
  );
};

export const LiftReel: React.FC = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    {/* серую 3D-картинку делаем сочнее */}
    <OffthreadVideo src={staticFile("lift/lift.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover", filter: "saturate(1.45) contrast(1.08)" }} />
    {/* озвучка пользователя одной дорожкой (voice/v3/all.mp3), паузы её собственные */}
    <Audio src={staticFile("lift/voice/all.mp3")} />
    {LINES.map((l, i) => {
      const from = Math.round(l.start * FPS);
      const to = i + 1 < LINES.length ? Math.round(LINES[i + 1].start * FPS) : LIFT_FRAMES;
      return (
        <Sequence key={l.voice} from={from} durationInFrames={to - from}>
          <Caption l={l} />
        </Sequence>
      );
    })}
    <div style={{ position: "absolute", right: 46, top: 96, fontFamily: REEL_FONT, fontSize: 24, fontWeight: 700, color: "rgba(255,255,255,0.8)", textShadow: "0 2px 6px rgba(0,0,0,0.7)" }}>@dadaria_ai</div>
  </AbsoluteFill>
);

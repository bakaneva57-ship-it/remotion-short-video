import React from "react";
import { Audio, Sequence, staticFile } from "remotion";

// Звуки (файлы в public/assets/sfx и public/assets/music, источники в knowledge/credits.md).
export const SFX = {
  popWhoosh: "assets/sfx/pop-whoosh.mp3", // появление карточки: короткий поп
  sweep: "assets/sfx/sweep.mp3", // лёгкий свист под появление
  whoosh: "assets/sfx/whoosh.mp3", // смена видео-вставки
  alert: "assets/sfx/alert-pop.mp3", // ошибка / перегруз
  zoom: "assets/sfx/zoom.mp3", // чёрно-белое "втягивание"
  click: "assets/sfx/click.wav", // клик по метке
  mouseClick: "assets/sfx/mouseclick.wav", // нажатие кнопки курсором
  toggle: "assets/sfx/switch.wav", // переключатель
  step: "assets/sfx/step.wav", // шаг (ходьба)
  stepFast: "assets/sfx/step-fast.wav", // шаг (бег)
  swish: "assets/sfx/swish.wav", // взмах/смена позы
} as const;

// Громкости: голос = 1. Подбираются на слух; меняются только здесь.
export const VOLUME = {
  cardEnter: 0.4,
  cardSweep: 0.12,
  click: 0.65,
  alert: 0.32,
  whoosh: 0.25,
  zoom: 0.3,
  music: 0.06,
  insertAmbient: 0.03, // собственный звук видео-вставок
} as const;

// Музыка на фоне (4 варианта лежат в public/assets/music/).
export const MUSIC_TRACK = "assets/music/uplifting-bass.mp3";

// Короткий звук в нужный кадр (кадры считаются от начала родительской Sequence).
export const Sfx: React.FC<{
  readonly src: string;
  readonly volume: number;
  readonly atFrame?: number;
  readonly maxFrames?: number;
}> = ({ src, volume, atFrame = 0, maxFrames = 45 }) => (
  <Sequence from={Math.max(0, Math.round(atFrame))} durationInFrames={maxFrames} layout="none">
    <Audio
      src={staticFile(src)}
      volume={(f) => volume * Math.min(1, Math.max(0, (maxFrames - f) / 6))}
    />
  </Sequence>
);

// Фоновая музыка: плавно входит в начале и затихает в конце ролика.
// dips: промежутки (в кадрах), где музыка затихает почти до нуля: на чёрно-белом/затемнении
// звук тоже "проваливается", поэтому смысловой удар слышно так же, как видно.
export const Music: React.FC<{
  readonly durationInFrames: number;
  readonly dips?: readonly (readonly [number, number])[];
  readonly track?: string;
  readonly volume?: number;
}> = ({ durationInFrames, dips = [], track = MUSIC_TRACK, volume = VOLUME.music }) => (
  <Audio
    src={staticFile(track)}
    loop
    volume={(f) => {
      const fadeIn = Math.min(1, f / 30);
      const fadeOut = Math.min(1, Math.max(0, (durationInFrames - f) / 45));
      let duck = 1;
      for (const dip of dips) {
        const ramp = Math.min(1, Math.max(0, Math.min((f - (dip[0] - 8)) / 8, (dip[1] + 8 - f) / 8)));
        duck = Math.min(duck, 1 - 0.85 * ramp);
      }
      return volume * fadeIn * fadeOut * duck;
    }}
  />
);

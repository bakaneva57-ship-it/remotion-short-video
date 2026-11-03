import React from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  Loop,
  OffthreadVideo,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { loadFont as loadCondensed } from "@remotion/google-fonts/RobotoCondensed";
import { loadFont as loadPlayfair } from "@remotion/google-fonts/PlayfairDisplay";
import { Music, SFX, Sfx } from "../reel80/sound";

// Стиль «как Ната» (docs/projects/nata/README.md): речь плашками-полосками лесенкой (оранжевая / белая),
// удар фразы крупным узким курсивом с засечками, вставки лежат на бумаге в клетку, плашки речи продолжаются над ними.
// Проба 2 (правила 28.10.2026, docs/patterns/README.md «Правила вставок и склеек»): фото не дольше 2 с, видео не дольше
// самого клипа, вставки входят и уходят плавно, кадры Жана из его оригинальных роликов, окна рядом с говорящей.
// Нарезка: scripts/make_nata_cut.py proba IMG_8827 IMG_8828 IMG_8833 IMG_8834; цвет и кожа: scripts/nata_beauty.py.
const condensed = loadCondensed("normal", { weights: ["400"], subsets: ["cyrillic", "latin"] });
const playfair = loadPlayfair("italic", { weights: ["600"], subsets: ["cyrillic", "latin"] });

export const NATA_FPS = 30;
const CUT_SEC = 27.0;
// Последняя вставка держится до конца ролика (хвост после голоса), иначе на миг мелькает говорящая
const END_SEC = CUT_SEC + 0.3;
export const NATA_PROBA_FRAMES = Math.round(END_SEC * NATA_FPS);

const ORANGE = "#F4561F";
const PAPER = "#CFCBC1";
const GRID = "rgba(120, 112, 100, 0.22)";
const GRID_STEP = 24;

// Плашки на человеке: на груди слева, лесенкой вправо; над вставкой: вверху кадра.
const BODY_TOP = 1240;
const PAPER_TOP = 250;
const PLATE_STEP_X = 56;
// Плавность: вход вставки (пружина), уход (кадров), после ухода говорящая «досаживается» из небольшого наезда.
const ENTER_FRAMES = 10;
const EXIT_FRAMES = 7;
const SETTLE_SEC = 0.4;
const SETTLE_SCALE = 0.06;

type Plate = { readonly text: string; readonly at: number; readonly white?: boolean };
type Accent = { readonly lines: readonly string[]; readonly at: number };
type Phrase = {
  readonly from: number;
  readonly to: number;
  readonly place: "body" | "paper";
  readonly plates: readonly Plate[];
  readonly accent?: Accent;
};

// Время в секундах по нарезанному файлу (слова из public/nata/proba-words.json).
const PHRASES: readonly Phrase[] = [
  { from: 0.07, to: 0.7, place: "body", plates: [{ text: "и блогер", at: 0.07 }] },
  {
    from: 0.71, to: 3.9, place: "paper",
    plates: [{ text: "за две недели набрал", at: 1.55 }, { text: "230 000 подписчиков", at: 2.51, white: true }],
    accent: { lines: ["Жан Филантроп"], at: 0.71 },
  },
  { from: 3.91, to: 5.95, place: "body", plates: [{ text: "и заскамил кучу народу", at: 4.03 }, { text: "на бабки", at: 5.23, white: true }] },
  {
    from: 6.02, to: 9.62, place: "body",
    plates: [{ text: "вот вы говорите, да,", at: 6.02, white: true }, { text: "какие способы монетизировать", at: 7.06 }, { text: "этих ИИ-аватаров?", at: 8.42, white: true }],
  },
  { from: 9.66, to: 12.3, place: "paper", plates: [{ text: "они же просто набирают охват", at: 9.66 }, { text: "и ничего не продают", at: 11.26, white: true }] },
  { from: 12.34, to: 13.98, place: "paper", plates: [{ text: "а вот Жан", at: 12.34 }, { text: "стал мемом", at: 13.1, white: true }] },
  { from: 14.02, to: 15.5, place: "body", plates: [{ text: "и продал", at: 14.02 }], accent: { lines: ["мем-коин"], at: 14.38 } },
  { from: 15.59, to: 17.95, place: "paper", plates: [{ text: "и в один момент", at: 15.59 }, { text: "рыночная капитализация достигла", at: 16.39, white: true }] },
  { from: 17.99, to: 20.05, place: "body", plates: [], accent: { lines: ["12 миллионов", "долларов"], at: 17.99 } },
  { from: 20.1, to: 21.15, place: "body", plates: [{ text: "в чём секрет?", at: 20.1 }] },
  {
    from: 21.22, to: 24.42, place: "paper",
    plates: [{ text: "странная причёска,", at: 21.22 }, { text: "манеры,", at: 22.86, white: true }, { text: "серьёзное лицо", at: 23.38 }],
  },
  { from: 24.46, to: END_SEC, place: "paper", plates: [{ text: "чувак ходит по улице", at: 24.46 }], accent: { lines: ["и боксирует", "с воздухом"], at: 25.58 } },
];

// Вставки на бумаге: одна или веер фото (новая карточка на слово, каждая не дольше 2 с без смены картинки).
// Видео-вставка не дольше самого клипа (длина клипа в комментарии).
type Item = { readonly src: string; readonly video?: boolean; readonly at: number };
type Insert = { readonly from: number; readonly to: number; readonly layout: "single" | "fan"; readonly items: readonly Item[] };

const INSERTS: readonly Insert[] = [
  { from: 0.71, to: 3.9, layout: "single", items: [{ src: "nata/v2-steps.mp4", video: true, at: 0.71 }] }, // 3,4 с
  { from: 9.66, to: 12.3, layout: "single", items: [{ src: "nata/v2-rooftop.mp4", video: true, at: 9.66 }] }, // 2,9 с
  {
    from: 12.34, to: 13.98, layout: "fan",
    items: [{ src: "nata/v2-paris.jpg", at: 12.34 }, { src: "nata/v2-show.jpg", at: 12.66 }, { src: "nata/v2-dining.jpg", at: 13.1 }],
  },
  { from: 15.59, to: 17.95, layout: "single", items: [{ src: "nata/v2-chart.mp4", video: true, at: 15.59 }] }, // 2,5 с
  {
    from: 21.22, to: 24.42, layout: "fan",
    items: [{ src: "nata/v2-hair.jpg", at: 21.22 }, { src: "nata/v2-oysters.jpg", at: 22.86 }, { src: "nata/v2-serious.jpg", at: 23.38 }],
  },
  { from: 24.46, to: END_SEC, layout: "single", items: [{ src: "nata/v2-box.mp4", video: true, at: 24.46 }] }, // 2,8 с
];

// Окна рядом с говорящей (фон не затемняем). loopFrames: короткая гифка идёт по кругу, а не застывает.
type Window = {
  readonly from: number;
  readonly to: number;
  readonly src: string;
  readonly box: { readonly left: number; readonly top: number; readonly width: number; readonly height: number };
  readonly rotate: number;
  readonly loopFrames?: number;
};

const WINDOWS: readonly Window[] = [
  // мем 320x180: показываем в 1,25 раза, не крупнее (правило качества)
  { from: 4.03, to: 5.95, src: "nata/meme-money.mp4", box: { left: 620, top: 330, width: 400, height: 225 }, rotate: 3, loopFrames: 29 },
  // оригинал Жана 720p: окно справа над плечом, на небе (лицо в этом месте x ≈ 0,4–0,6)
  { from: 8.42, to: 9.62, src: "nata/v2-indoor.mp4", box: { left: 700, top: 110, width: 330, height: 586 }, rotate: 3 }, // 1,6 с
];

// Наезд на лицо на ударе (совпадает со склейкой или с началом фразы): масштаб и точка лица в долях кадра.
const PUNCHES: readonly { readonly from: number; readonly to: number; readonly scale: number; readonly x: number; readonly y: number }[] = [
  { from: 14.02, to: 15.47, scale: 1.3, x: 0.62, y: 0.45 },
  { from: 20.07, to: 21.09, scale: 1.7, x: 0.37, y: 0.27 },
];

const exitProgress = (frame: number, duration: number) =>
  interpolate(frame, [duration - EXIT_FRAMES, duration], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

const PlateView: React.FC<{ readonly plate: Plate; readonly index: number; readonly phraseFrom: number }> = ({ plate, index, phraseFrom }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = frame - (plate.at - phraseFrom) * fps;
  if (local < 0) return null;
  const pop = spring({ frame: local, fps, config: { damping: 14, stiffness: 260 }, durationInFrames: 8 });
  return (
    <div
      style={{
        alignSelf: "flex-start",
        marginLeft: index * PLATE_STEP_X,
        marginTop: index === 0 ? 0 : 8,
        padding: "5px 16px 8px",
        background: plate.white ? "#ffffff" : ORANGE,
        color: plate.white ? ORANGE : "#ffffff",
        fontFamily: condensed.fontFamily,
        fontSize: 50,
        lineHeight: 1.1,
        whiteSpace: "nowrap",
        opacity: pop,
        transform: `scaleY(${interpolate(pop, [0, 1], [0.6, 1])})`,
        transformOrigin: "left center",
      }}
    >
      {plate.text}
    </div>
  );
};

const AccentView: React.FC<{ readonly accent: Accent; readonly phraseFrom: number; readonly shift: number }> = ({ accent, phraseFrom, shift }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = frame - (accent.at - phraseFrom) * fps;
  if (local < 0) return null;
  const pop = spring({ frame: local, fps, config: { damping: 16, stiffness: 200 }, durationInFrames: 10 });
  return (
    <div style={{ marginTop: 2, marginLeft: shift, opacity: pop, transform: `translateY(${(1 - pop) * 18}px)` }}>
      {accent.lines.map((line, i) => (
        <div
          key={line}
          style={{
            marginLeft: i * 90,
            fontFamily: playfair.fontFamily,
            fontStyle: "italic",
            fontWeight: 600,
            fontSize: 118,
            lineHeight: 0.98,
            letterSpacing: -2,
            color: "#ffffff",
            whiteSpace: "nowrap",
            transform: "scaleX(0.84)",
            transformOrigin: "left center",
            // Белые буквы с тонкой оранжевой обводкой и мягкой оранжевой тенью, как у Наты
            WebkitTextStroke: `2px ${ORANGE}`,
            paintOrder: "stroke fill",
            textShadow: `0 0 3px ${ORANGE}, 0 0 4px ${ORANGE}, 2px 4px 12px rgba(244,86,31,0.6)`,
          }}
        >
          {line}
        </div>
      ))}
    </div>
  );
};

const PhraseView: React.FC<{ readonly phrase: Phrase }> = ({ phrase }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const out = interpolate(frame, [durationInFrames - 5, durationInFrames], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <div
        style={{
          position: "absolute",
          left: 70,
          right: 40,
          top: phrase.place === "body" ? BODY_TOP : PAPER_TOP,
          display: "flex",
          flexDirection: "column",
        }}
      >
        {phrase.plates.map((plate, i) => (
          <PlateView key={plate.text} plate={plate} index={i} phraseFrom={phrase.from} />
        ))}
        {phrase.accent ? (
          <AccentView accent={phrase.accent} phraseFrom={phrase.from} shift={phrase.accent.at > phrase.from ? phrase.plates.length * PLATE_STEP_X : 0} />
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

const Paper: React.FC = () => (
  <AbsoluteFill
    style={{
      backgroundColor: PAPER,
      backgroundImage: `linear-gradient(${GRID} 1.5px, transparent 1.5px), linear-gradient(90deg, ${GRID} 1.5px, transparent 1.5px)`,
      backgroundSize: `${GRID_STEP}px ${GRID_STEP}px`,
    }}
  />
);

const Media: React.FC<{ readonly src: string; readonly video?: boolean }> = ({ src, video }) =>
  video ? (
    <OffthreadVideo src={staticFile(src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
  ) : (
    <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
  );

// Карточка на бумаге: появляется с наезда и подъёма, тень как у листа на столе.
const Card: React.FC<{
  readonly item: Item;
  readonly insertFrom: number;
  readonly box: { readonly left: number; readonly top: number; readonly width: number; readonly height: number };
  readonly rotate?: number;
}> = ({ item, insertFrom, box, rotate = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const startAt = Math.round((item.at - insertFrom) * fps);
  const local = frame - startAt;
  if (local < 0) return null;
  const enter = spring({ frame: local, fps, config: { damping: 15, stiffness: 180 }, durationInFrames: ENTER_FRAMES });
  return (
    <div
      style={{
        position: "absolute",
        ...box,
        overflow: "hidden",
        boxShadow: "0 14px 40px rgba(40, 30, 20, 0.28)",
        transform: `translateY(${(1 - enter) * 60}px) rotate(${rotate}deg) scale(${0.88 + 0.12 * enter})`,
        opacity: interpolate(enter, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
      }}
    >
      {item.video ? (
        <Sequence from={startAt} layout="none">
          <Media src={item.src} video />
        </Sequence>
      ) : (
        <Media src={item.src} />
      )}
    </div>
  );
};

const FAN = [
  { dx: -70, rotate: -6 },
  { dx: 60, rotate: 5 },
  { dx: 0, rotate: -1.5 },
];

// Соседние вставки встык: бумагу между ними не гасим (иначе мелькает говорящая), меняются только карточки.
const GAP_JOIN = 0.15;

const InsertView: React.FC<{ readonly insert: Insert; readonly index: number }> = ({ insert, index }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const prev = INSERTS[index - 1];
  const next = INSERTS[index + 1];
  const joinPrev = prev !== undefined && insert.from - prev.to < GAP_JOIN;
  const joinNext = next !== undefined && next.from - insert.to < GAP_JOIN;
  const paperIn = joinPrev ? 1 : interpolate(frame, [0, 6], [0, 1], { extrapolateRight: "clamp" });
  const exit = exitProgress(frame, durationInFrames);
  const paperOut = joinNext ? 1 : 1 - exit;
  const items = insert.items;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: Math.min(paperIn, paperOut) }}>
        <Paper />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: 1 - exit, transform: `scale(${1 - 0.06 * exit})` }}>
        {insert.layout === "single" ? (
          <Card item={items[0]} insertFrom={insert.from} box={{ left: 230, top: 560, width: 620, height: 1100 }} />
        ) : (
          items.map((item, i) => (
            <Card
              key={item.src}
              item={item}
              insertFrom={insert.from}
              box={{ left: 280 + FAN[i].dx, top: 640, width: 520, height: 924 }}
              rotate={FAN[i].rotate}
            />
          ))
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// Окно рядом с человеком: белая рамка, тень, вылет пружиной, уход уменьшением.
const WindowView: React.FC<{ readonly win: Window }> = ({ win }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 13, stiffness: 220 }, durationInFrames: ENTER_FRAMES });
  const exit = exitProgress(frame, durationInFrames);
  const media = <OffthreadVideo src={staticFile(win.src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />;
  return (
    <div
      style={{
        position: "absolute",
        ...win.box,
        overflow: "hidden",
        border: "6px solid #fff",
        borderRadius: 18,
        boxShadow: "0 16px 44px rgba(0, 0, 0, 0.35)",
        transform: `rotate(${win.rotate}deg) scale(${(0.6 + 0.4 * enter) * (1 - 0.3 * exit)})`,
        opacity: Math.min(interpolate(enter, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }), 1 - exit),
      }}
    >
      {win.loopFrames ? <Loop durationInFrames={win.loopFrames}>{media}</Loop> : media}
    </div>
  );
};

const Speaker: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / NATA_FPS;
  const punch = PUNCHES.find((p) => t >= p.from && t < p.to);
  // После ухода вставки говорящая плавно «досаживается» из лёгкого наезда: склейка не выглядит резкой
  const lastExit = INSERTS.filter((i) => i.to <= t).map((i) => i.to).pop();
  const settle = lastExit === undefined ? 0 : Math.max(0, 1 - (t - lastExit) / SETTLE_SEC);
  const scale = (punch ? punch.scale : 1) * (1 + SETTLE_SCALE * settle * settle);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <OffthreadVideo
        src={staticFile("nata/proba-graded.mp4")}
        style={{
          width: "100%",
          height: "100%",
          transform: `scale(${scale})`,
          transformOrigin: punch ? `${punch.x * 100}% ${punch.y * 100}%` : "50% 40%",
        }}
      />
    </AbsoluteFill>
  );
};

const sec = (s: number) => Math.round(s * NATA_FPS);

export const NataProba: React.FC<{ readonly draft?: boolean }> = () => (
  <AbsoluteFill style={{ backgroundColor: PAPER }}>
    <Speaker />
    {WINDOWS.map((win) => (
      <Sequence key={win.src} from={sec(win.from)} durationInFrames={sec(win.to) - sec(win.from)}>
        <WindowView win={win} />
        <Sfx src={SFX.popWhoosh} volume={0.15} />
      </Sequence>
    ))}
    {INSERTS.map((insert, index) => (
      <Sequence key={insert.from} from={sec(insert.from)} durationInFrames={sec(insert.to) - sec(insert.from)}>
        <InsertView insert={insert} index={index} />
        <Sfx src={SFX.popWhoosh} volume={0.18} />
      </Sequence>
    ))}
    {PHRASES.map((phrase) => (
      <Sequence key={phrase.from} from={sec(phrase.from)} durationInFrames={sec(phrase.to) - sec(phrase.from)}>
        <PhraseView phrase={phrase} />
        {phrase.accent ? <Sfx src="assets/sfx/text-whoosh-1.mp3" volume={0.12} atFrame={(phrase.accent.at - phrase.from) * NATA_FPS} /> : null}
      </Sequence>
    ))}
    <Music durationInFrames={NATA_PROBA_FRAMES} track="assets/music/mixkit-135-mono.mp3" volume={0.04} />
  </AbsoluteFill>
);

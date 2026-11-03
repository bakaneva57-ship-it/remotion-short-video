import React, { createContext, useContext } from "react";
import {
  AbsoluteFill,
  Audio,
  continueRender,
  delayRender,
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
import { fitText } from "@remotion/layout-utils";
import { SFX, Sfx } from "../reel80/sound";

// Набор «как Ната» (docs/projects/nata/README.md, правила вставок: docs/patterns/README.md «Правила вставок и склеек»):
// речь плашками-полосками лесенкой (оранжевая / белая), удар фразы узким курсивом с засечками, вставки на бумаге в клетку,
// окна рядом с говорящей, наезды на лицо. Ролик описывается планом NataPlan, композиция одна.
const condensed = loadCondensed("normal", { weights: ["400"], subsets: ["cyrillic", "latin"] });
// Заголовок хука нашим шрифтом из папки «шрифты» (Evolventa Bold, как субтитры проекта): подгружаем файл, рендер ждёт (29.10.2026)
let pershoFace: Promise<void> | null = null;
const loadPersho = (): Promise<void> => {
  if (!pershoFace) {
    const face = new FontFace("EvolventaTitle", `url(${staticFile("fonts/Evolventa-Bold.otf")})`);
    pershoFace = face.load().then((f) => {
      document.fonts.add(f);
    });
  }
  return pershoFace;
};
const playfair = loadPlayfair("italic", { weights: ["600"], subsets: ["cyrillic", "latin"] });

export const NATA_FPS = 30;
export const ORANGE = "#F4561F";
const PAPER = "#CFCBC1";
const GRID = "rgba(120, 112, 100, 0.22)";
const GRID_STEP = 24;

// Безопасная зона Instagram Reels (1080x1920): слева 60, справа 120 (иконки), сверху 220, снизу 420 (подпись к ролику).
// Текст никогда не выходит за неё: длинная плашка/курсив уменьшают кегль (пользователь 28.10.2026: «текст выходит за рамки»).
export const SAFE = { left: 60, right: 960, top: 220, bottom: 1500 } as const;
// Плашки на человеке: на груди слева, лесенкой вправо; над вставкой: вверху кадра. Низ блока не ниже SAFE.bottom.
const BODY_TOP = 1180;
const PAPER_TOP = 250;
const PLATE_STEP_X = 48;
const PLATE_SIZE = 50;
const PLATE_PAD_X = 16;
const ACCENT_SIZE = 118;
const ACCENT_SCALE_X = 0.84;
const ACCENT_STEP_X = 70;
const BLOCK_LEFT = 70;

// Кегль, при котором строка помещается в ширину (не больше base)
const fit = (text: string, width: number, base: number, fontFamily: string, fontWeight: string | number, fontStyle?: string) => {
  try {
    const { fontSize } = fitText({ text, withinWidth: width, fontFamily, fontWeight: String(fontWeight), additionalStyles: fontStyle ? { fontStyle } : undefined });
    return Math.min(base, Math.floor(fontSize * 0.97));
  } catch {
    return base;
  }
};
// Плавность: вход вставки (пружина), уход (кадров), после ухода говорящая «досаживается» из небольшого наезда.
const ENTER_FRAMES = 10;
const EXIT_FRAMES = 7;
const SETTLE_SEC = 0.4;
const SETTLE_SCALE = 0.06;
// Соседние вставки встык: бумагу между ними не гасим (иначе мелькает говорящая), меняются только карточки.
const GAP_JOIN = 0.15;

// Звуки (голос = 1): «еле слышно», но каждую вставку слышно (пользователь 28.10.2026).
export const NATA_VOLUME = {
  insert: 0.3,
  window: 0.28,
  accent: 0.2,
  punch: 0.16,
  strike: 0.22,
  music: 0.09, // 0,035 было не слышно (пользователь 28.10.2026: «не наблюдаю музыки»)
} as const;

export type Plate = { readonly text: string; readonly at: number; readonly white?: boolean; readonly strike?: number };
export type Accent = { readonly lines: readonly string[]; readonly at: number };
export type Phrase = {
  readonly from: number;
  readonly to: number;
  readonly place: "body" | "paper";
  readonly plates: readonly Plate[];
  readonly accent?: Accent;
  readonly top?: number; // своя высота блока текста (под заголовком хука)
};
export type CodeCard = "ig" | "timer" | "counter" | "account" | "ui";
// Интерфейс кодом: terminal (строки печатаются), folders (папки появляются), chat (вопрос и ответ), message (видео маме), render (прогресс)
export type Ui = {
  readonly kind: "terminal" | "folders" | "chat" | "message" | "render";
  readonly title?: string;
  readonly lines?: readonly string[];
  readonly times?: readonly number[]; // секунды от начала карточки, когда появляется строка
  readonly image?: string;
};
// wide: горизонтальная карточка 16:9; loopFrames: короткая гифка по кругу (не застывает)
export type Item = {
  readonly src?: string;
  readonly video?: boolean;
  readonly card?: CodeCard;
  readonly at: number;
  readonly sfx?: string;
  readonly wide?: boolean;
  readonly loopFrames?: number;
  readonly ui?: Ui;
  readonly contain?: boolean; // картинку целиком (вырезанный герой на бумаге), без обрезки
};
// single: одна карточка; fan: веер фото внахлёст; swap: карточки сменяют друг друга; pair: две рядом («оригинал / повтор»);
// split: хук «она + результат рядом» 50/50, сверху заголовок на 3 с (пользователь 29.10.2026)
export type Insert = {
  readonly from: number;
  readonly to: number;
  readonly layout: "single" | "fan" | "swap" | "pair" | "split";
  readonly items: readonly Item[];
  readonly labels?: readonly string[]; // подписи над карточками в pair
  readonly lift?: boolean; // вставка выше: внизу лежит подпись (текст не заходит на вставку)
  readonly bg?: "grid" | "cream" | "dark" | "sky" | "peach"; // фон под вставкой: сетка утомляет, чередуем (29.10.2026)
  readonly title?: string; // split: заголовок
  readonly faceX?: number; // split: где лицо по горизонтали (доля кадра), чтобы оно было в центре левой половины
};
export type Box = { readonly left: number; readonly top: number; readonly width: number; readonly height: number };
export type Window = {
  readonly from: number;
  readonly to: number;
  readonly src?: string;
  readonly card?: "comments" | "reels" | "account";
  readonly box: Box;
  readonly rotate: number;
  readonly loopFrames?: number;
  readonly ui?: Ui; // интерфейс кодом внутри окна (терминал, чат, сообщение, рендер)
  readonly imgs?: readonly string[]; // картинки по очереди (каждая imgSec секунд, по умолчанию 2)
  readonly imgSec?: number;
  readonly contain?: boolean;
  readonly phone?: boolean; // рамка телефона вместо белой рамки (хук: результат в плашке телефона, 29.10.2026)
  readonly sfx?: string;
};
export type Title = { readonly text: string; readonly from: number; readonly to: number; readonly fun?: boolean }; // fun: просто надпись своим шрифтом Pershotravneva, без плашки (29.10.2026)
export type Punch = { readonly from: number; readonly to: number; readonly scale: number; readonly x: number; readonly y: number };
export type NataPlan = {
  readonly video: string;
  readonly end: number;
  readonly phrases: readonly Phrase[];
  readonly inserts: readonly Insert[];
  readonly windows: readonly Window[];
  readonly punches: readonly Punch[];
  readonly title?: Title; // заголовок хука поверх говорящей
  readonly theme?: { readonly main: string }; // цвет плашек, акцента, заголовка (по умолчанию оранжевый; «Вторая»: голубой под небо, 30.10.2026)
  readonly noSettle?: boolean; // без «досаживания» наездом после вставки (29.10.2026: «странное приближение»)
  readonly music?: string; // 29.10.2026: музыку пока не кладём, пользователь накладывает сама
  // звуки по смыслу в произвольный момент (щелчок тумблера, касса и т. п.)
  readonly sfx?: readonly { readonly at: number; readonly src: string; readonly volume?: number }[];
};

// Окна: справа над плечом или слева, лицо в кадре по центру (детектор лиц, public/nata/full-faces.json)
export const WIN_RIGHT: Box = { left: 700, top: 130, width: 330, height: 586 };
export const WIN_LEFT: Box = { left: 50, top: 130, width: 330, height: 586 };

const PlanContext = createContext<NataPlan | null>(null);
const usePlan = (): NataPlan => {
  const plan = useContext(PlanContext);
  if (!plan) throw new Error("NataReel: нет плана");
  return plan;
};

const exitProgress = (frame: number, duration: number) =>
  interpolate(frame, [duration - EXIT_FRAMES, duration], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

// Плашка: фон «протягивается» слева направо, текст выезжает из размытия; вычёркивание оранжевой чертой по слову.
const PlateView: React.FC<{ readonly plate: Plate; readonly index: number; readonly phraseFrom: number }> = ({ plate, index, phraseFrom }) => {
  const accent = usePlan().theme?.main ?? ORANGE;
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = frame - (plate.at - phraseFrom) * fps;
  if (local < 0) return null;
  const wipe = interpolate(local, [0, 6], [0, 1], { extrapolateRight: "clamp" });
  const text = spring({ frame: local - 2, fps, config: { damping: 13, stiffness: 240 }, durationInFrames: 9 });
  const strikeLocal = plate.strike === undefined ? -1 : frame - (plate.strike - phraseFrom) * fps;
  const room = SAFE.right - BLOCK_LEFT - index * PLATE_STEP_X - PLATE_PAD_X * 2;
  const fontSize = fit(plate.text, room, PLATE_SIZE, condensed.fontFamily, 400);
  const strike = strikeLocal < 0 ? 0 : interpolate(strikeLocal, [0, 5], [0, 1], { extrapolateRight: "clamp" });
  return (
    <div
      style={{
        position: "relative",
        alignSelf: "flex-start",
        marginLeft: index * PLATE_STEP_X,
        marginTop: index === 0 ? 0 : 8,
        padding: `5px ${PLATE_PAD_X}px 8px`,
        fontFamily: condensed.fontFamily,
        fontSize,
        lineHeight: 1.1,
        whiteSpace: "nowrap",
        clipPath: `inset(0 ${(1 - wipe) * 100}% 0 0)`,
        background: plate.white ? "#ffffff" : accent,
        color: plate.white ? accent : "#ffffff",
      }}
    >
      <span
        style={{
          display: "inline-block",
          opacity: text,
          transform: `translateX(${(1 - text) * -26}px)`,
          filter: `blur(${(1 - text) * 6}px)`,
        }}
      >
        {plate.text}
      </span>
      {strike > 0 ? (
        <div
          style={{
            position: "absolute",
            left: 10,
            top: "52%",
            height: 5,
            width: `calc(${strike} * (100% - 20px))`,
            background: plate.white ? accent : "#ffffff",
          }}
        />
      ) : null}
    </div>
  );
};

// Курсив: буквы падают по одной с поворотом и размытием (лесенка строк вправо).
const AccentView: React.FC<{ readonly accent: Accent; readonly phraseFrom: number; readonly shift: number }> = ({ accent, phraseFrom, shift }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = frame - (accent.at - phraseFrom) * fps;
  if (local < 0) return null;
  let charIndex = 0;
  const themeMain = usePlan().theme?.main ?? ORANGE;
  return (
    <div style={{ marginTop: 2, marginLeft: shift }}>
      {accent.lines.map((line, i) => (
        <div
          key={line}
          style={{
            marginLeft: i * ACCENT_STEP_X,
            fontFamily: playfair.fontFamily,
            fontStyle: "italic",
            fontWeight: 600,
            fontSize: fit(line, (SAFE.right - BLOCK_LEFT - shift - i * ACCENT_STEP_X) / ACCENT_SCALE_X, ACCENT_SIZE, playfair.fontFamily, 600, "italic"),
            lineHeight: 0.98,
            letterSpacing: -2,
            color: "#ffffff",
            whiteSpace: "pre",
            transform: `scaleX(${ACCENT_SCALE_X})`,
            transformOrigin: "left center",
          }}
        >
          {Array.from(line).map((ch, k) => {
            const p = spring({ frame: local - charIndex++ * 1.1, fps, config: { damping: 12, stiffness: 220 }, durationInFrames: 10 });
            return (
              <span
                key={k}
                style={{
                  display: "inline-block",
                  opacity: Math.min(1, p * 1.6),
                  transform: `translateY(${(1 - p) * -42}px) rotate(${(1 - p) * -12}deg)`,
                  filter: `blur(${(1 - p) * 7}px)`,
                  // Белые буквы с тонкой оранжевой обводкой и мягкой оранжевой тенью, как у Наты
                  WebkitTextStroke: `2px ${themeMain}`,
                  paintOrder: "stroke fill",
                  textShadow: `0 0 3px ${themeMain}, 0 0 4px ${themeMain}, 2px 4px 12px ${themeMain}99`,
                }}
              >
                {ch}
              </span>
            );
          })}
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
          left: BLOCK_LEFT,
          right: 1080 - SAFE.right,
          top: phrase.top ?? (phrase.place === "body" ? BODY_TOP : PAPER_TOP),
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

const PAPER_BG: Record<string, string> = { cream: "#F1E8D8", dark: "#1C1C22", sky: "#CFE2F0", peach: "#F6D5C4" };
const Paper: React.FC<{ readonly bg?: string }> = ({ bg }) =>
  bg && bg !== "grid" ? (
    <AbsoluteFill style={{ backgroundColor: PAPER_BG[bg] ?? PAPER }} />
  ) : (
    <AbsoluteFill
      style={{
        backgroundColor: PAPER,
        backgroundImage: `linear-gradient(${GRID} 1.5px, transparent 1.5px), linear-gradient(90deg, ${GRID} 1.5px, transparent 1.5px)`,
        backgroundSize: `${GRID_STEP}px ${GRID_STEP}px`,
      }}
    />
  );

// ---------- Карточки-интерфейсы кодом (белые, как лист на столе) ----------

const UI_FONT = condensed.fontFamily;

// Пост Instagram: метка «Создано с помощью ИИ» появляется, потом зачёркивается (не помечаете), рекомендации выключаются.
const IgCard: React.FC<{ readonly t: number }> = ({ t }) => {
  const { fps } = useVideoConfig();
  const at = (s: number) => Math.max(0, (t - s) * fps);
  const label = spring({ frame: at(1.8), fps, config: { damping: 14 }, durationInFrames: 10 });
  const cross = interpolate(at(3.2), [0, 6], [0, 1], { extrapolateRight: "clamp" });
  const off = spring({ frame: at(5.96), fps, config: { damping: 14 }, durationInFrames: 10 });
  return (
    <AbsoluteFill style={{ background: "#fff", fontFamily: UI_FONT, color: "#111" }}>
      <div style={{ display: "flex", alignItems: "center", gap: 18, padding: "28px 30px" }}>
        <Img src={staticFile("nata/jean-glasses.jpg")} style={{ width: 84, height: 84, borderRadius: 42, objectFit: "cover" }} />
        <div style={{ fontSize: 40, fontWeight: 700 }}>jean_philanthrope</div>
      </div>
      <div style={{ height: 560, overflow: "hidden" }}>
        <Img src={staticFile("nata/p-flowers.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "center 30%" }} />
      </div>
      <div
        style={{
          margin: "26px 30px 0",
          alignSelf: "flex-start",
          display: "inline-flex",
          position: "relative",
          padding: "8px 18px",
          borderRadius: 30,
          background: "#efefef",
          fontSize: 38,
          opacity: label,
          transform: `scale(${0.8 + 0.2 * label})`,
          transformOrigin: "left center",
        }}
      >
        ✦ Создано с помощью ИИ
        <div style={{ position: "absolute", left: 10, right: 10, top: "50%", height: 6, background: ORANGE, transform: `scaleX(${cross})`, transformOrigin: "left" }} />
      </div>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", margin: "34px 30px 0", fontSize: 42 }}>
        <span>Рекомендации</span>
        <div style={{ width: 120, height: 66, borderRadius: 33, background: interpolate(off, [0, 1], [0, 1]) > 0.5 ? "#c9c9c9" : "#34c759", position: "relative" }}>
          <div style={{ position: "absolute", top: 5, left: 5 + (1 - off) * 54, width: 56, height: 56, borderRadius: 28, background: "#fff", boxShadow: "0 2px 6px rgba(0,0,0,0.25)" }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

// Длина рилса: полоса и таймер бегут до 1:30, потом до 2:00.
const TimerCard: React.FC<{ readonly t: number }> = ({ t }) => {
  const secs = interpolate(t, [0, 1.5, 2.4, 3.2], [0, 90, 90, 120], { extrapolateRight: "clamp" });
  const mm = Math.floor(secs / 60);
  const ss = `0${Math.floor(secs % 60)}`.slice(-2);
  return (
    <AbsoluteFill style={{ background: "#111", fontFamily: UI_FONT, color: "#fff", justifyContent: "center", alignItems: "center" }}>
      <Img src={staticFile("nata/jean-stage.jpg")} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", opacity: 0.55 }} />
      <div style={{ position: "relative", fontSize: 190, fontWeight: 400, letterSpacing: 2 }}>{`${mm}:${ss}`}</div>
      <div style={{ position: "absolute", left: 40, right: 40, bottom: 70, height: 12, borderRadius: 6, background: "rgba(255,255,255,0.35)" }}>
        <div style={{ width: `${(secs / 120) * 100}%`, height: "100%", borderRadius: 6, background: ORANGE }} />
      </div>
    </AbsoluteFill>
  );
};

// Счётчик подписчиков 0 → 230 000 на фоне кадра Жана.
const CounterCard: React.FC<{ readonly t: number }> = ({ t }) => {
  const value = Math.round(interpolate(t, [0, 1.2], [0, 230000], { extrapolateRight: "clamp", easing: (x) => 1 - (1 - x) ** 3 }) / 100) * 100;
  return (
    <AbsoluteFill style={{ background: "#fff", fontFamily: UI_FONT, color: "#111", alignItems: "center" }}>
      <Img src={staticFile("nata/jean-art.jpg")} style={{ width: "100%", height: 640, objectFit: "cover" }} />
      <div style={{ marginTop: 60, fontSize: 150, fontWeight: 700 }}>{value.toLocaleString("ru-RU")}</div>
      <div style={{ fontSize: 56, color: "#666" }}>подписчиков</div>
    </AbsoluteFill>
  );
};

// Концовка: профиль пользователя (dadaria_ai), медленный наезд, оранжевая обводка вокруг ника и описания.
export const ACCOUNT_IMAGE = "brand/my-account.png"; // 1206x2622, скриншот профиля
const AccountCard: React.FC<{ readonly t: number }> = ({ t }) => {
  const ring = interpolate(t, [0.5, 1.1], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const zoom = 1 + Math.min(t, 4) * 0.02;
  return (
    <AbsoluteFill style={{ background: "#fff", overflow: "hidden" }}>
      {/* скриншот 1206x2622 во всю ширину карточки (масштаб 0,514): ник y≈130, цифры аудитории ≈270, описание до ≈510 */}
      <Img src={staticFile(ACCOUNT_IMAGE)} style={{ position: "absolute", width: "100%", top: 0, transform: `scale(${zoom})`, transformOrigin: "50% 0%" }} />
      <svg viewBox="0 0 620 1100" style={{ position: "absolute", inset: 0 }}>
        {/* обводка: аккаунт целиком — ник, аватар, подписчики, описание (пользователь 28.10.2026: «надо выше поднять обводку») */}
        <rect x="8" y="78" width="604" height="452" rx="34" fill="none" stroke={ORANGE} strokeWidth="8" pathLength={1} strokeDasharray="1" strokeDashoffset={1 - ring} />
      </svg>
    </AbsoluteFill>
  );
};

const MONO = "Menlo, Monaco, monospace";
const shownLines = (ui: Ui, t: number) => (ui.lines ?? []).filter((_, i) => t >= (ui.times?.[i] ?? i * 0.5));

// Окно терминала Claude Code: строки появляются по времени, курсор мигает.
const TerminalCard: React.FC<{ readonly ui: Ui; readonly t: number }> = ({ ui, t }) => (
  <AbsoluteFill style={{ background: "#1e1e1e", fontFamily: MONO, color: "#e6e6e6", padding: "0 0 30px" }}>
    <div style={{ display: "flex", gap: 12, alignItems: "center", padding: "22px 26px", background: "#2d2d2d" }}>
      {["#ff5f57", "#febc2e", "#28c840"].map((c) => (
        <div key={c} style={{ width: 22, height: 22, borderRadius: 11, background: c }} />
      ))}
      <div style={{ marginLeft: 16, fontSize: 28, color: "#aaa" }}>{ui.title ?? "claude"}</div>
    </div>
    <div style={{ padding: "26px 28px", fontSize: 30, lineHeight: 1.45, whiteSpace: "pre-wrap" }}>
      {shownLines(ui, t).map((line, i) => (
        <div key={i} style={{ color: line.startsWith(">") ? ORANGE : line.startsWith("✓") ? "#5fd35f" : "#e6e6e6" }}>
          {line}
        </div>
      ))}
      <span style={{ opacity: Math.floor(t * 2) % 2 ? 0 : 1 }}>▍</span>
    </div>
  </AbsoluteFill>
);

// Папки (как в Finder): появляются по одной, последняя подсвечена.
const FoldersCard: React.FC<{ readonly ui: Ui; readonly t: number }> = ({ ui, t }) => {
  const lines = shownLines(ui, t);
  return (
    <AbsoluteFill style={{ background: "#fff", fontFamily: UI_FONT, color: "#222" }}>
      <div style={{ padding: "24px 30px", fontSize: 38, fontWeight: 700, borderBottom: "2px solid #eee" }}>{ui.title ?? "Папки"}</div>
      {lines.map((name, i) => (
        <div
          key={name}
          style={{
            display: "flex",
            alignItems: "center",
            gap: 20,
            padding: "16px 30px",
            fontSize: 44,
            background: i === lines.length - 1 ? "rgba(244,86,31,0.14)" : "transparent",
          }}
        >
          <svg width="58" height="46" viewBox="0 0 58 46">
            <path d="M2 8a6 6 0 0 1 6-6h14l6 6h22a6 6 0 0 1 6 6v24a6 6 0 0 1-6 6H8a6 6 0 0 1-6-6z" fill="#5aa9f2" />
          </svg>
          {name}
        </div>
      ))}
    </AbsoluteFill>
  );
};

// Чат: первая строка вопрос (справа), остальное ответ, печатается по буквам.
const ChatCard: React.FC<{ readonly ui: Ui; readonly t: number }> = ({ ui, t }) => {
  const [question, ...answer] = ui.lines ?? [];
  const text = answer.join("\n");
  const typed = text.slice(0, Math.max(0, Math.floor((t - 0.6) * 45)));
  return (
    <AbsoluteFill style={{ background: "#212121", fontFamily: UI_FONT, color: "#ececec", padding: 30, gap: 28 }}>
      <div style={{ fontSize: 30, color: "#9a9a9a" }}>{ui.title ?? "ChatGPT"}</div>
      <div style={{ alignSelf: "flex-end", maxWidth: "80%", background: "#303030", borderRadius: 28, padding: "18px 24px", fontSize: 36 }}>{question}</div>
      <div style={{ fontSize: 36, lineHeight: 1.4, whiteSpace: "pre-wrap" }}>{typed}</div>
    </AbsoluteFill>
  );
};

// Сообщение: исходящее видео (кадр) с галочками.
const MessageCard: React.FC<{ readonly ui: Ui; readonly t: number }> = ({ ui, t }) => {
  const sent = spring({ frame: t * NATA_FPS, fps: NATA_FPS, config: { damping: 14 }, durationInFrames: 12 });
  return (
    <AbsoluteFill style={{ background: "#dfe7ec", fontFamily: UI_FONT }}>
      <div style={{ background: "#fff", padding: "26px 30px", fontSize: 40, fontWeight: 700, color: "#222" }}>{ui.title ?? "Мама"}</div>
      <div style={{ position: "absolute", right: 30, bottom: 60, width: 470, borderRadius: 26, overflow: "hidden", background: "#e3ffc9", padding: 10, transform: `translateY(${(1 - sent) * 120}px)`, opacity: sent }}>
        {ui.image ? <Img src={staticFile(ui.image)} style={{ width: "100%", borderRadius: 18 }} /> : null}
        <div style={{ textAlign: "right", fontSize: 28, color: "#4a9a4a", padding: "6px 8px 2px" }}>{ui.lines?.[0] ?? "мультик.mp4"} ✓✓</div>
      </div>
    </AbsoluteFill>
  );
};

// Прогресс рендера: полоса, проценты, луна (рендер на ночь).
const RenderCard: React.FC<{ readonly ui: Ui; readonly t: number }> = ({ ui, t }) => {
  const pct = Math.round(interpolate(t, [0.3, 2.6], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  return (
    <AbsoluteFill style={{ background: "#14182b", fontFamily: MONO, color: "#e6e6e6", justifyContent: "center", alignItems: "center", gap: 40 }}>
      <div style={{ fontSize: 140 }}>🌙</div>
      <div style={{ fontSize: 40 }}>{ui.title ?? "render"}</div>
      <div style={{ width: 520, height: 26, borderRadius: 13, background: "#2c3350" }}>
        <div style={{ width: `${pct}%`, height: "100%", borderRadius: 13, background: ORANGE }} />
      </div>
      <div style={{ fontSize: 60 }}>{pct}%</div>
    </AbsoluteFill>
  );
};

const UiCard: React.FC<{ readonly ui: Ui; readonly t: number }> = ({ ui, t }) => {
  if (ui.kind === "terminal") return <TerminalCard ui={ui} t={t} />;
  if (ui.kind === "folders") return <FoldersCard ui={ui} t={t} />;
  if (ui.kind === "chat") return <ChatCard ui={ui} t={t} />;
  if (ui.kind === "message") return <MessageCard ui={ui} t={t} />;
  return <RenderCard ui={ui} t={t} />;
};

const CodeCardView: React.FC<{ readonly card: CodeCard; readonly startAt: number; readonly ui?: Ui }> = ({ card, startAt, ui }) => {
  const frame = useCurrentFrame();
  const t = (frame - startAt) / NATA_FPS;
  if (card === "ui" && ui) return <UiCard ui={ui} t={t} />;
  if (card === "ig") return <IgCard t={t} />;
  if (card === "timer") return <TimerCard t={t} />;
  if (card === "account") return <AccountCard t={t} />;
  return <CounterCard t={t} />;
};

// Фото медленно приближается (картинка не стоит мёртво), видео идёт как есть.
const Media: React.FC<{ readonly src: string; readonly video?: boolean; readonly loopFrames?: number; readonly contain?: boolean }> = ({
  src,
  video,
  loopFrames,
  contain,
}) => {
  const frame = useCurrentFrame();
  if (video) {
    const v = <OffthreadVideo src={staticFile(src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />;
    return loopFrames ? <Loop durationInFrames={loopFrames}>{v}</Loop> : v;
  }
  return (
    <Img
      src={staticFile(src)}
      style={{ width: "100%", height: "100%", objectFit: contain ? "contain" : "cover", transform: `scale(${1 + frame * 0.0012})` }}
    />
  );
};

// Карточка на бумаге: появляется с наезда и подъёма, тень как у листа на столе.
const Card: React.FC<{ readonly item: Item; readonly insertFrom: number; readonly box: Box; readonly rotate?: number }> = ({ item, insertFrom, box, rotate = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const startAt = Math.round((item.at - insertFrom) * fps);
  const local = frame - startAt;
  if (local < 0) return null;
  const enter = spring({ frame: local, fps, config: { damping: 15, stiffness: 180 }, durationInFrames: ENTER_FRAMES });
  let content: React.ReactNode = null;
  if (item.card) content = <CodeCardView card={item.card} startAt={startAt} ui={item.ui} />;
  else if (item.src)
    content = (
      <Sequence from={startAt} layout="none">
        <Media src={item.src} video={item.video} loopFrames={item.loopFrames} contain={item.contain} />
      </Sequence>
    );
  return (
    <div
      style={{
        position: "absolute",
        ...box,
        overflow: "hidden",
        boxShadow: item.contain ? "none" : "0 14px 40px rgba(40, 30, 20, 0.28)",
        filter: item.contain ? "drop-shadow(0 14px 24px rgba(40, 30, 20, 0.3))" : undefined,
        transform: `translateY(${(1 - enter) * 60}px) rotate(${rotate}deg) scale(${0.88 + 0.12 * enter})`,
        opacity: interpolate(enter, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
      }}
    >
      {content}
    </div>
  );
};

const FAN = [
  { dx: -70, rotate: -6 },
  { dx: 60, rotate: 5 },
  { dx: 0, rotate: -1.5 },
  { dx: -30, rotate: 3 },
];
const SINGLE_BOX: Box = { left: 230, top: 560, width: 620, height: 1100 };
const WIDE_BOX: Box = { left: 90, top: 720, width: 900, height: 506 };
const SINGLE_LIFT: Box = { left: 256, top: 120, width: 568, height: 1010 };
const WIDE_LIFT: Box = { left: 90, top: 350, width: 900, height: 506 };
const PAIR_LIFT: readonly Box[] = [
  { left: 80, top: 300, width: 405, height: 720 },
  { left: 595, top: 300, width: 405, height: 720 },
];
const PAIR_BOXES: readonly Box[] = [
  { left: 60, top: 640, width: 450, height: 800 },
  { left: 560, top: 640, width: 450, height: 800 },
];

const joinEnd = (inserts: readonly Insert[], index: number) => {
  const insert = inserts[index];
  const next = inserts[index + 1];
  const end = sec(insert.to);
  return next !== undefined && next.from - insert.to < GAP_JOIN ? Math.max(end, sec(next.from) + 1) : end;
};

const TITLE_SEC = 3;
const TITLE_SIZE = 84;

// Хук 50/50: слева говорящая (тот же кадр, без звука), справа результат; заголовок крупно сверху 3 с.
const SplitView: React.FC<{ readonly insert: Insert }> = ({ insert }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { video } = usePlan();
  const item = insert.items[0];
  const half = 540;
  const slide = spring({ frame, fps, config: { damping: 16, stiffness: 160 }, durationInFrames: ENTER_FRAMES });
  const titleIn = spring({ frame, fps, config: { damping: 14, stiffness: 200 }, durationInFrames: ENTER_FRAMES });
  const titleOut = interpolate(frame, [TITLE_SEC * fps - EXIT_FRAMES, TITLE_SEC * fps], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const title = insert.title ?? "";
  const size = fit(title.toUpperCase(), SAFE.right - SAFE.left - 90, TITLE_SIZE, condensed.fontFamily, 400); // одна строка: выше лица
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: half, height: 1920, overflow: "hidden" }}>
        <OffthreadVideo
          src={staticFile(video)}
          startFrom={Math.round(insert.from * NATA_FPS)}
          muted
          style={{ position: "absolute", top: 0, left: half / 2 - (insert.faceX ?? 0.5) * 1080, width: 1080, height: 1920 }}
        />
      </div>
      <div style={{ position: "absolute", left: half, top: 0, width: half, height: 1920, overflow: "hidden", transform: `translateX(${(1 - slide) * half}px)` }}>
        {item?.src ? (
          <>
            {/* ролик целиком (его субтитры не обрезаны) поверх его же размытой копии */}
            <AbsoluteFill style={{ filter: "blur(28px) brightness(0.55)", transform: "scale(1.15)" }}>
              <Media src={item.src} video={item.video} loopFrames={item.loopFrames} />
            </AbsoluteFill>
            <div style={{ position: "absolute", left: 0, top: (1920 - half * (16 / 9)) / 2, width: half, height: half * (16 / 9) }}>
              <Media src={item.src} video={item.video} loopFrames={item.loopFrames} />
            </div>
          </>
        ) : null}
      </div>
      <div style={{ position: "absolute", left: half - 4, top: 0, width: 8, height: 1920, background: ORANGE, transform: `scaleY(${slide})` }} />
      {title && titleOut > 0 ? (
        <div style={{ position: "absolute", left: SAFE.left, width: SAFE.right - SAFE.left, top: SAFE.top + 20, textAlign: "center", opacity: titleOut }}>
          <span
            style={{
              display: "inline-block",
              fontFamily: condensed.fontFamily,
              fontSize: size,
              lineHeight: 1.05,
              textTransform: "uppercase",
              whiteSpace: "nowrap",
              color: "#fff",
              background: ORANGE,
              padding: "10px 26px",
              transform: `scale(${0.6 + 0.4 * titleIn}) rotate(${-2 * titleIn}deg)`,
            }}
          >
            {title}
          </span>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

// Заголовок хука поверх говорящей (не на лице: над ним), держится TITLE_SEC.
const HookTitle: React.FC<{ readonly text: string; readonly fun?: boolean }> = ({ text, fun }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const titleIn = spring({ frame, fps, config: { damping: 14, stiffness: 200 }, durationInFrames: ENTER_FRAMES });
  const out = interpolate(frame, [durationInFrames - EXIT_FRAMES, durationInFrames], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const [handle] = React.useState(() => (fun ? delayRender("шрифт заголовка") : null));
  React.useEffect(() => {
    if (handle === null) return;
    loadPersho().then(() => continueRender(handle)).catch(() => continueRender(handle));
  }, [handle]);
  const family = fun ? "EvolventaTitle" : condensed.fontFamily;
  const size = fun ? Math.min(72, Math.floor((SAFE.right - SAFE.left - 90) / (text.length * 0.66))) : fit(text.toUpperCase(), SAFE.right - SAFE.left - 90, TITLE_SIZE, family, 400);
  return (
    <div style={{ position: "absolute", left: SAFE.left, width: SAFE.right - SAFE.left, top: SAFE.top + 10, textAlign: "center", opacity: out }}>
      <span
        style={{
          display: "inline-block",
          fontFamily: family,
          fontSize: size,
          lineHeight: 1.05,
          textTransform: "uppercase",
          whiteSpace: "nowrap",
          color: "#fff",
          background: usePlan().theme?.main ?? ORANGE, // та же оранжевая плашка, что в остальных роликах: заголовки одного стиля
          letterSpacing: fun ? -1 : undefined,
          padding: "10px 26px",
          transform: `scale(${0.6 + 0.4 * titleIn}) rotate(${-2 * titleIn}deg)`,
        }}
      >
        {text}
      </span>
    </div>
  );
};

const InsertView: React.FC<{ readonly insert: Insert; readonly index: number }> = ({ insert, index }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const { inserts, end } = usePlan();
  const plan0 = usePlan();
  const prev = inserts[index - 1];
  const next = inserts[index + 1];
  const joinPrev = prev !== undefined && insert.from - prev.to < GAP_JOIN;
  const joinNext = next !== undefined && next.from - insert.to < GAP_JOIN;
  const paperIn = joinPrev ? 1 : interpolate(frame, [0, 6], [0, 1], { extrapolateRight: "clamp" });
  // последняя вставка держится до конца ролика: без ухода, иначе в самом конце мелькает говорящий (29.10.2026)
  const exit = insert.to >= end - 0.05 ? 0 : exitProgress(frame, durationInFrames);
  const paperOut = joinNext ? 1 : 1 - exit;
  const items = insert.items;
  if (insert.layout === "split") {
    return (
      <AbsoluteFill style={{ opacity: 1 - exit }}>
        <SplitView insert={insert} />
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: Math.min(paperIn, paperOut) }}>
        <Paper bg={insert.bg} />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: 1 - exit, transform: `scale(${1 - 0.06 * exit})` }}>
        {insert.layout === "pair"
          ? items.map((item, k) => (
              <React.Fragment key={item.src ?? k}>
                <Card item={item} insertFrom={insert.from} box={(insert.lift ? PAIR_LIFT : PAIR_BOXES)[k]} rotate={k ? 2 : -2} />
                {insert.labels?.[k] && frame >= (item.at - insert.from) * NATA_FPS ? (
                  <div style={{ position: "absolute", left: (insert.lift ? PAIR_LIFT : PAIR_BOXES)[k].left, top: (insert.lift ? PAIR_LIFT : PAIR_BOXES)[k].top - 70, width: (insert.lift ? PAIR_LIFT : PAIR_BOXES)[k].width, textAlign: "center" }}>
                    <span style={{ fontFamily: condensed.fontFamily, fontSize: 44, padding: "4px 14px", background: k ? (plan0.theme?.main ?? ORANGE) : "#fff", color: k ? "#fff" : (plan0.theme?.main ?? ORANGE) }}>
                      {insert.labels[k]}
                    </span>
                  </div>
                ) : null}
              </React.Fragment>
            ))
          : null}
        {insert.layout !== "fan" && insert.layout !== "pair"
          ? items.map((item, k) => {
              // в смене карточек прошлая уходит, когда новая уже встала (прозрачные герои не просвечивают друг через друга)
              const next = items[k + 1];
              if (next && frame > (next.at - insert.from) * NATA_FPS + ENTER_FRAMES) return null;
              return <Card key={item.src ?? item.card ?? k} item={item} insertFrom={insert.from} box={item.wide ? (insert.lift ? WIDE_LIFT : WIDE_BOX) : insert.lift ? SINGLE_LIFT : SINGLE_BOX} />;
            })
          : null}
        {insert.layout === "fan"
          ? items.map((item, i) => (
              <Card key={item.src} item={item} insertFrom={insert.from} box={{ left: 280 + FAN[i].dx, top: 640, width: 520, height: 924 }} rotate={FAN[i].rotate} />
            ))
          : null}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// Окно с комментариями: облачко и счётчик растёт.
const CommentsCard: React.FC = () => {
  const frame = useCurrentFrame();
  const count = Math.round(interpolate(frame, [4, 40], [0, 508], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  return (
    <AbsoluteFill style={{ background: "#fff", justifyContent: "center", alignItems: "center", fontFamily: UI_FONT }}>
      <div style={{ display: "flex", alignItems: "center", gap: 18, padding: "18px 34px", borderRadius: 60, background: ORANGE, color: "#fff", fontSize: 76 }}>
        <svg width="74" height="74" viewBox="0 0 24 24" fill="#fff">
          <path d="M12 3C6.5 3 2 6.8 2 11.5c0 2.3 1.1 4.4 2.9 5.9L4 21l4.2-2.1c1.2.4 2.5.6 3.8.6 5.5 0 10-3.8 10-8.5S17.5 3 12 3z" />
        </svg>
        {count}
      </div>
    </AbsoluteFill>
  );
};

// Окно рядом с человеком: белая рамка, тень, вылет пружиной, уход уменьшением.
const WindowView: React.FC<{ readonly win: Window }> = ({ win }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 13, stiffness: 220 }, durationInFrames: ENTER_FRAMES });
  const exit = exitProgress(frame, durationInFrames);
  let media: React.ReactNode = <CommentsCard />;
  if (win.card === "account") media = <AccountCard t={frame / NATA_FPS} />;
  if (win.ui) media = <UiCard ui={win.ui} t={frame / NATA_FPS} />;
  if (win.imgs) {
    const per = Math.round((win.imgSec ?? 2) * NATA_FPS);
    const k = Math.min(win.imgs.length - 1, Math.floor(frame / per));
    media = (
      <Sequence from={k * per} layout="none">
        <Media src={win.imgs[k]} contain={win.contain} />
      </Sequence>
    );
  }
  if (win.card === "reels")
    media = (
      <Img
        src={staticFile(ACCOUNT_IMAGE)}
        style={{ position: "absolute", width: "100%", top: "-170%", transform: `scale(${1.02 + frame * 0.0015})`, transformOrigin: "50% 80%" }}
      />
    );
  if (win.src) media = <OffthreadVideo src={staticFile(win.src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />;
  const bezel = win.phone ? 16 : 6;
  return (
    <div
      style={{
        position: "absolute",
        ...win.box,
        overflow: "hidden",
        background: win.imgs ? "#fff" : undefined,
        border: `${bezel}px solid ${win.phone ? "#111" : "#fff"}`,
        borderRadius: win.phone ? 46 : 18,
        boxShadow: "0 16px 44px rgba(0, 0, 0, 0.35)",
        transform: `rotate(${win.rotate}deg) scale(${(0.6 + 0.4 * enter) * (1 - 0.3 * exit)})`,
        opacity: Math.min(interpolate(enter, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }), 1 - exit),
      }}
    >
      {win.loopFrames ? <Loop durationInFrames={win.loopFrames}>{media}</Loop> : media}
      {win.phone ? <div style={{ position: "absolute", left: 14, top: "50%", width: 10, height: 10, borderRadius: 5, background: "#000", boxShadow: "0 0 0 3px #222" }} /> : null}
    </div>
  );
};

const Speaker: React.FC = () => {
  const frame = useCurrentFrame();
  const { video, inserts, punches } = usePlan();
  const t = frame / NATA_FPS;
  const punch = punches.find((p) => t >= p.from && t < p.to);
  // Наезд входит за 6 кадров, а не скачком
  const punchIn = punch ? interpolate(t - punch.from, [0, 0.2], [0, 1], { extrapolateRight: "clamp" }) : 0;
  // После ухода вставки говорящая плавно «досаживается» из лёгкого наезда: склейка не выглядит резкой
  const lastExit = inserts.filter((i) => i.to <= t).map((i) => i.to).pop();
  const { noSettle } = usePlan();
  const settle = lastExit === undefined || noSettle ? 0 : Math.max(0, 1 - (t - lastExit) / SETTLE_SEC);
  const scale = (punch ? 1 + (punch.scale - 1) * punchIn : 1) * (1 + SETTLE_SCALE * settle * settle);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <OffthreadVideo
        src={staticFile(video)}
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

export const NataReel: React.FC<{ readonly plan: NataPlan }> = ({ plan }) => (
  <PlanContext.Provider value={plan}>
    <AbsoluteFill style={{ backgroundColor: PAPER }}>
      <Speaker />
      {plan.punches.map((p) => (
        <Sequence key={`p${p.from}`} from={sec(p.from)} durationInFrames={sec(p.to) - sec(p.from)} layout="none">
          <Sfx src={SFX.whoosh} volume={NATA_VOLUME.punch} />
        </Sequence>
      ))}
      {plan.title ? (
        <Sequence from={sec(plan.title.from)} durationInFrames={sec(plan.title.to) - sec(plan.title.from)} layout="none">
          <HookTitle text={plan.title.text} fun={plan.title.fun} />
        </Sequence>
      ) : null}
      {plan.windows.map((win) => (
        <Sequence key={`w${win.from}`} from={sec(win.from)} durationInFrames={sec(win.to) - sec(win.from)}>
          <WindowView win={win} />
          <Sfx src={win.sfx ?? "assets/sfx/glass-pop.mp3"} volume={win.sfx ? NATA_VOLUME.insert : NATA_VOLUME.window} maxFrames={win.sfx ? 60 : undefined} />
        </Sequence>
      ))}
      {plan.inserts.map((insert, index) => (
        // встык со следующей: держим бумагу до её начала, иначе в зазоре на 1–4 кадра мелькает говорящий
        <Sequence key={`i${insert.from}`} from={sec(insert.from)} durationInFrames={joinEnd(plan.inserts, index) - sec(insert.from)}>
          <InsertView insert={insert} index={index} />
          {insert.items.map((item) => (
            <Sfx
              key={`s${item.at}`}
              src={item.sfx ?? SFX.popWhoosh}
              volume={NATA_VOLUME.insert}
              atFrame={(item.at - insert.from) * NATA_FPS}
              maxFrames={item.sfx ? 60 : 45}
            />
          ))}
        </Sequence>
      ))}
      {plan.phrases.map((phrase) => (
        <Sequence key={`t${phrase.from}`} from={sec(phrase.from)} durationInFrames={sec(phrase.to) - sec(phrase.from)}>
          <PhraseView phrase={phrase} />
          {phrase.accent ? <Sfx src="assets/sfx/text-whoosh-1.mp3" volume={NATA_VOLUME.accent} atFrame={(phrase.accent.at - phrase.from) * NATA_FPS} /> : null}
          {phrase.plates
            .filter((p) => p.strike !== undefined)
            .map((p) => (
              <Sfx key={`k${p.text}`} src={SFX.swish} volume={NATA_VOLUME.strike} atFrame={((p.strike ?? 0) - phrase.from) * NATA_FPS} />
            ))}
        </Sequence>
      ))}
      {(plan.sfx ?? []).map((s) => (
        <Sequence key={`x${s.at}${s.src}`} from={sec(s.at)} durationInFrames={60} layout="none">
          <Sfx src={s.src} volume={s.volume ?? NATA_VOLUME.insert} />
        </Sequence>
      ))}
      {plan.music ? (
        <Audio
          src={staticFile(plan.music)}
          volume={(f) => NATA_VOLUME.music * Math.min(1, f / 30) * Math.min(1, Math.max(0, (sec(plan.end) - f) / 45))}
        />
      ) : null}
    </AbsoluteFill>
  </PlanContext.Provider>
);

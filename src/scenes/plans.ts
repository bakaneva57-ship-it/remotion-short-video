import { createElement, ReactNode } from "react";
import { ChargeCard } from "../blocks/ChargeCard";
import { ChecklistCard } from "../blocks/ChecklistCard";
import { ChoiceCard } from "../blocks/ChoiceCard";
import { FlowCard } from "../blocks/FlowCard";
import { FramesCard } from "../blocks/FramesCard";
import { KeywordCard } from "../blocks/KeywordCard";
import { ResultsRow } from "../blocks/ResultsRow";
import { PhotoCard } from "../blocks/PhotoCard";
import { ScreenCard } from "../blocks/ScreenCard";
import { SlidesCard } from "../blocks/SlidesCard";
import { StatCard } from "../blocks/StatCard";
import { StepCard } from "../blocks/StepCard";
import { StickerPop } from "../blocks/StickerPop";
import { TimerCard } from "../blocks/TimerCard";
import { TitleCard } from "../blocks/TitleCard";
import { ViewsCard } from "../blocks/ViewsCard";
import { VisualCard } from "../blocks/VisualCard";

// fromSec/toSec: секунды в ИСХОДНОМ видео (до вырезания пауз), их пересчитывает timeline.ts.
// mode "split": карточка в верхней половине (экран разрезан); "pop": наклейка поверх видео.
export type Scene = {
  readonly fromSec: number;
  readonly toSec: number;
  readonly render: () => ReactNode;
  readonly mode?: "split" | "pop";
};

export const PLAN_IDS = [
  "video1",
  "video2",
  "s8343",
  "s8344",
  "s8345",
  "s8347",
  "s8348",
  "s8349",
  "sb8348",
  "sb8343",
  "sb8344",
  "sb8345",
  "sb8347",
  "sb8349",
] as const;

export type PlanId = (typeof PLAN_IDS)[number];

// План сцен по расшифровке речи: что показываем и когда.
// Приоритет картинкам: крупные анимированные эмодзи, скриншоты, запись сайта, слайды.
// Текст только короткий (1-3 слова).

const title = (text: string, subtitle?: string) => (): ReactNode =>
  createElement(TitleCard, { title: text, subtitle });

const visual = (
  fromSec: number,
  toSec: number,
  emoji: string,
  label?: string,
): Scene => ({
  fromSec,
  toSec,
  render: () => createElement(VisualCard, { emoji, label }),
});

const pop = (
  fromSec: number,
  toSec: number,
  emoji: string,
  side: "left" | "right",
): Scene => ({
  fromSec,
  toSec,
  mode: "pop",
  render: () => createElement(StickerPop, { emoji, side }),
});

const video1: readonly Scene[] = [
  {
    fromSec: 0.2,
    toSec: 4.7,
    render: () =>
      createElement(TimerCard, {
        title: "Выступление на английском",
        value: "20",
        unit: "минут до выхода",
      }),
  },
  {
    fromSec: 5.6,
    toSec: 15.8,
    render: () =>
      createElement(ChoiceCard, {
        title: "Какой образ выбрать?",
        options: ["Образ 1", "Образ 2", "Образ 3"],
      }),
  },
  {
    fromSec: 16.4,
    toSec: 20.2,
    render: () =>
      createElement(ChargeCard, { title: "Телефон", label: "Ставлю на зарядку" }),
  },
];

const video2: readonly Scene[] = [
  { fromSec: 0.1, toSec: 2.6, render: title("Учимся у топ-авторов", "без дорогих курсов") },
  {
    fromSec: 2.6,
    toSec: 5.0,
    render: () =>
      createElement(StatCard, {
        title: "Курс стоит",
        value: "$500 000",
        label: "а можно бесплатно",
        strike: true,
      }),
  },
  {
    fromSec: 5.0,
    toSec: 8.0,
    render: () =>
      createElement(StepCard, {
        step: 1,
        total: 4,
        title: "Берём видео автора",
        hint: "скачиваем или записываем экран",
      }),
  },
  {
    fromSec: 8.0,
    toSec: 10.0,
    render: () =>
      createElement(FlowCard, {
        title: "Закидываем в чат",
        items: ["Видео автора", "ChatGPT"],
      }),
  },
  {
    fromSec: 10.0,
    toSec: 12.1,
    render: () => createElement(FramesCard, { title: "Раскадровка" }),
  },
  {
    fromSec: 12.1,
    toSec: 15.0,
    render: () =>
      createElement(StepCard, {
        step: 2,
        total: 4,
        title: "Обсуждаем каждый кадр",
        hint: "по одному, отдельно",
      }),
  },
  {
    fromSec: 15.0,
    toSec: 19.7,
    render: () =>
      createElement(ChecklistCard, {
        title: "Просим у ChatGPT",
        items: ["Разложить кадр по композиции", "Объяснить, почему этот приём"],
      }),
  },
  { fromSec: 19.7, toSec: 22.0, render: title("Почему здесь этот приём?") },
  {
    fromSec: 22.0,
    toSec: 25.0,
    render: () =>
      createElement(StepCard, {
        step: 3,
        total: 4,
        title: "Понимаем ход мысли автора",
      }),
  },
  {
    fromSec: 25.0,
    toSec: 28.0,
    render: () =>
      createElement(StepCard, {
        step: 4,
        total: 4,
        title: "Повторяем на практике",
        hint: "так знания закрепляются",
      }),
  },
  {
    fromSec: 28.0,
    toSec: 30.1,
    render: () =>
      createElement(FlowCard, {
        title: "Просим ChatGPT",
        items: ["Взять элементы из видео", "Сделать своё"],
      }),
  },
  {
    fromSec: 30.1,
    toSec: 33.9,
    render: () =>
      createElement(ChecklistCard, { title: "Какие элементы", items: ["Камеры", "Монтаж"] }),
  },
  { fromSec: 33.9, toSec: 37.0, render: title("Своё в том же стиле", "с теми же решениями") },
  { fromSec: 37.0, toSec: 40.0, render: title("Ещё лайфхаки", "в описании ↓") },
];

// Ролики про просмотры: "не набрало" -> 5 версий в trial -> набрало.
const SHOTS = "assets/screens/slezy";

const lowViews = (fromSec: number, toSec: number): Scene => ({
  fromSec,
  toSec,
  render: () =>
    createElement(ViewsCard, {
      image: `${SHOTS}/views-1392.jpg`,
      chip: "Было",
      views: "1 392",
      caption: "просмотров за несколько дней",
      tone: "bad",
    }),
});

const versionsFlow = (fromSec: number, toSec: number): Scene => ({
  fromSec,
  toSec,
  render: () =>
    createElement(FlowCard, {
      title: "Что я сделала",
      items: ["Тот же ролик", "5 версий", "Trial Reels"],
    }),
});

const results = (fromSec: number, toSec: number): Scene => ({
  fromSec,
  toSec,
  render: () =>
    createElement(ResultsRow, {
      title: "Что получилось",
      results: [
        { image: `${SHOTS}/views-3470.jpg`, views: 3470 },
        { image: `${SHOTS}/views-3462-a.jpg`, views: 3462 },
        { image: `${SHOTS}/views-3462-b.jpg`, views: 3462 },
        { image: `${SHOTS}/views-57k.jpg`, views: 57200 },
      ],
      winnerIndex: 3,
    }),
});

const inDescription = (fromSec: number, toSec: number): Scene =>
  visual(fromSec, toSec, "speech", "в описании ↓");

const s8343: readonly Scene[] = [
  pop(0.3, 2.0, "think", "right"),
  lowViews(2.2, 6.2),
  pop(7.0, 8.7, "sad", "left"),
  versionsFlow(10.0, 14.4),
  results(14.8, 18.8),
  pop(18.9, 20.1, "mind-blown", "right"),
  inDescription(20.4, 23.4),
];

const s8344: readonly Scene[] = [
  pop(0.3, 2.2, "think", "right"),
  pop(2.4, 4.2, "laptop", "left"),
  lowViews(4.6, 8.0),
  pop(8.3, 10.0, "sad", "right"),
  versionsFlow(10.6, 15.0),
  results(15.5, 19.2),
  pop(19.3, 21.0, "mind-blown", "left"),
  inDescription(21.2, 24.0),
];

const s8345: readonly Scene[] = [
  pop(0.3, 3.6, "sad", "right"),
  lowViews(4.8, 8.2),
  versionsFlow(9.9, 14.0),
  results(14.5, 17.8),
  pop(16.0, 17.6, "wow", "left"),
  visual(18.0, 22.0, "robot", "алгоритм"),
  inDescription(22.4, 25.2),
];

// Ролики про сайт и презентацию.
const SITE = "site-scroll.mp4";
const SLIDES = `${SHOTS}/slide`;

const site = (
  fromSec: number,
  toSec: number,
  startFromSec: number,
  label: string,
  caption: string,
): Scene => ({
  fromSec,
  toSec,
  render: () =>
    createElement(ScreenCard, {
      video: SITE,
      startFromSec,
      chip: "Мой сайт",
      label,
      caption,
    }),
});

const slides = (
  fromSec: number,
  toSec: number,
  names: readonly string[],
  mode: "fan" | "carousel" = "fan",
): Scene => ({
  fromSec,
  toSec,
  render: () =>
    createElement(SlidesCard, {
      chip: "Моя презентация",
      slides: names.map((n) => `${SLIDES}-${n}.jpg`),
      mode,
    }),
});

const s8347: readonly Scene[] = [
  pop(0.4, 2.2, "nails", "right"),
  pop(2.4, 4.2, "money-wings", "left"),
  pop(4.4, 5.9, "sad", "right"),
  pop(6.3, 8.2, "think", "left"),
  visual(8.4, 12.0, "money-wings", "кинули на деньги"),
  visual(12.2, 15.5, "laptop", "вайб-кодинг"),
  pop(15.8, 17.6, "think", "right"),
  pop(18.8, 20.6, "rocket", "left"),
  site(20.9, 25.2, 0, "Сайт", "сделала сама"),
  site(25.3, 29.3, 9, "Вау", "раньше так не умела"),
  slides(29.4, 33.4, ["01", "02", "03"]),
  slides(33.5, 37.4, ["04", "06", "18"]),
  visual(38.0, 41.4, "cart", "заказы?"),
  pop(42.0, 43.8, "fire", "right"),
  visual(44.4, 47.4, "speech", "нужен сайт?"),
  visual(47.6, 50.1, "sparkles", "в описании ↓"),
];

const s8348: readonly Scene[] = [
  pop(0.4, 2.4, "nails", "right"),
  visual(2.6, 6.0, "laptop", "вайб-кодинг"),
  pop(6.2, 7.8, "sad", "left"),
  visual(8.2, 10.5, "money-wings", "заработать"),
  site(10.6, 14.6, 2, "Сайт", "сделала вчера"),
  slides(14.7, 18.6, ["01", "02", "03"]),
  slides(18.7, 22.4, ["04", "06", "18"]),
  visual(22.6, 25.6, "trophy", "у мужчин круче"),
  pop(26.0, 28.0, "think", "right"),
  visual(28.4, 31.2, "eyes", "как вам результат?"),
  visual(31.6, 35.6, "handshake", "сделаю или научу"),
  visual(36.2, 38.8, "sparkles", "в описании ↓"),
];

const s8349: readonly Scene[] = [
  pop(0.3, 2.6, "nails", "right"),
  visual(2.6, 6.4, "laptop", "вайб-кодинг"),
  pop(6.6, 8.8, "wow", "left"),
  site(9.8, 15.0, 4, "Сайт", "за пару дней"),
  {
    fromSec: 15.2,
    toSec: 19.0,
    render: () =>
      createElement(FlowCard, {
        title: "Как опубликовала",
        items: ["Хостинг", "Домен", "Сайт онлайн"],
      }),
  },
  visual(19.4, 23.2, "rocket", "есть надежда?"),
  slides(24.4, 29.6, ["01", "02", "03", "04"]),
  visual(30.2, 33.8, "think", "есть ли мне место?"),
  visual(34.2, 37.6, "eyes", "продолжать?"),
];

// Песочница для нового оформления (ролик 8348): без эмодзи, минимум текста, длинные вставки сайта и слайдов.
const keyword = (fromSec: number, toSec: number, word: string, hint?: string): Scene => ({
  fromSec,
  toSec,
  render: () => createElement(KeywordCard, { word, hint }),
});

const STOCK = "assets/stock";

const photo = (fromSec: number, toSec: number, name: string, chip: string): Scene => ({
  fromSec,
  toSec,
  render: () => createElement(PhotoCard, { image: `${STOCK}/${name}.jpg`, chip }),
});

// Между вставками оставляем паузу не короче 0,6 с, чтобы они не слипались.
const sb8348: readonly Scene[] = [
  photo(2.5, 5.6, "coding", "вайб-кодинг"),
  photo(7.4, 10.0, "woman", "я тоже хочу"),
  site(10.6, 14.2, 2, "Сайт", "сделала вчера"),
  slides(14.9, 22.0, ["01", "02", "03", "04"], "carousel"),
  photo(22.6, 25.4, "silhouette", "у мужчин круче"),
  photo(28.4, 30.8, "growth", "результат?"),
  photo(31.6, 35.0, "teaching", "научу"),
  keyword(36.2, 38.7, "описание ↓"),
];

// Остальные ролики в новом формате (v2): те же приёмы, что в песочнице.
const flow = (fromSec: number, toSec: number, title: string, items: readonly string[]): Scene => ({
  fromSec,
  toSec,
  render: () => createElement(FlowCard, { title, items }),
});

const sb8343: readonly Scene[] = [
  lowViews(2.2, 5.6),
  versionsFlow(10.0, 14.0),
  results(14.7, 17.9),
  photo(18.5, 20.1, "confused", "в чём логика?"),
  keyword(20.7, 23.0, "описание ↓"),
];

const sb8344: readonly Scene[] = [
  photo(2.4, 4.0, "woman", "несколько дней"),
  lowViews(4.6, 7.8),
  versionsFlow(10.6, 14.6),
  results(15.3, 18.6),
  photo(19.2, 20.8, "confused", "как так?"),
  keyword(21.4, 23.9, "описание ↓"),
];

const sb8345: readonly Scene[] = [
  photo(0.4, 3.6, "tired", "устала"),
  lowViews(4.4, 7.8),
  versionsFlow(9.9, 13.6),
  results(14.3, 17.3),
  photo(18.0, 21.6, "algorithm", "алгоритм"),
  keyword(22.3, 25.0, "описание ↓"),
];

const sb8347: readonly Scene[] = [
  photo(0.4, 3.4, "woman", "хочу зарабатывать"),
  photo(6.6, 11.4, "coins", "кинули на деньги"),
  photo(12.0, 15.4, "coding", "вайб-кодинг"),
  site(20.9, 29.1, 0, "Сайт", "сделала сама"),
  slides(29.7, 37.5, ["01", "02", "03", "04"], "carousel"),
  photo(38.1, 41.2, "growth", "заказы?"),
  keyword(44.6, 47.2, "нужен сайт?"),
  keyword(47.8, 50.1, "описание ↓"),
];

const sb8349: readonly Scene[] = [
  photo(3.0, 6.4, "coding", "вайб-кодинг"),
  site(9.8, 15.0, 4, "Сайт", "за пару дней"),
  flow(15.6, 19.0, "Как опубликовала", ["Хостинг", "Домен", "Сайт онлайн"]),
  photo(19.6, 23.0, "hope", "есть надежда?"),
  slides(24.4, 29.6, ["01", "02", "03", "04"], "carousel"),
  photo(30.2, 33.6, "silhouette", "есть ли место?"),
  keyword(34.2, 37.5, "продолжать?"),
];

export const PLANS: Record<PlanId, readonly Scene[]> = {
  video1,
  video2,
  s8343,
  s8344,
  s8345,
  s8347,
  s8348,
  s8349,
  sb8348,
  sb8343,
  sb8344,
  sb8345,
  sb8347,
  sb8349,
};

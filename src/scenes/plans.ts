import { createElement, ReactNode } from "react";
import { ChargeCard } from "../blocks/ChargeCard";
import { ChecklistCard } from "../blocks/ChecklistCard";
import { ChoiceCard } from "../blocks/ChoiceCard";
import { FlowCard } from "../blocks/FlowCard";
import { FramesCard } from "../blocks/FramesCard";
import { ResultsRow } from "../blocks/ResultsRow";
import { ScreenCard } from "../blocks/ScreenCard";
import { SlidesCard } from "../blocks/SlidesCard";
import { StatCard } from "../blocks/StatCard";
import { StepCard } from "../blocks/StepCard";
import { TimerCard } from "../blocks/TimerCard";
import { TitleCard } from "../blocks/TitleCard";
import { ViewsCard } from "../blocks/ViewsCard";

export type Scene = {
  readonly fromSec: number;
  readonly toSec: number;
  readonly render: () => ReactNode;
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
] as const;

export type PlanId = (typeof PLAN_IDS)[number];

// План сцен по расшифровке речи: что показываем сверху и когда.
// Блоки короткие (2-4 секунды), чтобы картинка менялась в темпе речи.

const title = (text: string, subtitle?: string) => (): ReactNode =>
  createElement(TitleCard, { title: text, subtitle });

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

const lowViews = (): ReactNode =>
  createElement(ViewsCard, {
    image: `${SHOTS}/views-1392.jpg`,
    chip: "Было",
    views: "1 392",
    caption: "просмотров за несколько дней",
    tone: "bad",
  });

const versionsFlow = (): ReactNode =>
  createElement(FlowCard, {
    title: "Что я сделала",
    items: ["Тот же ролик", "5 версий", "Trial Reels"],
  });

const results = (): ReactNode =>
  createElement(ResultsRow, {
    title: "Что получилось",
    results: [
      { image: `${SHOTS}/views-3470.jpg`, views: 3470 },
      { image: `${SHOTS}/views-3462-a.jpg`, views: 3462 },
      { image: `${SHOTS}/views-3462-b.jpg`, views: 3462 },
      { image: `${SHOTS}/views-57k.jpg`, views: 57200 },
    ],
    winnerIndex: 3,
  });

const inDescription = title("Как я это сделала", "в описании ↓");

const s8343: readonly Scene[] = [
  { fromSec: 2.2, toSec: 5.4, render: lowViews },
  { fromSec: 11.0, toSec: 14.0, render: versionsFlow },
  { fromSec: 15.2, toSec: 18.7, render: results },
  { fromSec: 20.2, toSec: 22.8, render: inDescription },
];

const s8344: readonly Scene[] = [
  { fromSec: 4.6, toSec: 7.8, render: lowViews },
  { fromSec: 11.2, toSec: 14.2, render: versionsFlow },
  { fromSec: 15.6, toSec: 19.2, render: results },
  { fromSec: 20.6, toSec: 23.4, render: inDescription },
];

const s8345: readonly Scene[] = [
  { fromSec: 4.8, toSec: 7.9, render: lowViews },
  { fromSec: 9.4, toSec: 12.9, render: versionsFlow },
  { fromSec: 14.6, toSec: 17.6, render: results },
  { fromSec: 18.4, toSec: 21.4, render: title("Дело не в роликах", "а в алгоритме") },
  { fromSec: 22.6, toSec: 25.0, render: inDescription },
];

// Ролики про сайт и презентацию.
const SITE = "site-scroll.mp4";
const SLIDES = `${SHOTS}/slide`;

const site = (startFromSec: number, label: string, caption: string) => (): ReactNode =>
  createElement(ScreenCard, {
    video: SITE,
    startFromSec,
    chip: "Мой сайт",
    label,
    caption,
  });

const slides = (names: readonly string[]) => (): ReactNode =>
  createElement(SlidesCard, {
    chip: "Моя презентация",
    slides: names.map((n) => `${SLIDES}-${n}.jpg`),
  });

const s8347: readonly Scene[] = [
  { fromSec: 0.4, toSec: 3.0, render: title("Да, я блондинка", "хочу хорошо зарабатывать") },
  { fromSec: 3.2, toSec: 6.4, render: title("Я ничего не умела", "и решила доказать") },
  { fromSec: 7.6, toSec: 11.0, render: title("Доказать себе", "и бывшему партнёру") },
  { fromSec: 12.4, toSec: 15.4, render: title("Решила учиться", "веб-кодингу") },
  { fromSec: 17.4, toSec: 20.6, render: title("Что я сделала", "за пару дней") },
  { fromSec: 21.5, toSec: 25.2, render: site(0, "Сайт", "сделала сама") },
  { fromSec: 25.3, toSec: 29.3, render: site(9, "Вау", "раньше я так не умела") },
  { fromSec: 29.6, toSec: 33.2, render: slides(["01", "02", "03"]) },
  { fromSec: 33.4, toSec: 37.8, render: slides(["04", "06", "18"]) },
  { fromSec: 38.2, toSec: 41.4, render: title("Будут ли заказы?", "не знаю") },
  { fromSec: 41.8, toSec: 44.8, render: title("Крутая тема") },
  { fromSec: 45.2, toSec: 47.5, render: title("Нужен сайт?") },
  { fromSec: 47.7, toSec: 50.1, render: title("Пишите", "в комментариях ↓") },
];

const s8348: readonly Scene[] = [
  { fromSec: 0.4, toSec: 3.4, render: title("«Ты блондинка»", "ничего не сможешь") },
  { fromSec: 3.7, toSec: 7.2, render: title("Так и есть?") },
  { fromSec: 7.6, toSec: 10.4, render: title("Но я хочу зарабатывать") },
  { fromSec: 10.7, toSec: 14.4, render: site(2, "Сайт", "сделала вчера") },
  { fromSec: 14.8, toSec: 19.4, render: slides(["01", "02", "03"]) },
  { fromSec: 20.2, toSec: 25.0, render: title("Мужчины делают круче", "я пока так не умею") },
  { fromSec: 27.4, toSec: 30.8, render: title("Как вам результат?", "получается ли?") },
  {
    fromSec: 31.2,
    toSec: 35.2,
    render: () =>
      createElement(FlowCard, {
        title: "Я готова",
        items: ["Сделать для вас", "Или научить"],
      }),
  },
  { fromSec: 36.4, toSec: 38.8, render: title("Читайте описание", "↓") },
];

const s8349: readonly Scene[] = [
  { fromSec: 0.4, toSec: 3.0, render: title("«Ты блондинка»", "говорили парни") },
  { fromSec: 3.2, toSec: 7.0, render: title("«Лучше туда не лезть»") },
  { fromSec: 7.6, toSec: 10.0, render: title("Но я полезла") },
  { fromSec: 10.2, toSec: 14.4, render: site(4, "Сайт", "за пару дней") },
  {
    fromSec: 14.8,
    toSec: 19.2,
    render: () =>
      createElement(FlowCard, {
        title: "Как опубликовала",
        items: ["Хостинг", "Домен", "Сайт онлайн"],
      }),
  },
  { fromSec: 19.8, toSec: 23.0, render: title("Есть ли надежда?") },
  { fromSec: 25.0, toSec: 29.4, render: slides(["01", "02", "03"]) },
  { fromSec: 30.0, toSec: 34.0, render: title("Есть ли мне место", "в веб-кодинге?") },
  { fromSec: 34.4, toSec: 37.6, render: title("Продолжать или бросить?") },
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
};

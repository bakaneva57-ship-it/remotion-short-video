import { createElement, ReactNode } from "react";
import { ChargeCard } from "../blocks/ChargeCard";
import { ChecklistCard } from "../blocks/ChecklistCard";
import { ChoiceCard } from "../blocks/ChoiceCard";
import { FlowCard } from "../blocks/FlowCard";
import { FramesCard } from "../blocks/FramesCard";
import { StatCard } from "../blocks/StatCard";
import { StepCard } from "../blocks/StepCard";
import { ResultsRow } from "../blocks/ResultsRow";
import { TimerCard } from "../blocks/TimerCard";
import { TitleCard } from "../blocks/TitleCard";
import { ViewsCard } from "../blocks/ViewsCard";

export type Scene = {
  readonly fromSec: number;
  readonly toSec: number;
  readonly render: () => ReactNode;
};

export type PlanId = "video1" | "video2" | "s8343" | "s8344" | "s8345";

// План сцен по расшифровке речи: что показываем сверху и когда.
// Блоки короткие (2-4 секунды), чтобы картинка менялась в темпе речи.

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
      createElement(ChargeCard, {
        title: "Телефон",
        label: "Ставлю на зарядку",
      }),
  },
];

const video2: readonly Scene[] = [
  {
    fromSec: 0.1,
    toSec: 2.6,
    render: () =>
      createElement(TitleCard, {
        title: "Учимся у топ-авторов",
        subtitle: "без дорогих курсов",
      }),
  },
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
  {
    fromSec: 19.7,
    toSec: 22.0,
    render: () =>
      createElement(TitleCard, {
        title: "Почему здесь этот приём?",
      }),
  },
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
      createElement(ChecklistCard, {
        title: "Какие элементы",
        items: ["Камеры", "Монтаж"],
      }),
  },
  {
    fromSec: 33.9,
    toSec: 37.0,
    render: () =>
      createElement(TitleCard, {
        title: "Своё в том же стиле",
        subtitle: "с теми же решениями",
      }),
  },
  {
    fromSec: 37.0,
    toSec: 40.0,
    render: () =>
      createElement(TitleCard, {
        title: "Ещё лайфхаки",
        subtitle: "в описании ↓",
      }),
  },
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

const inDescription = (): ReactNode =>
  createElement(TitleCard, { title: "Как я это сделала", subtitle: "в описании ↓" });

const s8343: readonly Scene[] = [
  { fromSec: 2.1, toSec: 6.9, render: lowViews },
  { fromSec: 10.8, toSec: 14.9, render: versionsFlow },
  { fromSec: 15.1, toSec: 19.6, render: results },
  { fromSec: 20.2, toSec: 23.5, render: inDescription },
];

const s8344: readonly Scene[] = [
  { fromSec: 4.4, toSec: 9.0, render: lowViews },
  { fromSec: 11.0, toSec: 14.9, render: versionsFlow },
  { fromSec: 15.4, toSec: 20.2, render: results },
  { fromSec: 20.4, toSec: 24.0, render: inDescription },
];

const s8345: readonly Scene[] = [
  { fromSec: 4.6, toSec: 8.8, render: lowViews },
  { fromSec: 9.2, toSec: 14.4, render: versionsFlow },
  { fromSec: 14.6, toSec: 17.9, render: results },
  {
    fromSec: 18.0,
    toSec: 22.0,
    render: () =>
      createElement(TitleCard, {
        title: "Дело не в роликах",
        subtitle: "а в алгоритме",
      }),
  },
  { fromSec: 22.4, toSec: 25.2, render: inDescription },
];

export const PLANS: Record<PlanId, readonly Scene[]> = {
  video1,
  video2,
  s8343,
  s8344,
  s8345,
};

import { createElement, ReactNode } from "react";
import { ChargeCard } from "../blocks/ChargeCard";
import { ChecklistCard } from "../blocks/ChecklistCard";
import { ChoiceCard } from "../blocks/ChoiceCard";
import { FlowCard } from "../blocks/FlowCard";
import { FramesCard } from "../blocks/FramesCard";
import { StatCard } from "../blocks/StatCard";
import { StepCard } from "../blocks/StepCard";
import { TimerCard } from "../blocks/TimerCard";
import { TitleCard } from "../blocks/TitleCard";

export type Scene = {
  readonly fromSec: number;
  readonly toSec: number;
  readonly render: () => ReactNode;
};

export type PlanId = "video1" | "video2";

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

export const PLANS: Record<PlanId, readonly Scene[]> = { video1, video2 };

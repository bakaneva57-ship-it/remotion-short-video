import { createElement, ReactNode } from "react";
import {
  ButtonsCard,
  ErrorCard,
  GenerateCard,
  MixerCard,
  PromptCard,
  SliderCard,
  TeamCard,
  ToggleCard,
  VideoClipsCard,
} from "./props";

// Времена: секунды в ИСХОДНОМ видео (до вырезания пауз); их пересчитывает Reel80.
export type PropScene = {
  readonly fromSec: number;
  readonly toSec: number;
  readonly render: () => ReactNode;
};

// Пробный ролик "проба монтаж 2": что показываем под каждую мысль.
export const P2_PROPS: readonly PropScene[] = [
  // "по одной кнопке": курсор жмёт кнопку
  { fromSec: 4.6, toSec: 7.1, render: () => createElement(GenerateCard, { clickAt: 5.75 }) },
  // "сотрудник или команда сотрудников"
  { fromSec: 15.2, toSec: 18.3, render: () => createElement(TeamCard, { teamAt: 16.3 }) },
  // "один пишет биты, один на барабане, другой на гитаре, третий поёт ... не умеешь управлять"
  // видео-вставки на слова: биты (пластинка), барабан, гитара, поёт (певица)
  {
    fromSec: 19.3,
    toSec: 24.95,
    render: () =>
      createElement(VideoClipsCard, {
        clips: [
          { src: "assets/stock/video/vinyl.mp4", label: "биты", fromAt: 19.3 },
          { src: "assets/stock/video/drums.mp4", label: "барабан", fromAt: 21.95 },
          { src: "assets/stock/video/guitar.mp4", label: "гитара", fromAt: 22.9 },
          { src: "assets/stock/video/singer.mp4", label: "вокал", fromAt: 23.7 },
        ],
      }),
  },
  // "не умеешь всеми ими управлять": микшер уходит в перегруз
  {
    fromSec: 25.1,
    toSec: 28.3,
    render: () => createElement(MixerCard, { activeAt: [], chaosAt: 25.5 }),
  },
  // "нейронка выдаст картинку, но вкус и смысл твои"
  {
    fromSec: 28.7,
    toSec: 33.3,
    render: () => createElement(PromptCard, { tasteAt: 30.39, meaningAt: 30.75 }),
  },
  // "получается херня"
  { fromSec: 37.4, toSec: 41.0, render: () => createElement(ErrorCard, { shakeAt: 38.3 }) },
  // "тыкать на кнопки"
  {
    fromSec: 41.4,
    toSec: 44.9,
    render: () => createElement(ButtonsCard, { clicksAt: [41.9, 42.6, 43.25, 43.8, 44.4] }),
  },
  // "умение ими управлять"
  { fromSec: 45.3, toSec: 47.1, render: () => createElement(SliderCard, { fromAt: 45.4, toAt: 46.6 }) },
  // "читай описание"
  { fromSec: 50.5, toSec: 53.5, render: () => createElement(ToggleCard, { onAt: 52.0 }) },
];

// Моменты, когда картинка становится чёрно-белой ("останутся не у дел")
export const P2_GRAY: readonly (readonly [number, number])[] = [[10.1, 11.3]];

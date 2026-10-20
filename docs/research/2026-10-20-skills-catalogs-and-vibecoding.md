# Каталоги навыков Claude, подход к вайбкодингу и архитектура Remotion-проекта

Дата: 2026-10-20. Источники в основном сторонние обзоры, а не сами репозитории GitHub. Звёзды и число установок взяты с сайтов-зеркал и могут быть неточными. Лицензии и поддержку репозиториев не проверяли.

Сторонние навыки работают с полными правами агента: перед установкой каждый нужно просматривать.

## Каталоги навыков

- [ComposioHQ/awesome-claude-skills](https://www.context-awesome.com/list/ComposioHQ/awesome-claude-skills): самый крупный, 1000+ навыков, MIT.
- [BehiSecc/awesome-claude-skills](https://www.context-awesome.com/list/BehiSecc/awesome-claude-skills): 13 категорий.
- [VoltAgent/awesome-agent-skills](https://gittrend.io/repo/VoltAgent/awesome-agent-skills): подходит и для Codex, Gemini CLI, Cursor.
- Официальный [anthropics/skills](https://vibeindex.ai/collection/anthropics/skills). Число навыков в источниках расходится (17, 18 или 21): точный список смотреть в папке `skills/` репозитория.

Большие списки целиком не ставить, выбирать по задаче.

## Выбор для нашего проекта

| Что | Зачем | Статус |
|---|---|---|
| [remotion-dev/skills](https://www.remotion.dev/docs/ai/skills) | Правильный код Remotion: анимации, субтитры, рендер | Установлено (12 навыков в `.claude/skills`) |
| `frontend-design` (anthropics/skills) | Качество интерфейсных блоков верхнего слоя | Рекомендовано |
| `skill-creator` (anthropics/skills) | Свои навыки (например, «мой стиль субтитров») | Позже |
| [Superpowers](https://www.mindstudio.ai/blog/how-to-use-superpowers-plugin-claude-code) (obra) | Процесс: обсуждение, план, мелкие задачи, ревью | Спорно: для видео тяжеловат |
| [Навыки Tella](https://www.tella.com/blog/best-claude-code-skills) | Вырезание пауз по точным границам слов | Если нужен авто-монтаж пауз |
| GigaAM / onnx-asr | Русская речь вместо Whisper | После теста на нашем ролике |
| HeroUI | Готовые стили карточек | После первой версии верхнего слоя |

Пакеты Remotion для стиля из примеров: `@remotion/transitions`, `@remotion/lottie`, `@remotion/three`, `@remotion/shapes`, `@remotion/motion-blur` ([API](https://www.remotion.dev/api)).

## Вайбкодинг: что советуют источники

Источники: [movez](https://movez.substack.com/p/how-to-master-claude-code-10-techniques), [ClaudeLog](https://claudelog.com/faqs/how-to-do-vibe-coding/). Это сторонние советы, а не документация Anthropic.

1. Сначала план (режим плана: агент ничего не меняет, показывает план).
2. Маленькие шаги: широкий запрос даёт большие правки, которые нечем проверить.
3. Короткий `CLAUDE.md` с правилами проекта (пример из источника: 100 строк лучше 1000).
4. Коммиты в git как точки отката. **У проекта пока нет git.**
5. Проверять результат: выглядит готовым, но может не работать. Рендер проверять по кадру, а не по коду выхода.
6. Новый контекст, если агент застрял на одной ошибке.

## Архитектура Remotion-проекта

Из источников ([remotion-best-practices](https://skillselion.com/skills/guanyang/antigravity-skills/remotion-best-practices)):
- анимация от номера кадра (`useCurrentFrame`, `interpolate`); `interpolate` лучше `spring`, если не нужна физика;
- ресурсы в `public/`, подключение через `staticFile()`;
- параметризация схемой Zod: один шаблон, много роликов;
- сцены из `Sequence` и переиспользуемых блоков.

О шаблонах папок и дизайн-токенах источники ничего не нашли. Ниже **наше предложение**, а не найденная практика:

```
src/
  tokens/      цвета, шрифты, отступы
  blocks/      блоки интерфейса: REC-карточка, чат-пузырь, волна, тумблер, плеер файла
  scenes/      сцены из блоков под смысловой кусок речи
  captions/    субтитры по словам
data/          расшифровка и план сцен в JSON для каждого ролика
public/        видео, шрифты, иконки
```

Поток: запись → расшифровка → план сцен → правки в Studio → один финальный рендер.

## Следующий шаг (предложен, ждёт подтверждения)

`git init`, короткий `CLAUDE.md`, каркас папок выше, затем `frontend-design` и первые блоки.

# «А что если…» — AI-ролики без лица (формат Content Factory, своя сборка)

| Поле | Значение |
|---|---|
| Код проекта | `what-if` |
| Формат / стиль | вопрос «Что, если…» → нарастание по блокам 10 с; стиль-образец «Heatwave Park» (низкополигональный пастельный город, счётчик слева, шкала справа, курсивная подпись с бирюзовым словом) |
| Статус | первый черновик 3.11 |
| Как делаем | видео Seedance 2.0 Mini 720p в Magnific (2 блока × 10 с = 2 800 кр.), голос Fish, надписи и сборка Remotion |
| Код | `engine/remotion/src/whatif/`, композиция `WhatIf-claude-president` |
| Рабочие файлы | `~/Movies/vibe-work/what-if-claude/` (блоки, контактные листы, голос), копии блоков в `engine/remotion/public/whatif/` |
| Готовое | `~/Movies/Ролики/ЧЕРНОВИКИ/what-if-claude-president-черновик.mp4` |
| Исследование | [`knowledge/research/2026-11-03-higgsfield-skills-and-ai-video-cost.md`](../../knowledge/research/2026-11-03-higgsfield-skills-and-ai-video-cost.md) |

Схема взята из навыка `higgsfield-faceless-video` (MIT): блоки 10 с, 3–5 планов на блок с размерами WIDE/MEDIUM/CU,
«сквозной» объект, проверка первого блока до генерации остальных, голос без ускорения. В промптах видео — «No text, no letters, no logos»:
весь текст делаем в Remotion. Людей — безликими фигурками (бан на Pixar-персонажей).

Ролики: [`videos/claude-president`](videos/claude-president/PASSPORT.md).

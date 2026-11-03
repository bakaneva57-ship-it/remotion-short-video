# GigaAM против Whisper и связка Claude + Remotion + Storybook + дизайн-система

Дата: 2026-10-20. Видео-референс (связка Пронина) не видели: разбор по описанию пользователя.

## GigaAM или Whisper для русского

Для русского GigaAM, скорее всего, лучше, но замеров на нашем аудио нет.

- [Статья GigaAM, Interspeech 2025](https://arxiv.org/abs/2506.01192): заявлено, что лучшая русская модель на 50% лучше Whisper-large-v3. Модели открыты (MIT).
- Карточка модели ([Mixpeek](https://mixpeek.com/model/ai-sage/GigaAM-Multilingual)), Common Voice RU: 5,1–7,1% ошибок против 9,1% у Whisper large v3. Там не воспроизводили. На английском Whisper лучше.
- Цифры разных источников расходятся: [gigastt](https://docs.rs/crate/gigastt/0.9.3) в одной версии даёт 10,4% против 18%, в другой 5,3%.
- Подвох: нам нужны тайминги по каждому слову (подсветка слова). Официальный пакет [GigaAM](https://github.com/salute-developers/GigaAM) их умеет, но режет аудио на куски по 25 секунд. [onnx-asr](https://pypi.org/p/onnx-asr/) поддерживает GigaAM v2/v3 и даёт тайминги токенов. У Rust-сервера gigastt слова в примере вывода пустые.
- Сейчас в проекте стоит Whisper **medium**, не large-v3, с которым сравнивали.

План: прогнать наш ролик (`public/video.mp4`) через GigaAM (onnx-asr), сравнить с текущим `public/video.json`.

## Связка из видео

1. **Claude или Codex.** У Remotion есть официальные навыки для агентов: [remotion-dev/skills](https://www.remotion.dev/docs/ai/skills). Без них агент может выдумывать несуществующие методы.
2. **Remotion.** Готовые пакеты для визуала ([API](https://www.remotion.dev/api)): `@remotion/transitions`, `@remotion/lottie`, `@remotion/rive`, `@remotion/shapes`, `@remotion/motion-blur`, `@remotion/three`.
3. **Storybook.** Официального расширения для Remotion не найдено. Приём: оборачивать `<Player>` ([документация](https://www.remotion.dev/docs/player/player)) в истории Storybook. Есть сообщество [remocn](https://21st.dev/@kapishdima/library/remocn) с компонентами. Для одного ролика избыточен, окупается при постоянном потоке видео. Remotion Studio частично решает ту же задачу.
4. **Дизайн-система.** [HeroUI](https://heroui.com/llms-full.txt) v3: React + Tailwind v4 + React Aria. Лицензию источники называют по-разному (Apache 2.0 или MIT): проверить файл LICENSE. Компоненты рассчитаны на интерактивный интерфейс, в видео пригодится внешний вид. Как подключается Tailwind v4 в Remotion, не проверяли.

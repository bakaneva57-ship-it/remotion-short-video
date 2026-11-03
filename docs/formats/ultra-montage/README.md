# Формат A: Ультра-монтаж (реальный человек + моушен)

**Идея.** Видео с человеком, на котором слова не «лежат поверх кадра», а стоят в сцене: огромное слово за человеком (он частично закрывает буквы), маленькие слова вылетают по одному у груди в ритме речи, смены кадра с размытием.

Правила: [`rules.md`](rules.md). Грабли: [`pitfalls.md`](pitfalls.md). Тесты и решения: [`tests-log.md`](tests-log.md). Референсы: [`../../research/2026-10-24-ultra-reference-breakdown.md`](../../research/2026-10-24-ultra-reference-breakdown.md) (@gp__multimedia) и [`../../research/2026-10-26-best-montage-analysis.md`](../../research/2026-10-26-best-montage-analysis.md) (@tenfoldmarc и др.).

## Что внутри (файлы)

| Что | Где |
|---|---|
| Рабочий ролик (русская речь, 15 с) | `src/ultra/vlad/VladReel.tsx` (Studio: `Ultra-Vlad`) |
| Ролик-проба (ходьба, английские слова-заглушки) | `src/ultra/walk/WalkReel.tsx` (`Ultra-Walk`) |
| Привязка текста к стене | `src/ultra/PlaneText.tsx`, `src/ultra/PlaneTest.tsx` (`Ultra-PlaneTest`) |
| Слой «человек перед текстом» | `src/ultra/UltraOccluder.tsx` |
| Первая версия (подписи поверх, стеклянные карточки; отклонена) | `src/ultra/` (`Ultra-Montage`), `UltraTypography/Cards/Camera` |
| Маска человека | `scripts/make_matte.py` (RVM, модель `models/rvm_mobilenetv3_fp32.onnx`, лицензия GPL-3.0) |
| Трекинг плоскости | `scripts/track_plane.py` (`--similarity`, `--cuts`) |
| Цвет текста по фону | `scripts/pick_text_colors.py` → `src/ultra/vlad/contrast.json` |
| Слова по времени | `scripts/gigaam_transcribe.py` → `public/<имя>.json` |
| Очистка голоса | `models/voice-chain-outdoor.txt` (улица), `models/voice-chain.txt` (студия) |
| Звуки | `public/assets/sfx/` (`riser`, `bass-drop`, `counter-ticks`, `text-whoosh-1/2`, `glass-pop`, `click`, `switch`) |
| Иконки (3D-стекло, сгенерированы) | `public/assets/ultra/icons/` |

## Конвейер на новом ролике (по шагам)

1. Исходник в `inbox/<имя>.MOV` (копия; оригинал не трогать). Если он в iCloud и «облачный»: см. грабли.
2. Конвертация: `ffmpeg -i inbox/x.MOV -t <секунд> -vf "fps=30,scale=1080:1920" -c:v libx264 -crf 17 -pix_fmt yuv420p -g 30 public/x.mp4` (портрет; HEVC в Remotion не годится).
3. Слова по времени: `.venv/bin/python scripts/gigaam_transcribe.py public/x.mp4 public/x.json`.
4. Маска: `.venv/bin/python -I scripts/make_matte.py public/x.mp4 public/x-matte.mp4 --ratio 0.3`, затем «человек на прозрачном»: `ffmpeg -i x.mp4 -i x-matte.mp4 -filter_complex "[1:v]format=gray[m];[0:v][m]alphamerge" -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 2M -auto-alt-ref 0 -an public/x-person.webm`.
5. Трекинг: `scripts/track_plane.py public/x.mp4 public/x-plane.json --roi ... --matte public/x-matte.mp4 --similarity --cuts <реальные склейки>`. Проверить, что слова не «уплывают»; ненадёжные места пометить `plane: false`.
6. Удары (смысловые фразы), огромные слова, их цвет (`pick_text_colors.py`), склейки с протяжкой только на 2–3 местах.
7. Голос очистить, проверить RMS в паузах; SFX тихие.
8. Рендер: `npx remotion render <Composition> ~/Movies/Ролики/<имя>.mp4 --concurrency=2 --timeout=600000 --port=<свободный>`.

## Статус
Вторая версия `Ultra-Vlad` (звук, цвет, свайпы поправлены). **Оформление (шрифты, плашки, анимация вылета) пользователь назвал «доисторическим»**: переделываем по разбору ЛУЧШЕГО МОНТАЖА, с оригинальным, не заезженным стилем.

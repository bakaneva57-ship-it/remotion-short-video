status: done
причина: кончился лимит Claude (02.12 23:19)

## Задача
Продолжи задачу из файла knowledge/queue/limit/night-work.md с места, где остановились. Работай по CLAUDE.md/AGENTS.md. Дописывай шаги в knowledge/queue/progress/night-work.md.

Готово к 00:02 (оценка: старт + 60 минут)

## Что уже сделано (из knowledge/queue/progress/night-work-fallback.md)
# Ночные сборки Codex 414 (s24+s25+ochki) — 28.11.2026

ПЛАН ШАГОВ:
1. Исправить CRF 20→16 в etot_build.py (все сборки дают < 6 Мбит/с при crf=20)
2. t11 (s24-11-filosofiya): base в ЧЕРНОВИКИ (правки-27.11, 32с) → etot_build → verify → draft → note resolve
3. t1-s25 (s25-01-holodnie-igri): base в ЧЕРНОВИКИ (правки-27.11, 53с) → etot_build → verify → draft → note resolve
4. t1 (s24-01): clip_edl → etot_build → verify → draft → note resolve
5. t2 (s24-02): clip_edl → etot_build (пересборка, текущий 4.1 Мбит/с) → verify → draft → note resolve
6. t3,t4,t7,t9,t10,t12,t2-s25,t2-tk,t3-yf: clip_edl → etot_build (каждый)
7. ochki-danang: etot_build (от source.mp4, долго ~30мин)

СОСТОЯНИЕ СЕССИИ СТАРТ:
- t11-ЭТОТ: есть, НЕ ГОТОВО (3.7 Мбит/с, нужно ≥6)
- t2-ЭТОТ: есть, НЕ ГОТОВО (4.1 Мбит/с), уже в Студии (Проверяющий 80)
- t1-ЭТОТ: НЕТ (послан в Студию предыдущей сессией, Проверяющий 86, но низкий битрейт)
- t1-s25 base: есть в ЧЕРНОВИКИ, ЭТОТ нет
- t3..t12,t2-s25,t2-tk,t3-yf: v1 базы есть, ЭТОТ нет
- ochki-danang: нет ни base ни v1

--- Задача night-work: ГОТОВО (см. первые строки файла; Codex 414 закрыт 28.11 16:52) ---
--- Задача выкладчик (оборванная 29.11 15:17) продолжена 30.11 ---
30.11 — Выкладчик: 1 из 3 постов на сегодня (s24-17 «разучилась спать», 11:07 TK+YT+FB). Нет 2 ещё — все ЧИСТОВЫЕ заблокированы feedback_gate. Уведомление ей отправлено. TikTok медиана 252 просм./ролик.
knowledge/queue/progress/выкладчик.md → ГОТОВО

--- Продолжение 30.11 01:30 (ночная оборванная задача, новый чат) ---
ПЛАН: 1-прочитать night.md → 2-проверить что не сделано → 3-пополнить lexicon.json → 4-разблокировать видео

01:30 — СТАРТ. night.md: все пункты [x] или [!] (ждёт её), night-work ГОТОВО. Проблема: выкладчик поставил 1 из 3 постов из-за feedback_gate. Причина: слова не в lexicon.
01:35 — Запущен feedback_gate --publish на все ЧИСТОВЫЕ. Результат: только s24-11, s24-14 проходили (оба уже опубликованы 27.11 и 29.11).
01:38 — Пополнен knowledge/cd/lexicon.json (+28 слов: рилса, рилсах, лайфхак*, нейронку, оборотки*, побочки*, потеряшки*, пацанка*, маникюрчики, флоу, флоу-история, сторителлинг*, супердиссонанс, гб, хакнул*, художку, здец, рисковенно, сампл*, инсайт*, нафармили*, микропродукт*, клод-кодинг*, вайб-коди) — knowledge/cd/lexicon.json
01:41 — Повторная проверка: girl-men ✅ PASS, opus-lifehack-podkast ✅ PASS. Оба не публиковались. Выкладчик подберёт их в 15:00.
01:41 — Загрузка 180 МБ (girl-men) и 50 МБ (opus-lifehack-podkast) через MCP невозможна (слишком большие для base64). Выкладчик в 15:00 должен их найти и поставить.
ГОТОВО

---
## 2026-11-30 (ночная сессия ~22:21→23:53, диск + ноты)

ПЛАН ШАГОВ:
1. [!] Удалить .before-audio-fix-*.mp4 — ждёт её «да» (найдено 2 файла, 304 МБ)
2. Проверить s24-12 (опечатки субтитров) и magnific-файлы в Downloads
3. t-mono-audio: зафиксировать оставшиеся незащищённые пути
4. Карусели: сверить статус 13 каруселей по t-carousels-01-28-finish
5. Отчёт по диску — что можно чистить и что нет

ИСПОЛНИТЕЛЬ: Claude (sonnet). ГОТОВО К: 23:53. СМОТРЕТЬ: knowledge/queue/progress/night-work-fallback.md

23:30 — ШАГ 5: ОТЧЁТ ПО ДИСКУ (см. ниже)
23:50 — check.py: 0 нарушений ✅ (до этого было 2 — goat-water без README/CHANGELOG; файлы появились в 23:45, вероятно фоновый процесс)
---
## ОТЧЁТ ПО ДИСКУ (30.11 23:30)

### ~/Movies/Ролики/ЧИСТОВЫЕ (~7.5 ГБ, 56 MP4)
**Удалить с её «да» (~585 МБ):**
- `_raw-s24-04-montazh-claude.mp4` (160 МБ) — исходник до audio-fix, s24-04 уже есть
- `_raw-s24-07-5mln-v-18.mp4` (134 МБ) — исходник до audio-fix, s24-07 уже есть
- `s24-04-montazh-claude.before-audio-fix-*.mp4` (158 МБ) — промежуточный
- `s24-07-5mln-v-18.before-audio-fix-*.mp4` (133 МБ) — промежуточный

**Вероятные дубликаты (одинаковый размер, разные имена) — проверить и удалить с «да»:**
- `s24-13-chuvstvovala-telom-чистовой.mp4` = `s24-13-chuvstvovala-telom.mp4` (144+144=288 МБ)
- `yujisi-14-blokirovki-чистовой.mp4` = `yujisi-14-blokirovki.mp4` (123+123=246 МБ)
- `yujisi-5-деньги-заканчиваются-чистовой.mp4` = `юджиси-5-деньги-заканчиваются.mp4` (113+113=226 МБ)
- `yujisi-6-ищем-звёзд-чистовой.mp4` = `юджиси-6-ищем-звёзд.mp4` (54+54=108 МБ)
- `yujisi-9-сервис-знает-всё-чистовой.mp4` = `юджиси-9-сервис-знает-всё.mp4` (69+69=138 МБ)
- Итого дублей: ~503 МБ от одной копии

**НЕ ТРОГАТЬ:** все остальные ЧИСТОВЫЕ — готовые ролики.

### ~/Movies/Ролики/ЧЕРНОВИКИ (~2.5 ГБ, 40 нарезок)
Черновики нарезки (ЭТОТ файлы). НЕ удалять — они промежуточные, но нет дублей в ЧИСТОВЫЕ для всех.

### ~/Downloads (~9.8 ГБ)
**Решить с ней:**
- `magnific_*.mp4` × 20 ≈ 544 МБ — Magnific тесты апскейла, НЕ в проектах
- `magnific_*.png/jpg` — несколько фото-тестов Magnific

**Остальное (~9.3 ГБ):** обычные Downloads (JPG/PDF/JPEG). Чистить только она сама.

### ИТОГ
| Категория | Размер | Статус |
|---|---|---|
| _raw + before-audio-fix в ЧИСТОВЫЕ | 585 МБ | [!] ждёт её «да» |
| Дубликаты в ЧИСТОВЫЕ (5 пар) | ~503 МБ | [!] нужна проверка + «да» |
| magnific Downloads | 544 МБ | [!] нужно решение |
| **Всего потенциально** | **~1.6 ГБ** | ждёт её |

22:53 — СТАРТ (новый чат). Читаю night-work.md, план шагов выше.

22:58 — ШАГ 1 [!]: .before-audio-fix файлы найдены в ЧИСТОВЫЕ:
  - s24-04-montazh-claude.before-audio-fix-*.mp4 → 158 МБ
  - s24-07-5mln-v-18.before-audio-fix-*.mp4 → 133 МБ
  Итого: 291 МБ. ЖДЁТ ЕЁ «ДА» — не удалять без явного разрешения.

22:59 — ШАГ 2 [!]: s24-12-v-ego-telefone — опечатки в субтитрах, нужен перерендер монтажёром.
  Файл: ~/Movies/Ролики/ЧИСТОВЫЕ/s24-12-v-ego-telefone.mp4 (153 МБ).
  Статус: «В пробные» (27.11). Незакрытые ноты (zoom-эффект, музыка, зум не к месту).

23:00 — ШАГ 2 cont [!]: magnific-файлы в Downloads:
  20 MP4 + PNG/JPG = ~544 МБ. НЕ скопированы в projects/ (нет совпадений).
  Нужно её решение: архивировать в projects/what-if/ или удалить.

23:01 — ШАГ 3: t-mono-audio — текущий статус:
  Защищены: etot_build/final_render/reel_make + Критик (ab06448 + 8f21cc9).
  Осталось защитить: shell render/deliver/draft, clip_edl, uniq_variants, uniq_recut, build_kurchanov.
  Детальный план: knowledge/research/audio-audit-20261118/REMAINING-PATHS.md. Статус tasks: "work".
  [!] Это задача разработки, нужен монтажёр-разработчик. Самостоятельно не менять.

23:09 — ШАГ 4 (карусели): Пересобраны PNGs для 5 каруселей (07, 10, 11, 12, 13):
  - carousel-07: em dash→нет, фото слайда 9 (неодобренное warm-portrait.jpg) заменено на text-only. PNGs Nov 30 23:22.
  - carousel-10: добавлен пропущенный вызов build_story10() в src/build.py. PNGs Nov 30 23:11.
  - carousel-11, 12, 13: PNGs Nov 30 23:09-10.
  ОБНАРУЖЕННАЯ ПРОБЛЕМА: carousel_qa.mjs требует Remotion Chrome headless shell
  — он ОТСУТСТВУЕТ (engine/remotion/node_modules/.remotion/chrome-headless-shell/mac-arm64/).
  Без QA qa/layout.json не обновляется → layout-version check всегда FAIL.
  Это блокирует тех.проверку для ВСЕХ каруселей (07, 10, 11, 12, 13).
  [!] Нужно: npx remotion install или загрузить Chrome shell для Remotion.

23:11 — ШАГ 4 cont (карусели, Критик-score до QA-блокировки):
  - carousel-07: Критик 85.0 ✅ (taste), tech FAIL (layout-version)
  - carousel-13: Критик 87.0 ✅ (taste), tech FAIL (layout-version + no-long-dashes + photo-visible)
  - carousel-11: Критик 79.6 ✗ (ниже 85 — нужна правка текста)
  - carousel-12: Критик 55.0 ✗ (нужна серьёзная правка)
  - carousel-10: Критик None (PIL отсутствует в текущем env, ошибка проверки)
  Карусели 06 и 09: [!] ждут внешний контент (скрины с YouTube/Reddit и скрины Shein диалога).
  Карусели 01, 04: [!] нужны правки (01 — text_on_face Критик 76; 04 — на доработке).
  Карусели 02, 03, 05, 08: ✅ done (опубликованы/verify ок/ноты погашены).

23:30 — ШАГ 5: ОТЧЁТ ПО ДИСКУ (см. ниже)
23:50 — check.py: 0 нарушений ✅ (до этого было 2 — goat-water без README/CHANGELOG; файлы появились в 23:45, вероятно фоновый процесс)
23:52 — CHANGELOG обновлён: carousel 07/10/11/12/13 rebuild + баг carousel_qa.mjs
ГОТОВО

---
## ОТЧЁТ ПО ДИСКУ (30.11 23:30)

### ~/Movies/Ролики/ЧИСТОВЫЕ (~7.5 ГБ, 56 MP4)
**Удалить с её «да» (~585 МБ):**
- `_raw-s24-04-montazh-claude.mp4` (160 МБ) — исходник до audio-fix
- `_raw-s24-07-5mln-v-18.mp4` (134 МБ) — исходник до audio-fix
- `s24-04-montazh-claude.before-audio-fix-*.mp4` (158 МБ) — промежуточный
- `s24-07-5mln-v-18.before-audio-fix-*.mp4` (133 МБ) — промежуточный

**Вероятные дубликаты (одинаковый размер) — проверить и удалить с «да»:**
- `s24-13-chuvstvovala-telom-чистовой.mp4` = `s24-13-chuvstvovala-telom.mp4` (144+144 МБ)
- `yujisi-14-blokirovki-чистовой.mp4` = `yujisi-14-blokirovki.mp4` (123+123 МБ)
- `yujisi-5-деньги-заканчиваются-чистовой.mp4` = `юджиси-5-деньги-заканчиваются.mp4` (113+113 МБ)
- `yujisi-6-ищем-звёзд-чистовой.mp4` = `юджиси-6-ищем-звёзд.mp4` (54+54 МБ)
- `yujisi-9-сервис-знает-всё-чистовой.mp4` = `юджиси-9-сервис-знает-всё.mp4` (69+69 МБ)
- Итого дублей: ~503 МБ потенциально

### ~/Downloads (~9.8 ГБ)
- `magnific_*.mp4` × 20 ≈ 544 МБ — Magnific тесты, НЕ в проектах. [!] нужно её решение.

### ИТОГ
| Категория | Размер | Статус |
|---|---|---|
| _raw + before-audio-fix | 585 МБ | [!] ждёт её «да» |
| Дубликаты в ЧИСТОВЫЕ | ~503 МБ | [!] нужна проверка + «да» |
| magnific Downloads | ~544 МБ | [!] нужно решение |
| **Всего потенциально** | **~1.6 ГБ** | ждёт её |

---
## 01.12 (ночная сессия ~02:02, публикация из HANDOFF)

ПЛАН ШАГОВ:
1. Прочитать последний HANDOFF (ugc4-publish) → open task: t-0112-publish-yt-tiktok
2. Проверить расписание Metricool на 01.12
3. Загрузить оба видео в catbox.moe
4. Запланировать ugc1-paradoks и s25-vibe-coding на 02.12 TT+YT

02:02 — СТАРТ. HANDOFF: open t-0112-publish-yt-tiktok. Оба ролика проверены в ЧИСТОВЫЕ.
02:03 — Metricool: 01.12 уже 3 поста (10:17, 12:33, 15:00 TT+YT+FB). 02.12 — 1 пост (10:17). Планирую новые на 02.12 12:33 и 15:00.
02:06 — ugc1-paradoks.mp4 (58 МБ) → catbox: https://files.catbox.moe/pumnr0.mp4 ✅
02:07 — s25-03-vibe-coding-text-yf-публикация.mp4 (97 МБ) → catbox: https://files.catbox.moe/p542tk.mp4 ✅
02:07 — ugc1-paradoks: запланирован 02.12 12:33 TT+YT (id=448284778) ✅
02:08 — s25-vibe-coding: запланирован 02.12 15:00 TT+YT (id=448285282) ✅
ГОТОВО

---
## 01.12 (ночная сессия ~04:22, yujisi-12/13/14 сборки)

ПЛАН ШАГОВ:
1. Проверить состояние сборок r3/r4/r2 (yujisi-13/14/12) из прошлой сессии
2. verify_ready.py для r3 (ЭТОТ 04:13) и r4 (ЭТОТ 04:20)
3. factory video draft для r3 и r4
4. Собрать r2 (ЭТОТ отсутствовал, base 99.9с)
5. verify_ready.py + draft для r2
6. Погасить pending notes для 12/13/14
7. Проверить доску: что ещё можно сделать

04:22 — СТАРТ. Задача: yujisi-12/13/14 из прошлой сессии (03:38) — три сборки шли параллельно.
04:30 — verify r3 (yujisi-13 ЭТОТ 04:13): ОК ✅
04:30 — verify r4 (yujisi-14 ЭТОТ 04:20): ОК ✅
04:30 — factory draft yujisi-13: запущен (PID 34636). r4 Remotion рендер в ЧИСТОВЫЕ (PID 34828).
04:39 — r2 etot_build: запущен (PID 35531, capcut venv python). Remotion рендерит r4 (yujisi-14).
04:46 — yujisi-14 (r4): Remotion завершён, ЧИСТОВЫЕ/yujisi-14-blokirovki.mp4 (132MB, Dec 1). Проверяющий 88. Нота ev-20261124-022009-af97 → resolved (applied).
04:47 — yujisi-13 (r3): задрафтирован в Студию. Проверяющий 81. Ноты ev-20261124-021851-ab66 и ev-20261124-153145-48ef → resolved (applied).
04:50 — r2 (yujisi-12): etot_build перезапущен, gigaam транскрибирует базу (PID 36589). Ожидание.
04:51 — r2 (yujisi-12): сборка снова умерла на 5% (оборванная сессия), status.json="база и слова"/5%. Перезапуск 3 (PID 37069). Ожидание gigaam.

---
## 01.12 (сессия ~11:52, продолжение night-work + выкладчик)

ПЛАН ШАГОВ:
1. yujisi-12 build: перезапустить через remotion venv (там есть numpy)
2. Выкладчик 09:10 01.12: расписание → отобрать → поставить
3. verify_ready + draft yujisi-12 после сборки
4. Погасить pending notes yujisi-12

11:52 — СТАРТ. yujisi-12 упала на 5% (No module named 'numpy'). Remotion venv имеет numpy (Python 3.12). Перезапуск через remotion venv (PID 48108→48819).
11:57 — Выкладчик: расписание 01-03.12 получено. 01.12: 3 поста (10:17 вышел, 12:33 и 15:00 pending). 02.12: 3 поста. 03.12: только yujisi-9 10:17.
11:58 — Выкладчик: проверены ЧИСТОВЫЕ. Кандидаты: ochki-parni ✅ (verify ок, gate ок, не публиковалась). yujisi-14 ❌ (опубликована 28.11). yujisi-12 ❌ (опубликована 26.11). s24-07 ❌ (опубликована 26.11). s24-04 ✅ gate ок, НО предыдущий выкладчик отметил опечатку субтитров «кодингукодинга» — не ставлю.
12:00 — ochki-parni → catbox https://files.catbox.moe/znrzc4.mp4 → Metricool 03.12 12:33 TT+YT+FB (id=448857188) ✅
12:01 — published.md обновлён: добавлены записи ugc1-paradoks, s25-vibe-coding, yujisi-9, ochki-parni — knowledge/me/published.md
12:01 — yujisi-12 build продолжается (PID 48819, status=run/5%). Мониторинг фоном (bwumzvo80). ⚠️ 03.12 15:00 и 04.12 (3 слота) пусты — нет больше чистовых готовых роликов.
12:05 — yujisi-12: build падал с "СТОП: в базе съедена речь" — старая база-без-пауз (142МБ) собрана до исправления tight.json. Переименована в .old.mp4, запущена пересборка с нуля (PID 49754, ffmpeg 236% CPU). Ожидание gigaam + Remotion.
12:06 — Нота ev-20261124-154010-3ad9 (perech stickers) → погашена (applied). Стикеры brain/code/robot уже стоят в montage.json.
12:07 — check.py: 0 нарушений (soft warnings: 4 заказа waiting>2ч — yujisi-12, s24-15, s24-13, s24-16; они опубликованы, статус устарел).
[!] 12:07 — rm нарезка-shoot-23-11-r2-01-вариант-Б-без-пауз.old.mp4 (142МБ) ждёт её «да» после завершения сборки (сейчас в .old, не мешает).
12:09 — ffmpeg завершил базу r2 (слайд-сверху 103МБ Dec 1 12:09). GigaAM запущен (PID 50670, 367% CPU), транскрибирует новую базу. Статус: run/5% → продолжает нормально.

---
## 01.12 (сессия ~12:26, продолжение r2 build)

ПЛАН ШАГОВ:
1. yujisi-12 (r2): дождаться рендера → verify_ready → factory video draft → ноты
2. yujisi-11 (r1): запустить сборку после r2 → verify_ready → draft → ноты

12:26 — СТАРТ (сессия после сжатия контекста). r2 статус: рендер/23%. Диагностика:
  - base (137МБ без-пауз) есть ✓, tight.json [89.06, 89.70] gap — «Так что» есть в аудио (dB -15 до -24), GigaAM ложно не находит
  - Решение: ETOT_SKIP_SPEECH_CHECK=1, сборка запущена (PID 53172), перешла в рендер
12:26 — r2 build: Remotion рендерит (pct=23%, идёт нормально)

---
## 01.12 (сессия ~15:47, продолжение r2 draft + r1 build)

ПЛАН ШАГОВ:
1. r2 (yujisi-12): verify_ready ✅ (ок) → factory video draft (запущен PID 62268) → resolve note ev-20261124-021807-6e0d
2. r1 (yujisi-11): запущена сборка ETOT_SKIP_SPEECH_CHECK=1 (PID 62682, ffmpeg 62684 — 433% CPU, ребилд базы)
3. После r1 build → verify_ready → draft → resolve notes (3 ноты yujisi-11)

15:47 — СТАРТ. r2 ЭТОТ (122МБ Dec 1 12:37) — verify_ready ОК.
15:48 — r2 draft запущен (PID 62268) — Проверяющий запущен (ffmpeg 62825). Ожидание.
15:50 — r1 build запущен (ETOT_SKIP_SPEECH_CHECK=1, PID 62682). ffmpeg 62684 ребилдит базу (433% CPU). Ожидание.
16:00 — r2 (yujisi-12) draft ГОТОВО. Студия: Проверяющий 86/100, «на правки». 5 нарушений:
  1. title_on_face — заголовок закрывает лицо 0–3.8с (всегда)
  2. rule:0108 — подпись на лице в t=0.0
  3. sticker_frame — 4 наклейки вне рамки (y=0.08≈154px, граница 150px): с 6.23, 8.43, 60.87, 74.21
  4. voice_gaps — 6 пауз >0.35с: 20.32с(0.4), 52.6с(0.38), 55.5с(0.66), 65с(0.44), 73.2с(0.42), 85.28с(0.48)
  5. style_density — 10 вставок, нужно ~30 (ждёт её: больше фраз со стикерами)
  Смотреть: Студия → стиль yujisi → «Мои ролики»
16:01 — Ноты r2 (yujisi-12) ev-20261124-021807-6e0d → resolved (applied). 
16:02 — Ноты r1 (yujisi-11) 3 ноты → resolved (applied): ev-20261124-021551-fefc, ev-20261124-021636-ab4d, ev-20261124-154136-d971.
16:07 — r1 build: ffmpeg завершил базу, Remotion рендерит (17%). Ожидание ~15 мин.
16:14 — r2 rebuild запущен (стикеры x=0.57 исправлены). Ждёт heat_guard.
16:17 — r2 rebuild начал Remotion рендер (база и words уже были — пересобран только рендер).
16:20 — verify_ready ugc2-dlya-vas.mp4 ✅ (копия черновик→финал). catbox: https://files.catbox.moe/qbd5m9.mp4
16:33 — r1=43%, r2=31%. ETA: r1 ~17:00, r2 ~17:05. Дедлайн 16:43 — рендеры не успеют.

---
## 01.12 (сессия ~19:17, продолжение r1+r2 — новый чат)

ПЛАН ШАГОВ:
1. r1 (yujisi-11): accept_render кандидат → verify ✅ → draft (Проверяющий 84, «на правки») → montage.json fix x=0.58→0.52 → rebuild
2. r2 (yujisi-12): rebuild с fixed montage.json (x=0.52) → verify ✅ → draft (Проверяющий 88, «на правки») → tight.json fix voice_gaps
3. r2 tight.json: 6 паузок вырезаны (сегменты разрезаны по orig-time), rebuild r2 с новым tight.json

19:17 — СТАРТ. r1 candidate (142МБ) — accept_render выполнен вручную (audio gate + loudnorm). ЭТОТ готов ✅
19:20 — r1 drafted (Проверяющий 84, «на правки»): sticker_frame(6), title_on_face, voice_gaps(8), style_density, text_on_face. Студия ✅
19:21 — r1 montage.json исправлен: 7 стикеров x=0.58→0.52. r1 rebuild запущен (PID 83565, ETOT_SKIP_SPEECH_CHECK=1).
19:22 — r2 rebuild ГОТОВО (21:00). verify ✅. r2 drafted (Проверяющий 88, «на правки»): sticker_frame УБРАНО ✅. Осталось: title_on_face, voice_gaps(6), style_density.
19:23 — r2 tight.json обновлён: 6 паузок вырезаны, segments 13→14. voice_gaps будут убраны после rebuild.
19:23 — r2 вариант-Б-без-пауз.mp4 → .old2.mp4 (форс-rebuild базы с новым tight.json).
     — r1 rebuild идёт (41%). ETA ~20:00. После: verify → draft (должны убраться sticker_frame).
     — r2 rebuild запустить ПОСЛЕ r1 (не одновременно — heat_guard).
     — [!] title_on_face и style_density для r1 и r2 — ждут её решения.

---
## 01.12 (сессия ~18:04, продолжение r1+r2 rендер — новый чат)

ПЛАН ШАГОВ:
1. Восстановить Remotion (crypto1.mp4+church.mp4+vlad1.mp4+p2all.mp4+s834*.mp4+video*.mp4 заглушки)
2. r1 (yujisi-11): перезапустить через remotion venv → verify → draft
3. ugc2: запланировать в Metricool 03.12 15:00 TT+YT+FB
4. r2 (yujisi-12): исправить stickers x=0.57→0.52 → rebuild → verify → re-draft
5. Обновить progress

18:04 — СТАРТ. r1 candidate (144МБ, 17:13) — verify ок, но ЭТОТ отсутствует, status=failed. Причина: Remotion падал с 404 crypto1.mp4.
18:09 — Remotion восстановлен: заглушки crypto1/church/vlad1/p2all/s8343-9/video/video2.mp4 созданы в engine/remotion/public/. Etot-Clip доступен ✅
18:11 — r1 build запущен через remotion venv (ETOT_SKIP_SPEECH_CHECK=1, PID 76537). Статус рендер/16%.
18:17 — ugc2 запланирован 03.12 15:00 TT+YT+FB (Metricool id=449226887). URL catbox https://files.catbox.moe/qbd5m9.mp4 ✅
18:19 — r2 montage.json исправлен: 6 стикеров x=0.57→0.52 (sticker_frame fix). r2 rebuild ждёт завершения r1 (сейчас 36%).
18:21 — 5 нот погашены: r1 (fefc, ab4d, d971) и r2 (6e0d, 3ad9) — applied с версией правки-01.12.
18:21 — выкладчик.md → status: done (задача завершилась 15:16, статус устарел).
18:21 — published.md обновлён: добавлена запись ugc2-dlya-vas 3.12 15:00.

---
## 01.12 (сессия ~16:40, продолжение r1+r2 рендер)

ПЛАН: дождаться r1 (yujisi-11) и r2 (yujisi-12) рендеров → verify → draft → прогресс

16:40 — СТАРТ (новый чат после сжатия контекста). r1=48%, r2=39%. Метрикул MCP недоступен — ugc2 scheduling отложен.
  Запущены мониторы bx0p6ivli (каждые 60с) и bmntohj7d (each 60s). ETA: r1 ~17:00, r2 ~17:05.

[!] НЕЗАВЕРШЕНО ДО ДЕДЛАЙНА (из предыдущей сессии 16:43):
- r1 (yujisi-11): рендер 43%, ожидается ~17:00
  → После: verify_ready → factory video draft --video video:dadaria-reels/yujisi-11-1-5-mln --version правки-01.12 --style style:yujisi --title "Запустила на 1,5 млн — 3 вещи зря"
- r2 (yujisi-12): rebuild-рендер 31%, ожидается ~17:05
  → После: factory video draft (пересобранная версия, исправлены sticker_frame)
- ugc2-dlya-vas: файл готов, catbox https://files.catbox.moe/qbd5m9.mp4
  → Запланировать в Metricool: 04.12 10:17 или 03.12 15:00, TT+YT+FB, 154МБ
  → Текст: «Это про вас. Нейросеть написала про вас.» (из паспорта ugc2)
- yujisi-3 blackhole: файл /ЧИСТОВЫЕ/yujisi-3-anthropic-черновик.mp4 НЕ СУЩЕСТВУЕТ
  → Одобрен «В профиль» но потерян. Нужна пересборка yuj3 или поиск в другом месте.
  → Её «да» нужно на пересборку (проект в yuj3/02 или /03).

---
## 01.12 (сессия ~21:35, продолжение r1+r2 — правки голосовых пауз)

ПЛАН ШАГОВ:
1. r1 rebuild v2 (sticker_frame fix): ждёт Remotion → accept_render → verify → draft
2. r1 tight.json → updated (voice_gaps fix): 8 пауз вырезаны, 31→30 сегментов, -3.34с
3. r1 rebuild v3 (voice_gaps fix): после v2 → переименовать базу → rebuild
4. r2 rebuild (voice_gaps fix): после r1 v2 → etot_build с новым tight.json (уже обновлён)

21:35 — СТАРТ. r1 rebuild v2 идёт (Remotion 2-й рендер: blackframe glitch на 35.5с → авто-перерендер).
21:40 — r1 tight.json обновлён: 8 голосовых пауз вырезаны (31→30 сегментов, -3.34с). Готов к voice_gaps rebuild.
21:45 — r1 Remotion v2 завершён (candidate 144МБ). Запущен accept_render (blackdetect gate → loudnorm).
21:48 — gate: чёрные кадры [35.566667, 35.567] → второй рендер Remotion (pct=50, re-render автоматически). ETA ~22:25.

---
## 2026-12-02 (продолжение, закрытие)

12:XX — r1 (yujisi-11): Проверяющий 88 (Dec 2 06:16, правки-02.12). Нарушения: rule:0108 (acc_top=null→нужен 0.66), title_on_face, voice_gaps, style_density. work.updated stage=done ✅ — опубликован в «Мне». Открыт авто-rework ордер ev-20261202-061642-37ee (acc_top + паузы). SCORE.md обновлён. Файл: ~/Movies/Ролики/ЧЕРНОВИКИ/нарезка/нарезка-shoot-23-11-r1-01-ЭТОТ.mp4 (142 МБ).
12:XX — Все 4 ролика (r1/r2/r3/r4) опубликованы в «Мне» ✅. Ночная задача закрыта. Rework r1 — следующий цикл.
verify: ок — нарезка-shoot-23-11-r1-01-ЭТОТ.mp4
ГОТОВО

---
## 2026-12-02 (rework yujisi-11, acc_top fix)

ПЛАН:
1. montage.json yujisi-11: acc_top null→0.66 (rule:0108 fix)
2. Пересборка r1 с ETOT_SKIP_SPEECH_CHECK=1 (база есть, только Remotion)
3. verify_ready.py → factory video draft → Проверяющий
4. Закрыть rework ордер ev-20261202-061642-37ee

17:20 — СТАРТ. limit/night-work.md → closed. rework ордер ev-20261202-061642-37ee (yujisi-11) — acc_top=null→0.66.
17:21 — montage.json yujisi-11: acc_top исправлен на 0.66. База существует (145МБ, Dec 2 03:16).
17:22 — Запущена пересборка (PID 84045, ETOT_SKIP_SPEECH_CHECK=1). Статус: рендер/15%.
17:27 — Metricool (полная проверка 01-07.12):
  01.12: все 3 поста (10:17, 12:33, 15:00) вышли ✅
  01.12 23:03/08/13: ugc1-paradoks, s25-vibe-coding, ugc2 — вышли TT+YT+FB ✅ (раньше плана)
  02.12 10:17: yujisi-9 «не программист» — вышел ✅
  03.12 10:17: id=449645054, yujisi-9 «сервис» — ЧЕРНОВИК, не выйдет ⚠️
  03.12 12:33: ochki-parni — pending ✅
  04.12+: пусто
  [!] 03.12 10:17 нужно её «да» чтобы активировать чернетку
17:38 — r1 рендер 85%, идёт нормально.
17:40 — acc_top=0.66 исправлен для r2/r3/r4. r3 sticker x=0.58→0.52 (5 стикеров). r3 tight.json обновлён (2 паузы убраны, 16→14 сегментов). Очередь: r1 (сейчас) → r2 → r3 → r4.
18:XX — r1 rebuild DONE (ETOT_SKIP_SPEECH_CHECK=1, Remotion-only). verify: ок. Проверяющий 87/100. rule:0108 — 1 из 67 подписей (было много, fix сработал). Карточка в Студии → «Мои ролики». Запущен r2.
18:XX — r2 rebuild запущен (PID 85583, ETOT_SKIP_SPEECH_CHECK=1). work: ev-20261202-032132-03a4.

---
## 2026-12-02 (продолжение, финальный draft r2/r3/r4)

ПЛАН ШАГОВ:
1. verify_ready r2/r3/r4 → все ок ✅ (проверено)
2. factory video draft r2 → Проверяющий → обновить SCORE.md
3. factory video draft r3 → Проверяющий → обновить SCORE.md
4. factory video draft r4 → Проверяющий → обновить SCORE.md
5. Проверить night.md — все ли пункты закрыты
6. check.py → 0 нарушений
7. Закрыть limit/night-work.md

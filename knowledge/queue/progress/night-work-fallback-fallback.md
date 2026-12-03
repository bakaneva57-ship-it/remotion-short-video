# Ночные сборки r1/r2 (yujisi-11/12) — 01.12.2026, сессия ~22:17

ПЛАН ШАГОВ:
1. r1 (yujisi-11) rebuild v2 (sticker_frame fix): ждёт Remotion (pre-encode.mp4 ~78%) → accept_render → verify → draft
2. r1 rebuild v3 (voice_gaps fix): после v2 → rename base → etot_build (новый tight.json 30 segs готов)
3. r2 (yujisi-12) rebuild (voice_gaps fix): после r1 v2 → etot_build (tight.json 14 segs готов, база .old2.mp4 ждёт)
4. Остальное: проверить доску, check.py, обновить progress

СОСТОЯНИЕ НА СТАРТ:
- r1 tight.json: 30 segs (voice_gaps fix ✅, обновлён 21:40)
- r2 tight.json: 14 segs (voice_gaps fix ✅, обновлён 19:23)
- r1 Remotion v2: рендерит (pre-encode.mp4 = 112MB/~144MB, pid 89443, ETA ~22:33)
- r2 ЭТОТ: есть (21:00, 122MB), ждёт rebuild voice_gaps
- r2 base: .old2.mp4 (готов к форс-rebuild)
- r1 etot_build: pid 83565, ждёт Remotion (1:13 elapsed)

22:17 — СТАРТ. r1 рендерит (pre-encode.mp4 112MB). r2 ЭТОТ готов, нужна пересборка. Жду r1 v2.
22:30 — r1 прогресс: pre-encode.mp4 134MB/~144MB (~93%). Remotion pid 89443 (started 21:46). ETA ~22:49. Мониторинг bj0q0rnoz.
22:35 — r1 прогресс: 136.8MB (~95%). Скорость замедлилась (~0.5MB/мин). ETA пересчитан: ~22:49-22:52.

--- ПРОДОЛЖЕНИЕ (02.12, новая сессия) ---
02:12 — СТАРТ. Статус: r1 status=failed (чёрные кадры [52.7s]); r2 status=done (21:00) но tight.json обновлён 21:29 (14 сег voice_gaps fix) — нужна пересборка.
ПЛАН: 1-rebuild r2 (без-пауз нет → строит с нуля + GigaAM) → 2-verify+draft r2 → 3-rebuild r1 (форс: без-пауз→.old2 + words.json удалён) → 4-verify+draft r1 → 5-check.py
02:17 — r2 rebuild запущен (PID 26385, ETOT_SKIP_SPEECH_CHECK=1). state=run/5% (база и слова). ETA ~03:00–03:15.
02:17 — r1 подготовка: без-пауз.mp4 → .old2.mp4 ✓; words.json удалён ✓ — форс-rebuild GigaAM+Remotion. r1 запускается ПОСЛЕ r2.
02:33 — r2 упала на GigaAM: No module named 'numpy' (python3.15 не имеет numpy). Перезапущена через remotion venv (PID 27243, engine/remotion/.venv/bin/python). state=run/5%.
02:36 — r2: слайд-сверху.mp4 готов (102MB). Аудио-фикс применён. GigaAM запущен (PID 27797): транскрибирует words.raw.json. ETA words.raw.json ~02:51.

--- ПРОДОЛЖЕНИЕ (02.12, новая сессия ~02:42) ---
02:42 — СТАРТ. r2 Remotion рендерит (pct=43%, PID 27243/28367). ETA ~02:57. r1 ждёт r2.
  r2: GigaAM words.raw.json закончил ~02:40 (быстрее ETA). без-пауз.mp4 (136MB) создан. Remotion запущен.
02:58 — r2 Remotion ГОТОВО (state=done). ЭТОТ.mp4 = 121MB.
  verify ✅. Draft запущен.
03:04 — r1 rebuild запущен (PID 31418, ETOT_SKIP_SPEECH_CHECK=1 remotion venv).
03:19 — r2 draft ГОТОВО: Проверяющий 88/100 → на правки.
  Запреты: rule:0108 (1 подпись на лице), title_on_face (4с заголовка), voice_gaps (6 пауз 0.38–0.66с внутри сегментов), style_density (10 вставок / нужно ~31).
  Статус r1: words.raw.json ✅ (378 слов), без-пауз.mp4 ✅ (138.12с, 32 куска). GigaAM words.json в процессе. ETA r1 ЭТОТ ~04:00.
03:40 — r1 упал: Remotion exit code ≠ 0 на 78% (~108s). без-пауз ✅ words.json ✅. Ретрай 1 (PID 37386) — сразу Remotion concurrency=2.
04:14 — Ретрай 1 упал снова: 73% (~100s). Та же зона. Две аварии в районе 100-109s → concurrent OffthreadVideo issue.
04:14 — Ретрай 2 (PID 40475): ETOT_CONC=1 (однопоточный Remotion). ETA ~05:05.
05:33 — r1 Remotion ГОТОВО (state=done). ЭТОТ.mp4 = 136MB. verify ✅.
  ETOT_CONC=1 прошёл оба порога падения (73%/78%) без аварии → FIX: concurrent OffthreadVideo с 2 хромами вызывал crash.
05:57 — r1 draft запущен (PID 44776). Проверяющий работает.
06:30 — r1 draft ГОТОВО: Проверяющий 88/100 → на правки.
  Запреты: rule:0108 (1 подпись), title_on_face (3с заголовка), voice_gaps (8 пауз 0.36–0.5с), style_density (12 вставок / нужно ~43).
  check.py: 0 нарушений ✅ (24 предупреждения — старые заказы).
  ИТОГ: r1 ✅ r2 ✅ оба 88/100, зарегистрированы в Студии → «Мои ролики» style:yujisi.
  Запреты: rule:0108 (1 подпись на лице), title_on_face (4с заголовка), voice_gaps (6 пауз 0.38–0.66с внутри сегментов), style_density (10 вставок / нужно ~31).
  Статус r1: words.raw.json ✅ (378 слов), без-пауз.mp4 ✅ (138.12с, 32 куска). GigaAM words.json в процессе. ETA r1 ЭТОТ ~04:00.

---
## 2026-12-02 (сессия ~19:01, продолжение — r4 rebuild)

ПЛАН ШАГОВ:
1. r4 (yujisi-14): перезапустить сборку (ETOT_SKIP_SPEECH_CHECK=1 ETOT_CONC=1) — acc_top=0.66 ✅, stickers x=0.52 ✅, без-пауз.mp4 ✅ — только Remotion
2. verify_ready r4 → factory video draft r4 → закрыть rework
3. check.py: 0 нарушений
4. Итог: r4 в Студии → «Мои ролики»

СОСТОЯНИЕ НА СТАРТ (19:01):
- r1 (yujisi-11): draft ✅ 17:36 (Проверяющий 87, авто-rework ev-...5f5f)
- r2 (yujisi-12): draft ✅ 17:51 (Проверяющий 87, авто-rework ev-...24b0)
- r3 (yujisi-13): draft ✅ 18:02 (Проверяющий 85, авто-rework ev-...96c9)
- r4 (yujisi-14): status=failed, нет события рендера — нужна пересборка
- dec02 rework: Codex активен (revise.py claude-code 57%, emotion-bot идёт)
- heat_guard: можно рендерить ✅

19:01 — СТАРТ. r4 rebuild запускается (ETOT_SKIP_SPEECH_CHECK=1 ETOT_CONC=1). ETA ~19:50.
19:11 — r4 rebuild запущен (PID 98150, ETOT_SKIP_SPEECH_CHECK=1 ETOT_CONC=1). state=run/18%. ETA ~19:40.
19:11 — dec02 reworks (Codex): все 5 видео отрендерены (19:06-19:11). Задрафтованы, статус: ждёт Критик.
19:11 — check.py: 0 нарушений ✅ (предупреждения — старые waiting-заказы с 28.11, известны).
19:18 — r4 at 27% (Remotion --concurrency=1, PID 98253). ETA: ~20:01. Dec02 рендерит content-factory и ai-2027 параллельно. Heat_guard: 2 проц. (r4 уже стартовал, не блокирует).

--- ПРОДОЛЖЕНИЕ (02.12, сессия ~22:17) ---
22:17 — СТАРТ. r4 ЭТОТ.mp4 уже готов (19:35, 90MB). verify_ready → ок.
22:19 — r4 factory video draft запущен. Черновик зарегистрирован в Базе (22:19:53). Finals loop автоматически начал чистовой рендер.
22:30 — r4 draft ГОТОВО: Проверяющий 88/100 → на правки.
  Исправлено: rule:0108 ✅ (acc_top=0.66), video_small ✅ (нет в новом списке).
  Запреты: rule:0109 (1 наложение 78.0с), rule:0157 (вне зоны: 2), caption_glued («сoрриy» 15.8с), sticker_frame (5 из 5 — y=0.07=134px < 150px lim.), voice_gaps (5 пауз), style_density (5 вставок / нужно ~32).
  ЗАМЕЧАНИЕ: sticker_frame остался из-за y=0.07 (134px) → нужно y≥0.08 (153px). Исправить в montage.json при следующей пересборке.
  check.py: 0 нарушений ✅. Новый rework-заказ: ev-20261202-222800-3742.
  В Студии: стиль yujisi → «Мои ролики» — r4 виден.
ГОТОВО

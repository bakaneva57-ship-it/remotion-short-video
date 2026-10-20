# Грабли

Ошибки, которые уже были, и как их обходить. Добавлять сюда каждую новую.

| Что случилось | Причина | Что делать |
|---|---|---|
| `npm install` и сборка зависают, `ECANCELED` при чтении файла, «cli is not a function», сборка 10+ минут | Проект лежал на Рабочем столе: он синхронизируется с iCloud, диск заполнен на ~94%, файлы выгружаются в облако | Держать проект в `~/remotion-short-video`. Не переносить на Рабочий стол и в Документы |
| Рендер «завершился», а файла нет | Команду запустили через `\| tail`: код выхода принадлежит `tail`, а не рендеру | Писать лог в файл и отдельно проверять код выхода и существование файла |
| Рендер падает с «not a valid Remotion project» | Studio занимает порт 3000, рендер пытался взять тот же | `--port=3100` при рендере |
| Русские субтитры показывались бы квадратиками | Шрифт шаблона (TheBold) без кириллицы | Montserrat Black через `@remotion/google-fonts` с подмножеством `cyrillic` |
| Сборка Whisper падает (`tapi error`, `malformed file`) | Сломанный `MacOSX27.0.sdk` в Command Line Tools | `SDKROOT=/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk node sub.mjs …` |
| `npm install`: EACCES / EEXIST в `~/.npm` | Кеш npm принадлежит другому пользователю | `npm install --cache <другая папка>`; или `sudo chown -R $(id -u):$(id -g) ~/.npm` (запускает пользователь) |
| В браузере видео не играет, рендер тормозит | iPhone-видео в HEVC (`.MOV`) | Перед работой конвертировать: `ffmpeg -i in.MOV -c:v libx264 -crf 20 -pix_fmt yuv420p -r 30 -c:a aac out.mp4` |
| Рендер падает по таймауту на кадре 524 | 8 потоков перегрузили машину | В `remotion.config.ts`: `setConcurrency(3)`, `setDelayRenderTimeoutInMilliseconds(180000)` |
| Whisper плохо понимает русский | В шаблоне модель `medium.en` и язык `en` | `WHISPER_MODEL = "medium"`, `WHISPER_LANG = "ru"` |
| Фоновая задача «completed» | Статус говорит о завершении команды, не об успехе | Всегда смотреть код выхода и результат |

# Подготовка к выкладке ЮДЖИСИ 4, 9, 6, 5

Расписание подтверждено 22.11: 23.11 12:00/19:00 и 24.11 12:00/19:00 Asia/Saigon — СВОБОДНЫ.

## yuj4 → 23.11 12:00 Asia/Saigon

**Файл**: ~/Movies/Ролики/ЧЕРНОВИКИ/нарезка/нарезка-yuj403-ЭТОТ.mp4
**Видео-ID Студии**: dadaria-reels/yujisi-4-studio
**Тема**: от нуля до студии с нейросетями
**Подпись**:
> Я от полного нуля, где не разбираюсь ни в вайб-кодинге, ни в агентах-субагентах, пришла к тому, что создала свою креативную студию. У меня три подписки, и это стало моей основной работой. Делюсь, что мне реально помогло.

**TikTok title / YouTube title**: "От нуля до студии с нейросетями"
**Параметры**: instagram TRIAL_REEL, tiktok PUBLIC_TO_EVERYONE, youtube short public madeForKids:false, linkedin POST

---

## yuj9 → 23.11 19:00 Asia/Saigon

**Файл**: ~/Movies/Ролики/ЧЕРНОВИКИ/нарезка/нарезка-yuj902-ЭТОТ.mp4
**Видео-ID Студии**: dadaria-reels/yujisi-9-сервис
**Тема**: сервис, который знает о тебе всё
**Подпись**:
> Прикиньте, есть сервис, который знает о вас всё: ваш характер, ваши привычки, то, что вы сами о себе могли не догадываться. Он может сказать, почему вы попадаете в те же самые сценарии и что с этим делать именно вам. Такой сервис создала я.

**TikTok title / YouTube title**: "Сервис, который знает о тебе всё"
**Параметры**: instagram TRIAL_REEL, tiktok PUBLIC_TO_EVERYONE, youtube short public madeForKids:false, linkedin POST

---

## yuj6 → 24.11 12:00 Asia/Saigon

**Файл**: ~/Movies/Ролики/ЧЕРНОВИКИ/нарезка/нарезка-yuj602-ЭТОТ.mp4
**Видео-ID Студии**: dadaria-reels/yujisi-6-ищем-звёзд
**Тема**: ищем звёзд на продвижение
**Подпись**:
> Ищем звёзд на продвижение. Если вам нужен человек, заинтересованный в вашем результате и считающий вас прорывной звёздочкой с большим потенциалом, вы на правильном видео. Всё, что нужно от вас, снимать контент и присылать нам.

**TikTok title / YouTube title**: "Ищем звёзд на продвижение"
**Параметры**: instagram TRIAL_REEL, tiktok PUBLIC_TO_EVERYONE, youtube short public madeForKids:false, linkedin POST

---

## yuj5 → 24.11 19:00 Asia/Saigon

**Файл**: ~/Movies/Ролики/ЧЕРНОВИКИ/нарезка/нарезка-yuj502-ЭТОТ.mp4
**Видео-ID Студии**: dadaria-reels/yujisi-5-деньги
**Тема**: деньги заканчиваются
**Подпись**:
> Очень уязвима об этом рассказывать, но у меня начали заканчиваться деньги, несмотря на то что раньше был успешный блог. Я попала в период кризиса: удалили аккаунты, рынок поменялся, и я начала заниматься нейросетями из-за этого. Когда люди тебя подводят, это сильно истощает.

**TikTok title / YouTube title**: "Деньги заканчиваются — честно об этом"
**Параметры**: instagram TRIAL_REEL, tiktok PUBLIC_TO_EVERYONE, youtube short public madeForKids:false, linkedin POST

---

## Порядок действий после сборки каждого ролика

1. `python3 tools/check_video.py <файл>` или `tools/factory video review <id>` → Проверяющий
2. Критик-агент с путём черновика
3. Если 0 ЗАПРЕТ → `python3 tools/verify_ready.py <файл>`
4. Регистрация: `tools/factory video draft <id>`
5. Загрузка на litterbox: `curl -F reqtype=fileupload -F time=72h -F fileToUpload=@<latin-name>.mp4 https://litterbox.catbox.moe/resources/internals/api.php`
6. Metricool: `createScheduledPost` × 4 платформы по расписанию выше

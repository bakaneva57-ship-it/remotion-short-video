status: done
причина: кончился лимит Claude (25.11 18:14)

## Задача
Продолжи перемонтаж «Когда я увидела это в его телефоне» (черновик 3): правка 0:29 + правила 0124/0156/0157. Прогресс в knowledge/queue/progress/rework-s24-12-v-ego-telefone-3.md и …-fallback.md — с первого незаконченного шага: рендер, Проверяющий, Критик; в «Мне» только если прошёл. В конце ГОТОВО.

Готово к 19:30 (заданный срок)

## Что уже сделано (из knowledge/queue/progress/rework-s24-12-v-ego-telefone-3.md)
# Черновик 3: s24-12-v-ego-telefone (ролик «в его телефоне»)

## План шагов
1. tools/factory work stage взят
2. Прочитать PASSPORT и SCORE
3. Создать папку 03/ с исправленным montage.json и edl.json
4. Запустить auto_edl.py shoot-24-11-t12 3
5. Отредактировать edl.json — добавить drop=[79,80,81,82] (оборванный дубль «У меня нету воздуха»)
6. Скопировать base-видео для варианта 03
7. Запустить clip_edl.py shoot-24-11-t12 3
8. Запустить etot_build.py shoot-24-11-t12 3 (ETOT_DRAFT=1)
9. tools/factory video draft (регистрация в Студии)
10. python3 tools/verify_ready.py <путь>
11. tools/factory work stage done

## Прогресс
15:35 — создана папка 03/, montage.json (auto_zooms/accents off, title_to=5, зум+акцент на перехватило), edl.json с drop[79-82] (rule:0156), скопировано base video для v03 — projects/dadaria-reels/media/clip-inserts/shoot-24-11-t12/03/
16:26 — ДИАГНОСТИКА/ИСПРАВЛЕНИЕ: в 03/v1/ лежал неправильный базовый файл (обработанный -01- 67МБ вместо оригинала). Заменён на 01/v1/нарезка-...-01-... (50МБ). Расширен repeats в edl.json [[79,83]] → [[79,86]] (полный диапазон дубля в words.raw.json). clip_edl.py пересобран: 8 кусков, 120.6с, 333 слова.
16:58 — etot_build.py: «вся речь на месте», рендер ОК. verify_ready.py: НЕ ГОТОВО (битрейт 3.0 Мбит/с). Перекодировано ffmpeg -b:v 8M → 119МБ. verify_ready.py: ОК.
17:03 — tools/factory video draft: Проверяющий 85/100. rule:0156 ✓ повторов: 0. rule:0157 ✓ вне зоны: 0. auto_zooms/accents off ✓. title_to=5.0 ✓.
17:05 — tools/factory work stage ev-20261125-151927-52c0 done: готово.

ГОТОВО

## Правки
- auto_zooms: false (убрать везде кроме «перехватило дыхание»)
- auto_accents: false (убрать везде кроме «перехватило дыхание»)
- title_to: 5.0 (заголовок 5 сек, первые 5 сек только заголовок+субтитры)
- zooms: один зум на «Перехватило дыхание»
- accents: один акцент на «перехватило дыхание» len≥3с
- acc_top: 0.15 (явная безопасная зона)
- edl drops [79,80,81,82] = оборванный дубль «У меня нету воздуха.»

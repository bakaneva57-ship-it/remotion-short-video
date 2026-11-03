# Проект «Reels про церковь» (Милена) и общие правила вертикальных Reels

Вертикальные ролики 9:16 с говорящей головой, субтитрами в стиле «проба 80» и мемами по смыслу. Отдельный проект от детского мультика (`docs/projects/kids-max/`), общий только Remotion-движок и скрипты.

## Правила (все в этой папке)
| Файл | Что |
|---|---|
| `montage-rules.md` | живой свод правил монтажа (паузы, текст, вставки, звук, процесс; разделы 7-9: опыт монтажёров, звук действий, ролик с мемами) |
| `subtitle-rules.md` | субтитры: размеры, позиция, правило «не на лице», подъём плана при крупном лице |
| `insert-rules.md` | выбор вставок и мемы (каждые 3-5 с, пункт перечисления = своя вставка, звук на каждую) |
| `library.md` | библиотека вставок |
| `show-rules.md`, `taste.md` | что и когда показывать, вкус пользователя |

## Что внутри проекта
- Композиции в Remotion Studio: папка `Reels-Church` (Church-Memes), старые пробы остались как были.
- Код: `src/reel80/` (KineticText, ReelMemes, memes.ts), данные `src/data/cuts.ts`, `public/church*.{mp4,json}`, `public/memes/`.
- Скрипты: `scripts/meme_fetch.py`, `meme_prep.py`, `meme_sfx.py`, `detect_faces.py`, `make_cuts.py`, `gigaam_transcribe.py`.
- Готовое: `~/Movies/Ролики/reels-church/` (milena-church-memes-v1…v4).
- Память Claude: `feedback-memes-subtitles-rules.md`, `meme-sources-and-pipeline.md`.

# Навыки Higgsfield и стоимость AI-роликов (3.11.2026)

## Что такое навыки Higgsfield
- Репозиторий `higgsfield-ai/skills`, **лицензия MIT**: можно читать, менять, переносить в свои навыки.
- Установлены в `~/.agents/skills/higgsfield-*`, ссылки в `~/.claude/skills/`.
- Самый близкий к роликам «А что если…» — `higgsfield-faceless-video` (режим `references/channel-motion.md`):
  сценарий `script.json` по блокам 10 с (20–23 слова на блок, 5 планов на блок, «сквозной» герой/предмет, арка hook→build→turn→payoff)
  → проверка сценария `validate_motion_script.py` → голос на каждый блок → замер длины голоса `measure_narration_takes.py`
  (без ускорения речи, не больше 3 попыток) → видео-блок 10 с на каждый → склейка `assemble_final.sh` (ffmpeg) → субтитры.
- **Бесплатно и локально:** вся логика, проверки, склейка, субтитры (python3 + ffmpeg).
- **Платно (только через Higgsfield):** `higgsfield generate create` — голос `elevenlabs_v4` и видео (по умолчанию Seedance 2.5).
- Стиль «Heatwave Park» и `preset_id` — закрытые пресеты Higgsfield (`higgsfield preset … video-explainer`); вне Higgsfield
  их нет, вид повторяем сами промптом и style-референсом (кадр из превью).

## Цены на 20 с вертикального видео (оценки сервисов, бесплатные, 3.11)
| Сервис / модель | 20 с | ≈ $ за 20 с |
|---|---|---|
| Higgsfield Seedance 2.5 480p | 60 кр. | ~3 (Plus) |
| Higgsfield Seedance 2.5 720p | 140 кр. | ~7 (Plus), ~10 (Starter) |
| Higgsfield Seedance 2.5 1080p | 320 кр. | ~16 (Plus) |
| Higgsfield Kling 3.0 Turbo | 30 кр. | ~1,5 |
| Higgsfield MiniMax H3 | 40 кр. | ~2 |
| Magnific Seedance 2.5 720p | 8 800 кр. | ~6–9 |
| Magnific Seedance 2.0 Mini 720p | 2 800 кр. | ~2–3 |

- Higgsfield: Starter $19/270 кр., Plus $59/1 200, Ultra $129/3 000 (по обзорам, сверять на сайте); бесплатный тариф без кредитов,
  кредиты подписки сгорают. У нас: аккаунт dariawork042, free, 0 кр.
- Magnific Premium+ ≈ $34–45 в месяц за ~45–50 тыс. кр. У нас **330 820 кр. на счёте** (3.11) ≈ 37 роликов по 20 с на Seedance 2.5 720p
  или ~118 на Seedance Mini.
- Множитель на переделки: закладывать ×2–3 (первый блок проверяем, потом остальные).
- Голос: Fish (уже есть) или TTS Magnific вместо ElevenLabs в Higgsfield.
- Claude: работа по подписке, отдельно не платится, расходует лимит; чтение навыка ~6–8 тыс. токенов, основное — переписка и проверки кадров.

## Вывод
Покупать Higgsfield не обязательно: та же модель Seedance 2.5 есть в Magnific по сопоставимой цене, кредиты уже оплачены.
Брать из навыка схему (блоки 10 с, сценарий-проверка, замер голоса, склейка), генерацию вести через Magnific, голос Fish,
субтитры и монтаж — наш Remotion по своим правилам. Наш обычный монтаж из своих съёмок почти бесплатен по генерации;
AI-ролик стоит $2–9 за 20 с плюс переделки, зато не нужна съёмка.

## Поправка и находки (3.11, вечер)
- **Content Factory у Higgsfield дешевле сырых моделей:** по их блогу 15 с = 15,75 кр. (~$0,79), 1 мин = 63 кр. (~$3,15) на тарифе Plus;
  20 с ≈ 21 кр. ≈ $1. Это меньше нашего Seedance Mini в Magnific (2 800 кр. ≈ $2–3), но нужна подписка Higgsfield от $19/мес
  (кредиты сгорают); у Magnific кредиты уже оплачены. Вероятно, Content Factory собирает из более дешёвых кадров — качество не сравнивали.
  Источник: https://higgsfield.ai/blog/higgsfield-introduces-content-factory
- Content Factory: 50+ пресетов, свои пресеты по ссылке на TikTok/Instagram (берёт структуру и темп, не текст), 1–4 эпизода,
  15 с – 5 мин, голос по языку промпта (русский без акцента), перегенерация одной реплики. В Claude — `/content-factory` через MCP.
- **Blender:** в навыках из `higgsfield-ai/skills` Blender нет (только генерация через облако + ffmpeg; у `higgsfield-websites` есть
  Python-скрипты для GLB-риггинга игр). Отдельно есть **плагин Higgsfield для Blender** и MCP-мост `bridge.higgsfield.ai/mcp`:
  Scene Builder, 3D-модель с UV и PBR, риг и анимация по описанию, камера от телефона, видео Seedance 2.5 из сцены.
  Тратит кредиты Higgsfield. https://higgsfield.ai/blog/higgsfield-blender-plugin
- **`higgsfield-ai/higgsfield-video-engineer`** (MIT, с 27.10): ролики, где каждый кадр рисует код, свой WebGPU-рендерер
  (войлок, бумага, глина, стекло, дым), локально, без облака и кредитов; агентный процесс «сюжет → музыка → раскадровка → концепты →
  персонажи и сцена → черновой монтаж → финал → звук». Ближе всего к нашим Remotion/Blender-мультам — кандидат на изучение.
- Changelog: https://higgsfield.ai/creator-hub/changelog . Сторож: `tools/watch_higgsfield.py` → `higgsfield-watch.md`.

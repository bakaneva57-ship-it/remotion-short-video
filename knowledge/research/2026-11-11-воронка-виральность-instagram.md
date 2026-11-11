# Воронка автомонтажа, предсказание виральности, Instagram API (11.11.2026, вечер)

Повод: её решение 11.11 (PRODUCT.md, журнал): ролики блога ведут в воронку продажи автомонтажа; продающее описание под
роликом; плашка результатов в Студии; Instagram API; оценка роликов с учётом виральности.

## 1. Навык для сценариев и продающих текстов
- **coreyhaines31/marketingskills** (MIT, ~50 навыков, самый известный набор под Claude Code):
  `copywriting`, `copy-editing`, `social` (органика Instagram/TikTok), `offers` (оффер, честная срочность),
  `lead-magnets`, `marketing-psychology`, `content-strategy`, `analytics`. Отдельного навыка «воронка» нет.
  Установка: `npx skills add coreyhaines31/marketingskills -a claude-code` (можно поставить выборочно `--skill copywriting`).
  Ограничения: тексты англоязычные, примеры про SaaS → описание пишем по-русски сами, навык даёт каркас (боль → обещание →
  доказательство → призыв).
- Близкий по воронке: `funnel-flow-architecture` в каталоге rampstackco/claude-skills (не проверен).
- **Вывод:** ставить только `copywriting` + `offers` + `social` из marketingskills (после её «да»), не весь набор.

## 2. Предсказание виральности
- **Higgsfield Virality Predictor доступен** в этом чате через подключённый Higgsfield (`virality_predictor`): загрузка ролика →
  панель (хук, удержание, риск ухода). Платно (кредиты Higgsfield, цену узнать до запуска) → только по её «да».
- **Конкурс ComfyUI #OpenSourceHiggsfield (октябрь 2026, $25 000):** открытые копии приложений Higgsfield (Freefield,
  Opensfield и др., список jutsuhq/open-source-higgsfield). Предсказателя виральности **как обученной модели там нет**:
  у Opensfield «virality» — эвристическая карточка баллов (сами авторы так пишут).
- **Meta TRIBE v2** (март 2026, открытые веса): предсказывает отклик мозга (fMRI) на видео/звук/текст, **не** вовлечённость;
  лицензия CC BY-NC (некоммерческая) — для продажи услуги не годится.
- Исследовательские: Shorts-cast (arXiv 2605.18653, прогноз популярности шортса по первым дням), juanls1/TikTok-Virality-Predictor
  (учебный). Зрелого открытого предсказателя нет.
- **Вывод:** своя дешёвая оценка = наш Проверяющий (хук 3 с, темп, паузы, текст) + **её настоящие цифры из Instagram** как
  обучающая выборка: через 2–4 недели публикаций видно, какие признаки роликов дают просмотры. Higgsfield Predictor — точечно
  на 1–2 ролика для сверки, по «да».

## 3. Instagram API для плашки результатов
- Путь: **Instagram API with Instagram Login** (без страницы Facebook), хост `graph.instagram.com`, права
  `instagram_business_basic` + `instagram_business_manage_insights`; аккаунт — профессиональный (Автор/Бизнес).
- Метрики рилса: `views`, `reach`, `likes`, `comments`, `shares`, `saved`, `total_interactions`, `ig_reels_avg_watch_time`,
  `ig_reels_video_view_total_time`, `reels_skip_rate`, `reposts`. **Нет для рилсов:** `profile_visits`, `follows` (только
  лента/сторис) → переходы в Telegram считать отдельно: своя ссылка с меткой (t.me/…?start=reel_NN) или ключевое слово в
  описании («напиши АВТОМОНТАЖ»), счёт заявок вручную/ботом.
- Что нужно от неё: приложение на developers.facebook.com (тип Business), её вход, токен (60 дней, продлевается) → в Связку
  ключей. Для себя одной хватит режима разработки, проверка Meta не нужна.

## Что неизвестно
Цена Higgsfield Predictor; какой Telegram (канал или личка) и какой оффер (настройка системы / услуга / созвон, цена).

Источники: github.com/coreyhaines31/marketingskills; github.com/jutsuhq/open-source-higgsfield; github.com/codyclack/opensfield;
jutsustudio.com/blog/higgsfield-open-source-alternatives; gigazine.net/gsc_news/en/20260331-meta-tribe-v2;
arxiv.org/pdf/2605.18653; developers.facebook.com/docs/instagram-platform/reference/instagram-media/insights;
developers.facebook.com/blog/post/2025/03/24/user-and-media-insights-on-instagram-api-with-instagram-login

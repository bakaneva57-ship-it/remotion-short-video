# REPORT — Проверка пробных Reels через Claude in Chrome

**Дата:** 2026-11-18  
**Агент:** Claude Code (claude-sonnet-4-6)  
**Аккаунт:** @dadaria_ai  

---

## Результат: BLOCKED

**Причина:** Chrome-расширение Claude in Chrome не подключено.

Ошибка при вызове `tabs_context_mcp`:
> "Browser extension is not connected. Please ensure the Claude browser extension is installed and running (https://claude.ai/chrome), and that you are logged into claude.ai with the same account as Claude Code."

---

## Что проверялось

Попытка получить список вкладок браузера через `mcp__claude-in-chrome__tabs_context_mcp` (с `createIfEmpty: true`).

---

## Что не удалось проверить

Следующие Reels ID не были проверены из-за недоступности браузера:
- DfFegMNyV-T
- De9ewpVSrbs
- DfuaGb6yrBC
- DfFhnUhS_a6
- Dfzz7twy4_3
- Dfz5ZQ5SYpH
- Dfz5Xv-Se-K

---

## Альтернативные варианты (для Даши, если нужно)

1. **Вручную:** Зайти на instagram.com/dadaria_ai → нажать на три точки рядом с любым Reel → если есть опция «Пробный рил» / «Trial reel» — значит есть доступ.
2. **Instagram Creator Studio / Professional Dashboard:** В профессиональном дашборде Instagram иногда отдельная вкладка «Пробные ролики».
3. **Мобильное приложение:** Instagram → Профиль → ☰ → Creator tools → Пробные ролики (Trial Reels).
4. **Расширение подключить:** Установить расширение Claude in Chrome, войти в claude.ai с тем же аккаунтом, что и Claude Code — тогда браузерная проверка станет доступна.

---

## Вывод по API

Официальный Instagram Graph API (`GET /media?fields=is_trial_reel`) возвращает `nonexisting field` — это подтверждает, что поле `is_trial_reel` не экспортируется через API. Trial reels можно проверить только через браузерный интерфейс Instagram.

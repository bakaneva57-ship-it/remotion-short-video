# Доступы и подключения (реестр)

Правило (её слова 25.11): подключения и доступы хранятся в документах дома, чтобы ничего не терялось.
**Паролей, токенов и кодов здесь НЕТ** (файл в git): только где вход, каким способом и где подключено. Пароли держит она в менеджере паролей.

| Сервис | Как входить | Где подключено к Claude | Статус 25.11 |
|---|---|---|---|
| Metricool (выкладка IG, TikTok, YouTube, FB, LinkedIn) | Вход через Google, почта dariawork042@gmail.com (письма Metricool приходят туда; регистрация видна в письме «You're almost a Metricooler») | MCP `metricool` в `~/.claude.json`, отдельно по папкам; нужен `/mcp` → Authenticate | needs_auth, ждёт её входа |
| Postmypost (ВК) | её аккаунт Postmypost, project_id 377218, ВК account_id 2423591 | коннектор claude.ai (виден везде) | подключён |
| Gmail | dariawork042@gmail.com | коннектор claude.ai | подключён |
| Google Drive | тот же Google-аккаунт | коннектор claude.ai | подключён |
| Magnific, Higgsfield | её аккаунты | magnific: user-MCP; Higgsfield: коннектор | подключены |

## Как не терять подключения
- Подключения claude.ai (Gmail, Drive, Postmypost, Higgsfield) видны любому чату этого аккаунта. Подключения в `~/.claude.json` (Metricool, Magnific) привязаны к этому Mac и папке: в другом чате/на другом компьютере их надо входить заново. Antigravity их не видит.
- Фоновый Claude видит только то, что разрешено в `.claude/settings.json`. Не видит MCP — выкладка тихо не идёт (так было 23.11).
- Метрикул: перенести в Connectors claude.ai, когда там появится вариант (проверить после её входа).

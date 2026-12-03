#!/usr/bin/env python3
"""Stop-хук (её правило 22.11, повтор 24.11 «почему снова я напоминаю про длину чата?»).
Если чат длинный (файл переписки > LIMIT), один раз за порог заставляет Claude сказать про новый чат,
написать HANDOFF и фразу. Пороги: 1.5 МБ, потом каждые +1 МБ."""
import json, sys, os, pathlib
ev = json.load(sys.stdin); tp = ev.get("transcript_path")
if not tp or not os.path.exists(tp) or ev.get("stop_hook_active"): sys.exit(0)
import re
# 24.11: считаем без картинок (скриншоты в base64 раздували размер — ложная тревога на свежем чате)
raw = open(tp, encoding="utf-8", errors="ignore").read()
size = len(re.sub(r'"data":\s*"[A-Za-z0-9+/=]{200,}"', '""', raw).encode()); LIMIT = 4_000_000  # 24.11: 1,5 МБ ≈ 130 тыс. токенов — ложная тревога; правило — от 200 тыс. токенов
if size < LIMIT: sys.exit(0)
step = (size - LIMIT) // 1_000_000
flag = pathlib.Path.home() / ".config/factory" / f"chatlen-{pathlib.Path(tp).stem}-{step}"
if flag.exists(): sys.exit(0)
flag.parent.mkdir(parents=True, exist_ok=True); flag.touch()
print(json.dumps({"decision": "block", "reason":
  f"Чат длинный (переписка {size//1000} КБ). По её правилу: в конце ответа одной строкой «чат длинный, каждый ответ дороже — предлагаю новый чат», "
  "обнови HANDOFF в knowledge/sessions/ и дай фразу для нового чата в блоке кода. Не жди, пока она спросит."}, ensure_ascii=False))

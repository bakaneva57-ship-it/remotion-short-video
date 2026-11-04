"""Проверка примеров событий схемой."""
import json, sys
from jsonschema import Draft202012Validator, FormatChecker
schema = json.load(open(sys.argv[1]))
v = Draft202012Validator(schema, format_checker=FormatChecker())
ok = bad = 0
for n, line in enumerate(open(sys.argv[2]), 1):
    ev = json.loads(line)
    errs = list(v.iter_errors(ev))
    if errs: bad += 1; print(n, ev["type"], [e.message for e in errs])
    else: ok += 1
# отрицательный тест: без обязательного поля
neg = json.loads(open(sys.argv[2]).readline()); del neg["data"]["author"]
print("отрицательный тест отклонён:", bool(list(v.iter_errors(neg))))
print("ok", ok, "bad", bad)

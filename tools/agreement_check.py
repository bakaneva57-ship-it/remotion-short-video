#!/usr/bin/env python3
"""Stop-хук (21.11, её «да»): если в её последнем сообщении есть договорённость,
а в этом ответе не тронут knowledge/rules/договорённости.md — вернуть чат, чтобы записал."""
import json, re, sys

TRIG = re.compile(r"договорил|договор[её]нност|всегда|никогда|больше так не|это правило|запомни|запиши в правил|обещал|не делай так|с этого момента|впредь", re.I)
FILE = "договорённости.md"

def main():
    try:
        inp = json.load(sys.stdin)
    except Exception:
        return
    if inp.get("stop_hook_active"):
        return  # уже возвращали один раз — не зацикливаться
    path = inp.get("transcript_path")
    if not path:
        return
    rows = []
    for line in open(path, encoding="utf-8"):
        try:
            rows.append(json.loads(line))
        except Exception:
            pass
    # последнее настоящее сообщение пользователя (не результат инструмента)
    idx, text = None, ""
    for i in range(len(rows) - 1, -1, -1):
        r = rows[i]
        if r.get("type") != "user" or r.get("isSidechain"):
            continue
        c = (r.get("message") or {}).get("content")
        if isinstance(c, str):
            t = c
        elif isinstance(c, list):
            t = " ".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text")
        else:
            t = ""
        if t.strip() and not t.lstrip().startswith("<"):
            idx, text = i, t
            break
    if idx is None or not TRIG.search(text):
        return
    touched = FILE in json.dumps(rows[idx + 1:], ensure_ascii=False)
    if touched:
        return
    print(json.dumps({
        "decision": "block",
        "reason": ("В её сообщении похоже на договорённость/правило, а knowledge/rules/договорённости.md в этом ответе не изменён. "
                   "Если это решение — допиши строку (дата — правило — её слова — где исполняется — статус) и покажи её в ответе; "
                   "если оно про поведение скриптов — поправь и скрипт. Если договорённости нет — коротко скажи это и закончи."),
    }, ensure_ascii=False))

main()

"""Слова с таймкодами из whisper.cpp -ojf: python3 words.py IMG_1591 → печать «i s e слово»."""
import json, sys
from pathlib import Path

HERE = Path(__file__).parent


def words(name):
    d = json.load(open(HERE / "tr" / f"{name}.json"))
    out = []
    for seg in d["transcription"]:
        for t in seg["tokens"]:
            txt = t["text"]
            if txt.startswith("[_") or not txt.strip():
                continue
            s, e = t["offsets"]["from"] / 1000, t["offsets"]["to"] / 1000
            if txt.startswith(" ") or not out:
                out.append({"w": txt.strip(), "s": s, "e": e})
            else:
                out[-1]["w"] += txt
                out[-1]["e"] = e
    return out


if __name__ == "__main__":
    for i, w in enumerate(words(sys.argv[1])):
        print(i, w["s"], w["e"], w["w"])

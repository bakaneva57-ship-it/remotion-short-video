"""Проверяющий: машинная оценка черновика по правилам завода и сверка со стилем рефа → балл 0–100 и список провалов.

Архитектура: knowledge/architecture/critic-v0.1.md. Порог «к пользователю» считается вместе с Критиком-вкусом (агент Claude).
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any

import numpy as np

from . import layers, reading

WINDOW_MIN_PX = 400
MAX_WORDS = 4
PAUSE_S = 0.7
VOICE_GAP_S = 0.35  # тишина на дорожке голоса (основа без музыки): дольше — пауза не вырезана
FACE_GAP_S = 5.0
ACCOUNT = "dadaria"
# безопасная зона Reels для текста, px кадра 1080×1920 (правило 0110; 11.11: сверху 270 — строже площадок и сетки профиля 3:4)
STICKER_TOP_PX = 150
SAFE_PX = {"left": 60, "right": 120, "buttons_from": 1150, "top": 270, "bottom": 420}


def _overlap(a: list[float], b: list[float]) -> float:
    """Доля площади рамки a, закрытой рамкой b (рамки x, y, w, h в долях кадра)."""
    x0, y0 = max(a[0], b[0]), max(a[1], b[1])
    x1, y1 = min(a[0] + a[2], b[0] + b[2]), min(a[1] + a[3], b[1] + b[3])
    inter = max(0.0, x1 - x0) * max(0.0, y1 - y0)
    return inter / (a[2] * a[3] + 1e-9)


def _faces_at(faces: list[dict], t0: float, t1: float) -> list[list[float]]:
    return [f["box"] for f in faces if f["from"] < t1 and f["to"] > t0]


def _channel_balance(src: Path) -> dict:
    """Ошибка чтения/декодирования/тишина не превращаются в успешную проверку."""
    try:
        from .audio_channels import analyze
        report = analyze(src)
        return {"ok": report["verdict"] == "ok", "note": report["detail"], "kind": report.get("kind")}
    except Exception as e:
        return {"ok": False, "note": f"проверка каналов не выполнена: {e}", "kind": "check_error"}


def _loud(video: Path, sr: int = 16000) -> np.ndarray:
    """Где звучит речь: окна по 0,05 с, громче (90-й перцентиль − 25 дБ). Пусто — звука нет или ролик короче 1 с."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True)
    pcm = np.frombuffer(r.stdout, dtype=np.float32)
    hop = int(0.05 * sr)
    n = pcm.size // hop
    if n < 20:
        return np.zeros(0, dtype=bool)
    db = 20 * np.log10(np.sqrt((pcm[: n * hop].reshape(n, hop) ** 2).mean(axis=1)) + 1e-9)
    return db > np.percentile(db, 90) - 25


def _pauses(video: Path, loud: np.ndarray | None = None) -> list[float]:
    """Паузы в речи длиннее PAUSE_S (секунда начала каждой)."""
    loud = _loud(video) if loud is None else loud
    idx = np.nonzero(loud)[0]
    if idx.size == 0:
        return []
    out, run = [], 0
    for i in range(idx[0], idx[-1] + 1):
        run = 0 if loud[i] else run + 1
        if run == int(PAUSE_S / 0.05):
            out.append(round((i - run + 1) * 0.05, 2))
    return out


def voice_gaps(base: Path) -> list[tuple[float, float]]:
    """Невырезанные паузы на дорожке голоса: [(секунда, длина)]. Меряем основу ролика (без музыки) окнами 20 мс;
    щелчок петлички (громко, но короче 60 мс) — не речь, поэтому пауза со щелчком остаётся паузой. Тишина в начале и в конце — тоже.
    Правило на все монтажи, её слова 14.11.2026: «ВЫРЕЗАТЬ ПАУЗЫ В КОНЦЕ ВИДЕО ДО ЩЕЛЧКА… ЧТОБЫ НЕ БЫЛО ЩЕЛЧКА И КАДРЫ БЫЛИ ПРЯМ
    ВПРИТЫК ДРУГ К ДРУГУ» (до этого 12.11 и 13.11 — то же; общая проверка pauses по готовому файлу их не видела)."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(base), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True)
    a = np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768
    win = 320
    n = a.size // win
    if n < 50:
        return []
    db = 20 * np.log10(np.sqrt((a[: n * win].reshape(n, win) ** 2).mean(axis=1)) + 1e-9)
    loud = db > np.percentile(db, 90) - 21
    speech, i = loud.copy(), 0
    while i < n:  # короткие всплески — щелчки, не речь
        if loud[i]:
            j = i
            while j < n and loud[j]:
                j += 1
            if j - i < 3:
                speech[i:j] = False
            i = j
        else:
            i += 1
    out, i = [], 0
    while i < n:
        if not speech[i]:
            j = i
            while j < n and not speech[j]:
                j += 1
            if (j - i) * 0.02 >= VOICE_GAP_S:
                out.append((round(i * 0.02, 2), round((j - i) * 0.02, 2)))
            i = j
        else:
            i += 1
    return out


def uncaptioned_speech(loud: np.ndarray, caps: list[dict], min_s: float = 1.0) -> list[float]:
    """Речь звучит, а подписи нет дольше min_s (правило 11.11 «субтитры должны быть везде даже если вставки показаны»)."""
    on = np.zeros(loud.size, dtype=bool)
    for c in caps:
        on[int(c["from"] / 0.05): int(c["to"] / 0.05) + 1] = True
    out, run = [], 0
    for i, v in enumerate(loud & ~on[: loud.size]):
        run = run + 1 if v else 0
        if run == int(min_s / 0.05):
            out.append(round((i - run + 1) * 0.05, 2))
    return out


def _norm(w: str) -> str:
    return re.sub(r"[^\wё]", "", w.lower().replace("ё", "е"))


def repeated_phrases(lines: list[dict], within_s: float = 3.0, n: int = 3) -> list[float]:
    """Дубль фразы в подписях (правило 0102; 11.11 tf-scripts «"и как будто бы" повторяется дважды»): та же пара слов
    (слова равны по общему началу до 5 букв — чтение кадров обрезает концы: «буд» = «будто», но «какой» ≠ «какие»)
    снова в пределах within_s, не одновременно. «читай описание» не считается — оно повторяет речь нарочно."""
    def same(x: str, y: str) -> bool:
        n = min(len(x), len(y), 5)
        return x[:n] == y[:n]

    stream: list[tuple[str, float]] = []
    last: dict[str, float] = {}  # текст подписи → когда видели в последний раз
    for c in sorted(lines, key=lambda c: (c["from"], c["box"][1])):
        if "описан" in c["s"].lower():
            continue
        # 12.11 tf-tokens-hacks 59.75: та же подпись прочитана снова после пропуска чтения ≤ 1 с — это она же, не дубль
        seen, last[c["s"]] = last.get(c["s"]), c.get("to", c["from"])
        if seen is not None and c["from"] - seen <= 1.0:
            continue
        stream += [(w, c["from"]) for w in map(_norm, c["s"].split()) if len(w) >= 3]
    grams = [(tuple(w for w, _ in stream[i: i + n]), stream[i][1]) for i in range(len(stream) - n + 1)]
    out: list[float] = []
    for i, (g, t0) in enumerate(grams):
        if any(p[1] + 0.3 < t0 <= p[1] + within_s and all(same(x, y) for x, y in zip(g, p[0])) for p in grams[:i]) \
                and (not out or t0 - out[-1] > 1.0):
            out.append(round(t0, 2))
    if n >= 3:  # оборванная попытка: два слова и сразу те же два («я хотела сказать, я хотела сказать что…»)
        for i in range(len(stream) - 3):
            t0 = stream[i + 2][1]
            if same(stream[i][0], stream[i + 2][0]) and same(stream[i + 1][0], stream[i + 3][0]) \
                    and stream[i][1] + 0.3 < t0 and all(abs(t0 - d) > 1.0 for d in out):
                out.append(round(t0, 2))
    return sorted(out)


def edge_seams(video: Path, fps: float = 2.0) -> list[float]:
    """Полоса у левого/правого края кадра (11.11 tf-scripts 0:16 «неаккуратно наложена, слева видна черная полоса»): вставка
    встала не на весь кадр, и в 3–90 px от края по всей высоте идёт вертикальный шов. Шов = столбец, где больше половины строк
    резко меняют яркость (> 25 из 255). Проверено 11.11: шов 15,5–18 с даёт 0,52–0,66, интерфейс Студии во вставке — 0,40."""
    w, h = 360, 640
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"fps={fps},scale={w}:{h},format=gray",
                        "-f", "rawvideo", "-"], capture_output=True)
    frames = np.frombuffer(r.stdout, dtype=np.uint8)
    if frames.size < w * h:
        return []
    frames = frames[: frames.size // (w * h) * w * h].reshape(-1, h, w).astype(np.int16)
    out: list[float] = []
    for i, f in enumerate(frames):
        frac = (np.abs(np.diff(f, axis=1)) > 25).mean(axis=0)
        if max(frac[:30].max(), frac[-30:].max()) > 0.5:
            t = round(i / fps, 2)
            if not out or t - out[-1] > 1.0:
                out.append(t)
    return out


def caption_band(text: list[dict]) -> list[dict]:
    """Строки подписи на экране: и крупная, и мелкая строка (мелкую чтение кадров относит к «ui» по высоте), без надписей
    внутри вставок (их убирает apply_plan) и без мелкого текста интерфейсов. Нужна для покрытия речи и дублей (11.11)."""
    return [t for t in text if t["kind"] in ("caption", "ui") and t["box"][3] >= 0.015
            and 0.08 <= t["box"][1] + t["box"][3] / 2 <= 0.9]  # на вставках «Подкастный» поднимает подпись вверх (capYIns)


def _panel_width_px(video: Path, t: float, box: list[float]) -> float:
    """Ширина светлой панели окна (px из 1080) по кадру: самая длинная полоса светлых пикселей в строках внутри рамки текста
    (пропуски ≤ 12 px — это буквы). Текст внутри окна уже окна, поэтому меряем панель, а не текст (5.11)."""
    w, h = 360, 640
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1", "-vf", f"scale={w}:{h},format=gray",
                        "-f", "rawvideo", "-"], capture_output=True)
    if len(r.stdout) < w * h:
        return box[2] * 1080
    g = np.frombuffer(r.stdout[: w * h], dtype=np.uint8).reshape(h, w)
    best = 0
    for y in np.linspace(box[1] * h, (box[1] + box[3]) * h, 7).astype(int).clip(0, h - 1):
        run = gap = 0
        for v in g[y]:
            if v > 225:
                run, gap = run + 1 + gap, 0
            elif run and gap < 12:
                gap += 1
            else:
                best, run, gap = max(best, run), 0, 0
        best = max(best, run)
    return max(best * 1080 / w, box[2] * 1080)


def _words(s: str) -> set[str]:
    return set(re.sub(r"[^\wё]+", " ", s.lower()).split())


INSERT_KINDS_WITH_PICTURE = ("card", "fan", "screen", "beforeafter", "full")


def _insert_box(i: dict[str, Any]) -> list[float]:
    """Где на кадре вставка из плана (доли кадра 1080×1920): окно-карточка, веер, скрин, «до/после» или весь кадр."""
    if i["kind"] == "full":
        return [0.0, 0.0, 1.0, 1.0]
    top = (i.get("top") or 1000) / 1920
    h = (i.get("height") or 560) / 1920
    return [0.04, top, 0.92, h + (0.04 if i["kind"] == "fan" else 0.0)]


def normalize_plan(plan: dict[str, Any]) -> dict[str, Any]:
    """План «Подкастного» (`tools/etot_build.py`: inserts без kind, captions small/big, title) → вид плана Тенфолда, который
    читают проверки: вставки на весь экран, наши фразы = подписи + заголовок. До 11.11 с таким планом Проверяющий падал (KeyError)."""
    if all("kind" in i for i in plan.get("inserts", [])) and "captions" not in plan:
        return plan
    phrases = [{"from": c["from"], "to": c["to"], "words": [{"text": f"{c.get('small', '')} {c.get('big', '')}".strip()}]}
               for c in plan.get("captions", [])]
    title = plan.get("title") or {}
    if title.get("text"):
        phrases.append({"from": 0.0, "to": float(title.get("to", 5.0)), "words": [{"text": title["text"]}]})
    # наклейка на весь кадр (её видео, 14.11) — такая же вставка «full»: текст на её экране не подпись и не окно;
    # own: лицо в её собственном видео — это она, «человек в кадре» считается
    full_st = [{"from": k["from"], "to": k["to"], "kind": "full", "own": True, "src": k.get("src")} for k in plan.get("stickers") or [] if k.get("full")]
    return {**plan, "phrases": plan.get("phrases") or phrases,
            "inserts": [{**i, "kind": i.get("kind", "full")} for i in plan.get("inserts", [])] + full_st}


def apply_plan(rd: dict[str, Any], plan: dict[str, Any]) -> dict[str, Any]:
    """Отделить наше от содержимого вставок по плану ролика (6.11): подпись — только та, что совпадает со словами фразы плана
    в это время; надписи и лица ВНУТРИ наших вставок (экран ноутбука, лица на фото) — не подписи и не «лицо героя»."""
    phrases = plan.get("phrases", [])
    ins = [i for i in plan.get("inserts", []) if i["kind"] in INSERT_KINDS_WITH_PICTURE]

    def ours(c: dict[str, Any]) -> bool:
        w = _words(c["s"])
        near = set().union(*[_words(" ".join(x["text"] for x in p["words"])) for p in phrases
                             if p["from"] - 0.5 < c["to"] and p["to"] + 0.5 > c["from"]] or [set()])
        return bool(w) and len(w & near) >= 0.6 * len(w)

    def inside(f: dict[str, Any]) -> bool:
        cx, cy = f["box"][0] + f["box"][2] / 2, f["box"][1] + f["box"][3] / 2
        span = max(f["to"] - f["from"], 1e-6)  # лицо — часть вставки, только если больше половины его времени внутри неё
        return any(min(i["to"], f["to"]) - max(i["from"], f["from"]) >= 0.5 * span
                   and (b := _insert_box(i))[0] <= cx <= b[0] + b[2] and b[1] <= cy <= b[1] + b[3] for i in ins if not i.get("own"))

    full = [i for i in ins if i["kind"] == "full"]
    in_full = lambda t: any(i["from"] < t["to"] and i["to"] > t["from"] for i in full)  # noqa: E731 — кадр вставки, не окно
    text = [t if t["kind"] != "caption" or ours(t) else {**t, "kind": "inset"} for t in rd["text"]
            if not (in_full(t) and not (t["kind"] in ("caption", "ui") and ours(t)))]  # 11.11: мелкая строка подписи — «ui»
    return {**rd, "text": text, "faces": [f for f in rd["faces"] if not inside(f)]}


PRIVATE = [  # чужие данные в кадре вставки (Критик 6.11 нашёл в «Блоге» имена в чате, ники, почту)
    (re.compile(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", re.I), "почта"),
    (re.compile(r"(?<![\w@])@[a-z0-9_.]{3,}", re.I), "@ник"),
    (re.compile(r"\b[a-z0-9_.]*[a-z]\d{2,}[a-z0-9_.]*\b|\b[a-z]+[._][a-z0-9_.]{2,}\b", re.I), "ник"),
    (re.compile(r"\b[А-ЯЁ][а-яё]{2,} [А-ЯЁ][а-яё]{3,}(?:ова|ева|ина|ова|ко|ук|ий|ов|ев|ин)\b"), "имя и фамилия"),
]


def privacy(rd: dict[str, Any], plan: dict[str, Any]) -> list[dict[str, Any]]:
    """Надписи внутри наших вставок, похожие на чужие данные: почта, @ники, ники с цифрами/точками, «Имя Фамилия»."""
    # 12.11: own — наши экраны и её съёмки (ins_extra "own": true): чужих данных там нет, а код читается латинским мусором
    ins = [i for i in plan.get("inserts", []) if i["kind"] in INSERT_KINDS_WITH_PICTURE and not i.get("own")]
    out = []
    for t in rd["text"]:
        cx, cy = t["box"][0] + t["box"][2] / 2, t["box"][1] + t["box"][3] / 2
        if not any(i["from"] < t["to"] and i["to"] > t["from"] and (b := _insert_box(i))[0] <= cx <= b[0] + b[2]
                   and b[1] <= cy <= b[1] + b[3] for i in ins):
            continue
        for rx, what in PRIVATE:
            m = rx.search(t["s"])
            if m and not (what == "ник" and _code_not_nick(m.group(0))):
                out.append({"at": round(t["from"], 2), "what": what, "text": m.group(0)})
                break
    return out


def _code_not_nick(s: str) -> bool:
    """Серийник или код, а не ник человека (11.11, tf-scripts: «KZ.0049422», «004N17» на камере ARRI, «BTCH01» на таймлайне Avid):
    ники в Instagram строчные, и букв в них больше, чем цифр. Заглавные или почти одни цифры — не ник."""
    letters = sum(ch.isalpha() for ch in s)
    digits = sum(ch.isdigit() for ch in s)
    # 12.11 tf-tokens-hacks: «a_TRATLiVil» — русская строка HANDOFF, прочитанная латиницей; заглавные внутри = мусор чтения
    mixed = sum(ch.isupper() for ch in s[1:]) >= 2
    return not any(ch.islower() for ch in s) or letters < 3 or digits > letters or mixed


def insert_freezes(video: Path, plan: dict[str, Any], min_s: float = 2.0) -> list[float]:
    """Вставка стоит стоп-кадром дольше min_s по своей области кадра (весь кадр при этом живой — freezedetect его не видит)."""
    bad = []
    for i in plan.get("inserts", []):
        if i["kind"] not in INSERT_KINDS_WITH_PICTURE or i["to"] - i["from"] < min_s + 0.5:
            continue
        x, y, w, h = _insert_box(i)
        if i["kind"] == "fan":  # только центральная карточка: между карточками видно живого человека
            hp = i.get("height") or 520
            wp = max(300, hp * 0.6)
            x, w, h = (540 - wp / 2 + 20) / 1080, (wp - 40) / 1080, (hp - 40) / 1920
            y = y + 20 / 1920
        h = min(h, 1 - y)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-ss", f"{i['from'] + 0.4:.2f}", "-t", f"{i['to'] - i['from'] - 0.5:.2f}", "-i", str(video),
                            "-vf", f"crop=iw*{w:.3f}:ih*{h:.3f}:iw*{x:.3f}:ih*{y:.3f},freezedetect=n=0.002:d={min_s}", "-an", "-f", "null", "-"],
                           capture_output=True, text=True)
        if "freeze_start" in r.stderr:
            bad.append(round(i["from"], 2))
    return bad


def _freezes(video: Path, min_s: float = 0.8) -> list[float]:
    """Стоп-кадры длиннее min_s (ffmpeg freezedetect): «ничего не зависает» (правило 28.10; Критик 5.11 нашёл стоп-кадр в финале)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-vf", f"freezedetect=n=0.003:d={min_s}", "-map", "0:v", "-f", "null", "-"],
                       capture_output=True, text=True)
    return [round(float(m), 2) for m in re.findall(r"freeze_start: ([\d.]+)", r.stderr)]


def _lufs(video: Path) -> float | None:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(m[-1]) if m else None


def _stem_lufs(src: Path, stream: int | None = None) -> float | None:
    """Громкость одной дорожки (LUFS): stream — номер аудиодорожки файла, None — весь файл."""
    cmd = ["ffmpeg", "-hide_banner", "-i", str(src)] + (["-map", f"0:a:{stream}"] if stream is not None else []) + ["-af", "ebur128", "-f", "null", "-"]
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(cmd, capture_output=True, text=True).stderr)
    return float(m[-1]) if m else None


def music_gap(video: Path, plan: dict[str, Any] | None) -> tuple[float | None, str]:
    """П2 (правило музыки 13.11): разрыв голос−музыка в дБ. Нужны раздельные дорожки: в плане voice/music (файлы)
    или в файле ≥ 2 аудиодорожек (0 — голос, 1 — музыка). В обычном mp4 они уже слиты: вернёт (None, причина)."""
    voice = music = None
    if plan and plan.get("voice") and plan.get("music"):
        voice, music = _stem_lufs(Path(plan["voice"])), _stem_lufs(Path(plan["music"]))
    else:
        n = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(video)],
                           capture_output=True, text=True).stdout.split()
        if len(n) >= 2:
            voice, music = _stem_lufs(video, 0), _stem_lufs(video, 1)
    if voice is None or music is None:
        return None, "нет раздельных дорожек голос/музыка (дорожки слиты в одну), замер невозможен"
    return round(voice - music, 1), f"голос {voice} LUFS, музыка {music} LUFS"


def glued_words(plan: dict[str, Any]) -> list[tuple[float, str]]:
    """Слипшиеся слова в пословных подписях плана: «вclaude» (кириллица вплотную к латинице) и «claudecode» (два соседних слова
    фразы без пробела). 14.11: «Сервис» ч2 получил 100/100 с такими подписями — глазами по кадру видно, распознаванием нет."""
    toks = [_norm(w) for c in plan.get("captions", []) for w in f"{c.get('small', '')} {c.get('big', '')}".split()]
    toks = [t for t in toks if t]
    known = set(toks)
    pairs = {a + b for a, b in zip(toks, toks[1:])} | {a + b + c for a, b, c in zip(toks, toks[1:], toks[2:])}
    bad = []
    for w in plan.get("words", []):
        for tok in str(w.get("w", "")).split():
            n = _norm(tok)
            if re.search(r"[а-яё][a-z]|[a-z][а-яё]", n) or (n in pairs and n not in known):
                bad.append((float(w.get("from", 0.0)), tok))
    return bad


def caption_contrast(base: Path, plan: dict[str, Any], min_ratio: float = 3.0) -> list[float]:
    """Секунды, где белая подпись стоит на светлом фоне (её правки 15.11, трижды за вечер: «сливаются белые субтитры», «затемнить низ»).
    Меряем по основе ролика (без подписей) в полосе подписи, с учётом затемнения capBack; контраст белого с фоном < 3:1 (норма для
    крупного текста) — плохо. На вставках во весь кадр не меряем: основу там не видно. Разбор: research/2026-11-15-почему-судьи-не-совпадают-с-ней.md."""
    y0 = float(plan.get("capY") or 0.7)
    if plan.get("capMode") == "ultra" and plan.get("ultraTopSource"):  # Ультра: на исходнике подпись выше (её правка «Дананг» 15.11)
        y0 = float(plan["ultraTopSource"])
    shade = {"dark": 0.6, "blur": 0.45}.get(plan.get("capBack") or "", 0.0)
    w, h = 108, 192
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(base), "-vf", f"fps=1,scale={w}:{h},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    fr = np.frombuffer(raw[:len(raw) // (w * h) * w * h], np.uint8).reshape(-1, h, w)
    band = fr[:, int(y0 * h):int(min(1.0, y0 + 0.07) * h), int(0.2 * w):int(0.8 * w)].astype(float) / 255
    covered = [(i["from"], i["to"]) for i in plan.get("inserts", []) if i.get("kind", "full") == "full"]
    shown = [(x["from"], x["to"]) for x in plan.get("words") or plan.get("captions") or []]
    bad = []
    for t in range(len(band)):
        if any(a <= t < b for a, b in covered) or not any(a < t + 1 and b > t for a, b in shown):
            continue
        v = float(np.percentile(band[t], 75)) * (1 - shade)  # светлая четверть полосы: слово попадает и на светлые места
        lin = v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
        if 1.05 / (lin + 0.05) < min_ratio:
            bad.append(float(t))
    return bad


def check(video: Path, style_numbers: dict[str, Any] | None = None, style_layers: dict[str, Any] | None = None,
          account: str = ACCOUNT, draft: bool = False, plan: dict[str, Any] | None = None,
          rules: list[dict[str, Any]] | None = None, must: dict[str, Any] | None = None) -> dict[str, Any]:
    """must — состав стиля из рецепта (knowledge/recipes/<стиль>.json → must): заголовок, плотность вставок, музыка.
    14.11 аудит: без него Проверяющий мерил только аккуратность — «Сервис» без заголовка получил 94, её «Лучший» 97."""
    must = must or {}
    max_words = rule_max_words(rules) or MAX_WORDS
    glued = glued_words(plan) if plan else []  # до normalize_plan: нужны исходные captions и words
    base = Path(__file__).resolve().parents[2] / "engine/remotion/public" / str((plan or {}).get("video") or "-")
    vgaps = voice_gaps(base) if base.is_file() else None  # основа ролика без музыки; у планов без поля video проверки нет
    channel_checks = [("мастер", _channel_balance(video))]
    if base.is_file():
        channel_checks.append(("голос до микса", _channel_balance(base)))
    elif (plan or {}).get("video"):
        channel_checks.append(("голос до микса", {"ok": False, "note": "голосовая основа из плана не найдена", "kind": "missing_voice"}))

    plan = normalize_plan(plan) if plan else plan
    # Последовательное появление слов требует 4 fps и после 90 с: при 2 fps
    # трекер склеивает разные стадии строки и находит мнимые дубли/наложения.
    rd = reading.read(video, fps=4) if plan and plan.get("capMode") == "ultra" else reading.read(video)
    private = privacy(rd, plan) if plan else []  # по сырому чтению: apply_plan убирает текст со вставок во весь экран
    if plan:  # с планом ролика: содержимое наших вставок не считается подписями и лицом героя
        rd = apply_plan(rd, plan)
    caps_layers = layers.captions(video, rd)
    wins = layers.windows(rd)
    lay = layers.summary(caps_layers, wins)
    caps = [t for t in rd["text"] if t["kind"] == "caption"]
    faces = rd["faces"]
    dur = rd["duration"]
    checks: list[dict[str, Any]] = []

    def add(cid: str, rule: str, weight: int, bad: list, detail: str, total: int | None = None) -> None:
        share_ok = 1.0 if not total else max(0.0, 1 - len(bad) / total)
        ok = not bad
        checks.append({"id": cid, "rule": rule, "weight": weight, "ok": ok, "earned": round(weight * (1.0 if ok else share_ok * 0.5), 1),
                       "detail": detail, "seconds": [round(b, 2) for b in bad[:12]]})

    on_face = [c["from"] for c in caps if any(_overlap(c["box"], f) > 0.15 for f in _faces_at(faces, c["from"], c["to"]))]
    add("text_on_face", "Текст не заходит на лицо", 15, on_face, f"подписей на лице: {len(on_face)} из {len(caps)}", len(caps))
    win_face = [w["from"] for w in wins if any(_overlap(f, w["box"]) > 0.2 for f in _faces_at(faces, w["from"], w["to"]))]
    add("window_on_face", "Окна/вставки не закрывают лицо", 15, win_face, f"окон на лице: {len(win_face)} из {len(wins)}", len(wins))
    long_caps = [c["from"] for c in caps if len(c["s"].split()) > max_words]
    add("words", f"Не больше {max_words} слов в куске подписи", 8, long_caps, f"длинных подписей: {len(long_caps)}", len(caps))
    # 11.11 (вечер): раньше проверялись только поля 4 %, а правило 0110 говорит о зоне Reels; «"где сценарии?" слишком высоко…
    # учитывай рамки инсты» → зона по строгим числам площадок и сетке профиля 3:4 (research/2026-11-12-ролик-за-30-минут.md §3)
    l, r_, t_, b_ = SAFE_PX["left"] / 1080, SAFE_PX["right"] / 1080, SAFE_PX["top"] / 1920, SAFE_PX["bottom"] / 1920
    # справа кнопки Reels (лайк, комментарий…) стоят в нижней части кадра: там отступ SAFE_PX["right"], выше — как слева
    off = [c["from"] for c in caps if c["box"][0] < l or c["box"][1] < t_ or c["box"][1] + c["box"][3] > 1 - b_
           or c["box"][0] + c["box"][2] > 1 - (r_ if c["box"][1] + c["box"][3] / 2 > SAFE_PX["buttons_from"] / 1920 else l)]
    add("in_frame", "Подпись в безопасной зоне Reels (слева {left}, справа {right} ниже {buttons_from} px, сверху {top}, "
        "снизу {bottom} px)".format(**SAFE_PX), 6, off, f"вне зоны: {len(off)}", len(caps))
    band = caption_band(rd["text"])
    loud = _loud(video)
    bare = uncaptioned_speech(loud, band) if loud.size else []
    # 16.11 «Клуб» 0:40: слово под ключевой фразой нарочно молчит (оно уже крупно на экране, rule:0109) — фраза-акцент считается подписью
    acc = ((plan or {}).get("ultra") or {}).get("accents") or []
    bare = [b for b in bare if not any(x["from"] - 0.3 <= b <= x["to"] + 0.3 for x in acc)]
    add("caption_coverage", "Подпись есть всё время, пока звучит речь, и на вставках тоже (правило 11.11)", 8, bare,
        f"речь без подписи: {len(bare)} мест")
    # 11.11: запрет — повтор 3+ слов подряд; повтор 2 слов часто нарочный («как жили без этого и как… без этого») —
    # только подсказка Критику в отчёте, ролик не блокирует
    # 16.11: заголовок на экране — не дубль речи («мужчины эмоционально тупые?» в заголовке и те же слова в хуке дали ложный запрет 0156)
    ttl = (plan or {}).get("title") or {}
    ttl_words = _words(f"{ttl.get('text', '')} {ttl.get('sub', '')}".replace("*", ""))
    band_dup = [c for c in band if not (ttl_words and c["from"] < float(ttl.get("to", 0)) + 0.5 and _words(c["s"]) and _words(c["s"]) <= ttl_words)]
    # 17.11 «Дананг» 66 с: фраза-акцент антиквой («Попробуем ещё раз») поверх той же речи — не дубль, как и заголовок
    band_dup = [c for c in band_dup if not any(x["from"] - 0.5 <= c["from"] <= x["to"] + 0.5 and _words(c["s"])
                                               and _words(c["s"]) <= _words(x.get("text", "")) for x in acc)]
    dup = repeated_phrases(band_dup)
    maybe = [t for t in repeated_phrases(band_dup, n=2) if all(abs(t - d) > 1.0 for d in dup)]
    add("dup_phrase", "Фраза не повторяется дублем (оставлен последний вариант)", 8, dup,
        f"повторов: {len(dup)}" + (f"; послушать, не дубль ли (2 слова): {', '.join(f'{t:g} с' for t in maybe[:6])}" if maybe else ""))
    seams = edge_seams(video)
    add("edge_seam", "Вставка ровно на весь кадр: нет полосы у края", 6, seams, f"кадров с полосой: {len(seams)}")
    on_win = [c["from"] for w in wins for c in caps if c["from"] < w["to"] and c["to"] > w["from"] and _overlap(c["box"], w["box"]) > 0.3]
    add("text_on_window", "Подпись не стоит на окне/плашке", 8, on_win, f"подписей на окне: {len(on_win)}", len(caps))
    clash = sorted({round(max(a["from"], b["from"]), 2) for i, a in enumerate(caps) for b in caps[i + 1:]
                    if min(a["to"], b["to"]) - max(a["from"], b["from"]) > 0.3 and a["s"] != b["s"]
                    and not (abs(a["from"] - b["from"]) < 0.15 and abs(a["to"] - b["to"]) < 0.15)  # 11.11: строки одного блока (заголовок в 2 строки)
                    and _overlap(a["box"], b["box"]) > 0.05  # 11.11: условие было закомментировано по ошибке
                    and abs(a["box"][1] - b["box"][1]) < max(a["box"][3], b["box"][3]) * 1.2})
    add("text_on_text", "Текст не стоит на тексте (заголовок, подпись, надпись в кадре)", 8, clash, f"наложений: {len(clash)}", len(caps))
    # план с low=True — её решение 6.11 «опустить в самый низ экрана, да»: граница зоны кнопок 90 % вместо 80 %
    edge = 0.90 if (plan or {}).get("low") else 0.80
    low = [w["from"] for w in wins if w["box"][1] + w["box"][3] > edge]
    add("window_safe", f"Окно не заходит в нижнюю зону Reels (ниже {edge:.0%} — описание и кнопки)", 6, low, f"окон в зоне кнопок: {len(low)}", len(wins))
    frz = _freezes(video)
    add("freeze", "Ничего не зависает (стоп-кадр > 0,8 с)", 8, frz, f"стоп-кадров: {len(frz)}")
    if plan:  # проверки по плану (6.11, из находок Критика — чтобы дорогой Критик смотрел один раз)
        ifrz = insert_freezes(video, plan)
        add("insert_freeze", "Вставка не стоит стоп-кадром дольше 2 с (фото — с движением)", 6, ifrz, f"неподвижных вставок: {len(ifrz)}")
        add("privacy", "Во вставках нет чужих данных (почта, @ники, имя и фамилия)", 10, [p["at"] for p in private],
            "; ".join(f"{p['at']} с {p['what']} «{p['text']}»" for p in private[:6]) or "не найдено")
        # правила 7.11 (её правки → проверки): вставки на весь экран, образ а не слово/цифра, музыка тихо или нет
        ins = [i for i in plan.get("inserts", []) if i.get("kind") in INSERT_KINDS_WITH_PICTURE]
        if len(ins) >= 4:
            nfull = sum(1 for i in ins if i["kind"] == "full")
            add("full_share", "Вставки периодически на весь экран (≥ 1 из 4, правило 7.11)", 6,
                [] if nfull >= max(1, len(ins) // 4) else [0.0], f"на весь экран {nfull} из {len(ins)}")
        wordy = [i.get("from", i.get("cut_t", 0.0)) for i in plan.get("inserts", [])
                 if i.get("kind") in ("word", "number", "text") or (i.get("text") and not (i.get("file") or i.get("src")))]
        add("insert_is_image", "Вставка — образ, не слово и не цифра (правило 7.11)", 6, wordy, f"слов/цифр вместо образа: {len(wordy)}")
        mdb = plan.get("music_db")
        add("music_quiet", "Музыки нет или она очень тихая, ≤ −28 дБ (правило 7.11)", 4,
            [0.0] if mdb is not None and mdb > -28 else [], f"музыка: {mdb if mdb is not None else 'нет'}")
        if not must.get("music") and any(r["check"].get("script") == "no_music" for r in rules or []):  # только где правило «Музыки нет» (разговорные); стиль с музыкой — нет
            music = plan.get("music")
            has_music = mdb is not None or bool(music.get("src") if isinstance(music, dict) else music)
            add("no_music", "Музыки нет (разговорные, её решение 11.11)", 6, [0.0] if has_music else [],
                f"музыка: {(music or {}).get('src') if isinstance(music, dict) else (mdb if mdb is not None else 'нет')}")
        hidden = [i.get("from", 0.0) for i in plan.get("inserts", []) if i.get("no_cap") or i.get("noCap")]
        add("caption_on_inserts", "Подпись не прячется на вставках (вставку со своим текстом заменить, 11.11)", 6, hidden,
            f"вставок без подписи: {len(hidden)}")
    stick_w = [x["w"] for x in (plan or {}).get("stickers") or [] if x.get("w")]
    min_px = min(WINDOW_MIN_PX, int(0.85 * min(stick_w) * 1080)) if stick_w else WINDOW_MIN_PX  # наклейка стиля 0,36 кадра = 389 px: порог 400 был ложным (14 из 15)
    small = [w["from"] for w in wins if _panel_width_px(video, (w["from"] + w["to"]) / 2, w["box"]) < min_px]
    add("window_size", f"Окно не мельче {min_px} px", 6, small, f"мелких окон: {len(small)} из {len(wins)}", len(wins))
    pauses = _pauses(video, loud)
    add("pauses", f"Нет пауз длиннее {PAUSE_S} с", 8, pauses, f"пауз: {len(pauses)}")
    seen = sorted((f["from"], f["to"]) for f in faces)
    gaps, last = [], 0.0
    for a, b in seen:
        if a - last > FACE_GAP_S:
            gaps.append(last)
        last = max(last, b)
    if dur - last > FACE_GAP_S:
        gaps.append(last)
    add("face_gap", f"Человек в кадре не реже чем раз в {FACE_GAP_S:.0f} с", 6, gaps, f"разрывов: {len(gaps)}")
    if draft:  # громкость выравнивает выпускной рендер (render_deliver.sh); на черновике не оцениваем, но показываем
        checks.append({"id": "loudness", "rule": "Громкость −14 LUFS ± 1,5", "weight": 0, "ok": True, "earned": 0,
                       "detail": f"черновик: {_lufs(video)} LUFS, выровняет выпускной рендер", "seconds": []})
    else:
        lufs = _lufs(video)
        add("loudness", "Громкость −14 LUFS ± 1,5", 4, [] if lufs is not None and abs(lufs + 14) <= 1.5 else [0.0], f"{lufs} LUFS")
    # 6.11: ник не показываем нигде («убрать ее со всех роликов») — проверка перевёрнута; account="" — не проверять
    if account:
        seen = sorted({round(t["from"], 1) for t in rd["text"] if account in t["s"].lower().replace(" ", "")}
                      | ({0.0} if any(account in w.lower().replace(" ", "") for w in rd.get("watermark", [])) else set()))
        add("account", f"Ника {account} нет нигде (правило 6.11)", 4, seen, f"ник в кадре: {len(seen)}")

    gap, gap_txt = music_gap(video, plan)
    if gap is None:  # предупреждение: ограничение, а не провал
        checks.append({"id": "music_gap", "rule": "Музыка ≥ 15 дБ ниже голоса (П2)", "weight": 0, "ok": True, "earned": 0,
                       "detail": "предупреждение: " + gap_txt, "seconds": []})
    else:
        add("music_gap", "Музыка ≥ 15 дБ ниже голоса (П2)", 6, [] if gap >= 15 else [0.0], f"разрыв {gap} дБ ({gap_txt}), цель 18–22")

    match: dict[str, Any] = {}
    # 7.11: сверка со стилем — только если формат ролика совпадает с форматом стиля («отходить не от стиля, а от формата»)
    # 11.11: сходство с рефом — только внутри слоя «стиль»: нет у ролика правил стиля — не сверяем
    has_style = rules is None or any(r["layer"] == 2 for r in rules)
    fmt_ok = has_style and (not plan or not plan.get("format") or not (style_layers or {}).get("format") or plan["format"] == style_layers["format"])
    if style_numbers and fmt_ok:
        mine = rd["numbers"]
        def near(key: str, tol: float, rel: bool = False) -> tuple[bool, str]:
            a, b = mine.get(key), style_numbers.get(key)
            if a is None or b is None:
                return True, "нет данных"
            ok = abs(a - b) <= (tol * b if rel else tol)
            return ok, f"у нас {a}, у рефа {b}"
        for cid, rule, key, tol, rel in [("style_words", "Слов в подписи как у рефа (±0,7)", "caption_words_avg", 0.7, False),
                                         ("style_hold", "Подпись держится как у рефа (±40 %)", "caption_hold_avg_s", 0.4, True),
                                         ("style_accent", "Доля акцента как у рефа (±0,1)", None, 0.1, False)]:
            if key is None:
                a, b = lay.get("accent_share"), (style_layers or {}).get("accent_share")
                ok = a is None or b is None or abs(a - b) <= tol
                txt = f"у нас {a}, у рефа {b}"
            else:
                ok, txt = near(key, tol, rel)
            add(cid, rule, 4, [] if ok else [0.0], txt)
            match[cid] = txt
        zone_ok = mine.get("caption_zone") == style_numbers.get("caption_zone") or not style_numbers.get("caption_zone")
        add("style_zone", "Зона подписей как у рефа", 4, [] if zone_ok else [0.0],
            f"у нас {mine.get('caption_zone')}, у рефа {style_numbers.get('caption_zone')}")
        want = (style_layers or {}).get("caption_in")
        got = lay.get("caption_in")
        key_ok = not want or (got and any(k in got for k in want.split(" + ")))
        add("style_entry", "Подпись появляется как у рефа", 4, [] if key_ok else [0.0], f"у нас «{got}», у рефа «{want}»")

    # состав стиля (14.11): заголовок, плотность вставок, музыка — по плану ролика; провал = запрет, «на правки» при любом балле
    style_broken: list[dict[str, Any]] = []
    if plan and plan.get("words"):  # слипшиеся слова — брак при любом балле
        rule, detail = "Слова в подписи не слиплись", "слиплось: " + (", ".join(f"«{w}» {t:g} с" for t, w in glued[:6]) or "нет")
        add("caption_glued", rule, 6, [t for t, _ in glued], detail, len(plan["words"]))
        if glued:
            style_broken.append({"rule": "подписи:caption_glued", "text": rule, "check": "caption_glued", "detail": detail,
                                 "seconds": [round(t, 2) for t, _ in glued[:12]]})
    # 15.11 (разбор Fable): её правки по форме, которые Проверяющий не называл раньше неё, — запреты при любом балле.
    # Наклейки берём из плана (точные координаты): чтение кадра видело 3 наклейки из 37 в «Мужчинах».
    if plan and plan.get("stickers"):
        st = [k for k in plan["stickers"] if not k.get("full")]
        # верх для наклеек — 150 px (шапка просмотра Reels), а не 270 (обрезка обложки в сетке профиля: наклейка не обложка).
        # 16.11 проверено кадром: при 270 наклейка на крупном плане садится на лоб, при ~160 — над головой.
        st_top = STICKER_TOP_PX / 1920
        out = [k["from"] for k in st if k["x"] < l - 1e-6 or k["x"] + k["w"] > 1 - l + 1e-6 or k["y"] < st_top - 1e-6]
        rule = f"Наклейка внутри рамки Instagram (по бокам {SAFE_PX['left']} px, сверху {STICKER_TOP_PX} px)"
        detail = f"наклеек вне рамки: {len(out)} из {len(st)}"
        add("sticker_frame", rule, 8, out, detail, len(st))
        if out:
            style_broken.append({"rule": "её правка 15.11:sticker_frame", "text": rule, "check": "sticker_frame", "detail": detail, "seconds": [round(t, 2) for t in out[:12]]})
    # 16.11 (t-judge-exam): наклейка не садится на лицо — её правка «заголовок и текст налазит на лицо» и ловушка 16.11 (y 0,145 → лоб).
    # Рамка наклейки — из плана: ширина w, высота по пропорции картинки, не выше 300 px (STICKER_MAX_H в EtotClip.tsx).
    if plan and plan.get("stickers"):
        pub = Path(__file__).resolve().parents[2] / "engine/remotion/public"
        def _sbox(k: dict[str, Any]) -> list[float]:
            wpx, hpx = k["w"] * 1080, 300.0
            src = pub / str(k.get("src") or "")
            if src.is_file() and not k.get("video"):
                wh = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(src)],
                                    capture_output=True, text=True).stdout.strip().split(",")
                if len(wh) == 2 and wh[0].isdigit() and int(wh[0]):
                    hpx = min(300.0, wpx * int(wh[1]) / int(wh[0]))
            wpx = min(wpx, hpx * (int(wh[0]) / int(wh[1])) if src.is_file() and not k.get("video") and len(wh) == 2 and wh[1].isdigit() and int(wh[1]) else wpx)
            return [k["x"], k["y"], wpx / 1080, hpx / 1920]
        st_f = [k for k in plan["stickers"] if not k.get("full")]
        def _hits(k: dict[str, Any]) -> bool:
            b = _sbox(k)
            # лицо на самой фотографии-наклейке (сток с людьми) лежит внутри её рамки и меньше её — это не героиня
            return any(0.15 < _overlap(f, b) and not (_overlap(f, b) > 0.85 and f[2] * f[3] < 0.6 * b[2] * b[3])
                       for f in _faces_at(faces, k["from"], k["to"]))
        on_f = [k["from"] for k in st_f if _hits(k)]
        rule = "Наклейка не закрывает лицо"
        detail = f"наклеек на лице: {len(on_f)} из {len(st_f)}"
        add("sticker_on_face", rule, 10, on_f, detail, max(1, len(st_f)))
        if on_f:
            style_broken.append({"rule": "её правка 15.11:sticker_on_face", "text": rule, "check": "sticker_on_face", "detail": detail, "seconds": [round(t, 2) for t in on_f[:12]]})
    # 16.11 (t-judge-exam): заголовок не на лице — её правка «Мужчины» 15.11 1:05.9 «заголовок и текст налазит на лицо».
    # Рамка заголовка serif — как в SerifTitle (EtotClip.tsx): left 80, right 130, top 294, строки по ширине ~0,5 кегля на знак.
    ti = (plan or {}).get("title") or {}
    if ti.get("text") and ti.get("style") == "serif":
        size = float(ti.get("size") or 104)
        lines = max(1, -(-len(str(ti["text"]).replace("*", "")) * size * 0.5 // 870))
        hpx = lines * size * 1.02 + (14 + 46 * max(0.8, size / 104) * 1.2 if ti.get("sub") else 0)
        tb = [80 / 1080, 294 / 1920, 870 / 1080, hpx / 1920]
        t_end = float(ti.get("to") or 2.8)
        on_t = [round(t0, 2) for t0 in np.arange(0, t_end, 0.5) if any(_overlap(f, tb) > 0.15 for f in _faces_at(faces, t0, t0 + 0.5))]
        rule = "Заголовок не закрывает лицо"
        detail = f"секунд заголовка на лице: {len(on_t) / 2:g} из {t_end:g}"
        add("title_on_face", rule, 10, on_t, detail, max(1, int(t_end * 2)))
        if on_t:
            style_broken.append({"rule": "её правка 15.11:title_on_face", "text": rule, "check": "title_on_face", "detail": detail, "seconds": on_t[:12]})
    # 16.11 (t-judge-exam): видео-вставка — на весь экран; её правка «Клуб» 15.11 «если это видео они должны быть на весь экран».
    if plan and plan.get("stickers"):
        vids = [k for k in plan["stickers"] if k.get("video")]
        small = [k["from"] for k in vids if not k.get("full") and k.get("w", 1) < 0.9 and not k.get("small_ok")]
        rule = "Видео-вставка на весь экран (фото — наклейкой)"
        detail = f"видео не во весь кадр: {len(small)} из {len(vids)}"
        add("video_small", rule, 8, small, detail, max(1, len(vids)))
        if small:
            style_broken.append({"rule": "её правка 15.11:video_small", "text": rule, "check": "video_small", "detail": detail, "seconds": [round(t, 2) for t in small[:12]]})
    if plan and base.is_file() and plan.get("capMode") in ("word", "phrase-small", "ultra"):  # 16.11: и Ультра — промах экзамена на «Дананге»
        low_c = caption_contrast(base, plan)
        rule = "Белая подпись читается: контраст с фоном ≥ 3:1 (затемнить низ или перенести подпись)"
        detail = f"секунд со светлым фоном под подписью: {len(low_c)}"
        add("caption_contrast", rule, 8, low_c, detail, max(1, int(dur)))
        if len(low_c) >= 3:  # одна-две секунды вспышки — замечание, три и больше — запрет
            style_broken.append({"rule": "её правка 15.11:caption_contrast", "text": rule, "check": "caption_contrast", "detail": detail, "seconds": low_c[:12]})
    for _channel_label, _channel_report in channel_checks:
        rule = f"Звук слышен в обоих ушах: {_channel_label}"
        add("channel_balance:" + _channel_label, rule, 10, [] if _channel_report["ok"] else [0.0], _channel_report["note"])
        if not _channel_report["ok"]:
            style_broken.append({"rule": "audio:channel_balance", "text": rule, "check": "channel_balance",
                                 "detail": _channel_report["note"], "seconds": []})
    if vgaps is not None:  # невырезанная пауза или щелчок на стыке — брак при любом балле (правило на все монтажи, 14.11)
        rule = f"На дорожке голоса нет тишины дольше {VOICE_GAP_S} с (паузы и щелчки петлички вырезаны впритык)"
        detail = "паузы: " + (", ".join(f"{t:g} с ({d:g} с)" for t, d in vgaps[:8]) or "нет")
        add("voice_gaps", rule, 8, [t for t, _ in vgaps], detail)
        if vgaps:
            style_broken.append({"rule": "паузы:voice_gaps", "text": rule, "check": "voice_gaps", "detail": detail,
                                 "seconds": [t for t, _ in vgaps[:12]]})
    if must and plan:
        def must_check(cid: str, rule: str, ok: bool, detail: str) -> None:
            add(cid, rule, 10, [] if ok else [0.0], detail)
            if not ok:
                style_broken.append({"rule": f"стиль:{cid}", "text": rule, "check": cid, "detail": detail, "seconds": []})
        if must.get("title"):
            title = (plan.get("title") or {}).get("text") or ""
            must_check("style_title", "Заголовок есть (состав стиля)", bool(title.strip()), f"заголовок: «{title}»" if title else "заголовка в плане нет")
        if must.get("inserts_per_10s"):
            have = len(plan.get("stickers") or []) + len(plan.get("inserts") or [])
            need = round(dur / 10 * must["inserts_per_10s"])
            must_check("style_density", f"Вставок не меньше 70 % от образца «{must.get('sample', '')}» (состав стиля)", have >= round(need * 0.7),
                       f"вставок {have}, по образцу на {dur:.0f} с нужно ~{need}")
        if must.get("music") is not None:
            has = bool(plan.get("music")) or plan.get("music_db") is not None
            must_check("style_music", "Музыка как в стиле: " + ("есть" if must["music"] else "нет"), has == bool(must["music"]), "музыка: " + ("есть" if has else "нет"))

    total = sum(c["weight"] for c in checks)
    score = round(100 * sum(c["earned"] for c in checks) / total) if total else 0
    res = {"video": str(video), "score": score, "verdict": "пользователю" if score >= 85 else "на правки",
           "checks": checks, "layers": lay, "numbers": rd["numbers"]}
    res = judge(res, rules) if rules is not None else res
    if style_broken:
        res["broken"] = res.get("broken", []) + style_broken
        res["verdict"] = "на правки"
    return res


def rule_max_words(rules: list[dict[str, Any]] | None) -> int | None:
    """Порог слов из правила text.words самого узкого слоя («не больше N слов»)."""
    rows = sorted((r for r in rules or [] if r.get("key") == "text.words"), key=lambda r: r["layer"])
    m = re.search(r"не больше (\d+) слов", rows[-1]["text"]) if rows else None
    return int(m.group(1)) if m else None


def judge(res: dict[str, Any], rules: list[dict[str, Any]]) -> dict[str, Any]:
    """Единый список правил (rules for): нарушен запрет — «на правки» при любом балле (rules-layers-v0.1, 11.11).
    Правила без кода не выдумываем: они уходят Критику («for_taste») или до монтажа («manual»)."""
    by_id = {c["id"]: c for c in res["checks"]}
    broken, unchecked, taste, manual = [], [], [], []
    for r in rules:
        ck = r["check"]
        if ck["kind"] == "auto":
            c = by_id.get(ck["script"])
            if c is None:
                unchecked.append(r["id"])  # проверка не запускалась (например, нет плана ролика)
                continue
            c.setdefault("rules", []).append(r["id"])
            if r["kind"] == "ban" and not c["ok"]:
                broken.append({"rule": r["id"], "text": r["text"], "check": c["id"], "detail": c["detail"], "seconds": c["seconds"]})
        elif ck["kind"] == "critic":
            taste.append({"rule": r["id"], "kind": r["kind"], "question": ck["question"]})
        else:
            manual.append({"rule": r["id"], "text": r["text"]})
    if broken:
        res["verdict"] = "на правки"
    res.update(rules_total=len(rules), broken=broken, unchecked=unchecked, for_taste=taste, manual=manual)
    return res


def report(res: dict[str, Any]) -> str:
    lines = [f"Проверяющий: {res['score']}/100 → {res['verdict']}"]
    if "broken" in res:
        lines.append(f"  правил в списке: {res.get('rules_total', 0)}; нарушено запретов: {len(res['broken'])}"
                     + (f"; не проверено кодом (нет данных): {', '.join(res['unchecked'])}" if res.get("unchecked") else ""))
        lines += [f"  ✗ ЗАПРЕТ {b['rule']}: {b['text']} — {b['detail']}" for b in res["broken"]]
    for c in res["checks"]:
        mark = "✓" if c["ok"] else "✗"
        sec = f" (с: {', '.join(map(str, c['seconds']))})" if c["seconds"] and not c["ok"] else ""
        lines.append(f"  {mark} {c['rule']}: {c['detail']}{sec}")
    if res.get("for_taste"):
        lines.append(f"  для Критика ({len(res['for_taste'])}): " + "; ".join(t["rule"] for t in res["for_taste"]))
    return "\n".join(lines)


def save(res: dict[str, Any], out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    # 16.11 (t-judge-exam): копия по времени — файл ролика и отчёт перезаписываются новой версией, а экзамену нужна та, что она смотрела
    from datetime import datetime
    hist = out.parent / "history"
    hist.mkdir(exist_ok=True)
    (hist / f"{out.stem}--{datetime.now().strftime('%Y%m%d-%H%M%S')}.json").write_text(json.dumps(res, ensure_ascii=False))


# 16.11 (t-judge-exam): экзамен судьи по её правкам. Правка «по форме» (лицо, контраст, размер вставки, паузы, рамка, дубли)
# считается пойманной, если в отчёте Проверяющего на ту версию, что она смотрела, сработала проверка этой формы.
EXAM_FORMS: list[tuple[str, tuple[str, ...], tuple[str, ...]]] = [
    ("лицо", ("на лицо", "налазит на лиц", "закрывает лиц", "на лице"), ("text_on_face", "title_on_face", "sticker_on_face")),
    ("контраст", ("затемн", "сливают", "контраст", "не видно текст", "не читается"), ("caption_contrast",)),
    ("видео мелко", ("на весь экран", "на вес экран", "очень мелк", "маленькие вставки"), ("video_small",)),
    ("паузы", ("пауз", "щелч", "тишин"), ("voice_gaps", "pauses")),
    ("рамка", ("рамк", "инст"), ("sticker_frame", "safe_zone")),
    ("дубль", ("дублир", "повторя"), ("repeats", "dup_text")),
]


def exam(events: list[dict[str, Any]]) -> dict[str, Any]:
    """Доля её правок по форме, которые Проверяющий назвал до неё. events — журнал Базы (все события)."""
    from datetime import datetime
    rendered = [e for e in events if e["type"] == "video.version_rendered" and (e.get("data") or {}).get("path")]
    rows = []
    for n in events:
        if n["type"] != "feedback.said" or n.get("actor") != "user" or not str(n.get("subject", "")).startswith("video:"):
            continue
        q = str((n.get("data") or {}).get("quote", "")).lower()
        forms = [(name, ids) for name, keys, ids in EXAM_FORMS if any(k in q for k in keys)]
        if not forms:
            continue
        before = [e for e in rendered if e["subject"] == n["subject"] and e["time"] <= n["time"]]
        rep, state = None, "нет черновика"
        if before:
            p = Path(before[-1]["data"]["path"])
            rp = p.parent / "critic" / f"{p.stem}.json"
            # копия из истории: последняя до её правки (с 16.11)
            tag = n["time"][:19].replace("-", "").replace(":", "").replace("T", "-")
            hs = sorted(h for h in (p.parent / "critic/history").glob(f"{p.stem}--*.json") if h.stem.split("--")[-1] <= tag)
            if hs:
                rp = hs[-1]
            if not rp.is_file():
                state = "нет отчёта"
            elif not hs and datetime.fromtimestamp(rp.stat().st_mtime).astimezone() > datetime.fromisoformat(n["time"]):
                state = "отчёт перезаписан новой версией"
            else:
                rep, state = json.loads(rp.read_text(encoding="utf-8")), ""
        for name, ids in forms:
            caught = None
            if rep:
                fired = {c["id"] for c in rep.get("checks", []) if not c.get("ok")} | {b.get("check") for b in rep.get("broken", [])}
                caught = bool(fired & set(ids))
            rows.append({"note": n["id"], "time": n["time"][:16], "video": n["subject"], "form": name, "caught": caught,
                         "why": state, "quote": q[:90]})
    judged = [r for r in rows if r["caught"] is not None]
    hit = sum(1 for r in judged if r["caught"])
    return {"rows": rows, "judged": len(judged), "caught": hit, "share": round(hit / len(judged), 2) if judged else None}

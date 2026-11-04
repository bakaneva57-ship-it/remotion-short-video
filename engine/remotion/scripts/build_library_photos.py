"""Фото из экспорта чата -> public/assets/library/фото-*/ + дописывает data/library.json.
Индексы взяты из раскадровок (порядок: дата, номер в чате). Дубли по картинке отбрасываются."""
from __future__ import annotations
import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))  # соседний paths.py и при запуске с -I
from paths import WORK  # noqa: E402
import json
from pathlib import Path
from PIL import Image

PHOTOS = Path("inbox/past/телега чат с монтажерами/photos")
OUT = Path("public/assets/library")
names = json.loads((WORK / "library" / "photolist.json").read_text(encoding="utf-8"))


def rng(*parts):
    out = []
    for p in parts:
        out += list(range(p[0], p[1] + 1)) if isinstance(p, tuple) else [p]
    return out


# категория: (индексы, теги, когда уместно, флаги)
CATS = {
    "фото-логотипы-нейронок": (rng(239, 240, 241, 324, (391, 400)), "логотип, нейронка, сервис, приложение",
        "когда называют сервис: Gemini, ChatGPT, Claude, Kling, Nano Banana, Veo, CapCut, NotebookLM", ""),
    "фото-деньги-оплаты": (rng(539, 540, 541, 174, 36, 43, 44, 54, 55, 41, 42, 52, 53),
        "деньги, оплата, чек, поступление, USDT, купюры", "когда называют сумму, цену, заработок, оплату", ""),
    "фото-просмотры-результаты": (rng(211, 686, 702, 378, 455, 322, 343),
        "просмотры, результат, охват, виральность", "когда речь о просмотрах (только просмотры, не лайки)", ""),
    "фото-соцсети-ленты": (rng(133, 671, 672, (687, 692), (703, 709), 735, 737),
        "лента, профиль, сетка рилс, чужие работы", "когда говорят про примеры работ, тренды, соцсети, конкурентов", ""),
    "фото-сообщения-клиенты": (rng((138, 149), 264, 265, 266, (443, 445), 517),
        "сообщения, клиенты, заказ, запрос, переписка", "когда речь о заказчиках, предложениях, спросе, «мне пишут»", "private"),
    "фото-отзывы-ученики": (rng((230, 235), (344, 349)),
        "отзыв, ученики, благодарность, результат", "когда говорят о результатах учеников, пользе, обучении", "private"),
    "фото-комментарии-критика": (rng((549, 559)),
        "комментарии, критика, хейт, нейрослоп", "когда речь о плохих ИИ-работах, критике, негативе", ""),
    "фото-ии-персонажи-3д": (rng((480, 491), (308, 313), (337, 340), (285, 290), (318, 320), 155),
        "3д-персонаж, мультяшный, глина, герой", "когда нужен мультяшный персонаж, герой сюжета, необычный образ", ""),
    "фото-ии-портреты": (rng((492, 499), (590, 604), (627, 632), (596, 599), 660, 661, 662),
        "ии-портрет, мужчина, эмоция, лицо", "про ИИ-модели, аватаров, консистентность лица", ""),
    "фото-ии-девушки-фотосессии": (rng((88, 95), (506, 509), (718, 725), 12, 10),
        "ии-фотосессия, девушка, мода, стиль", "про ИИ-фотосессии, моду, красивую картинку", ""),
    "фото-ии-кино-сцены": (rng((5, 8), (20, 28), 32, 33, 99, 100, (115, 128), (162, 169), 38, 39, 40, 48, 49, 50, 51,
        (295, 304), (425, 442), (606, 609), (500, 505), (510, 515), (729, 734)),
        "ии-кино, сцена, раскадровка, атмосфера", "про атмосферу, сюжет, раскадровки, стили, ИИ-сериалы", ""),
}


def ahash(img: Image.Image) -> int:
    g = img.convert("L").resize((8, 8))
    px = list(g.getdata())
    avg = sum(px) / 64
    return sum(1 << i for i, v in enumerate(px) if v > avg)


lib = json.loads(Path("data/library.json").read_text(encoding="utf-8"))
lib["items"] = [it for it in lib["items"] if it.get("type") != "image"]
total = 0
for cat, (idx, tags, when, flags) in CATS.items():
    folder = OUT / cat
    folder.mkdir(parents=True, exist_ok=True)
    seen: list[int] = []
    kept = 0
    for i in idx:
        if i >= len(names):
            continue
        src = PHOTOS / names[i]
        try:
            im = Image.open(src)
            im.load()
        except Exception:
            continue
        h = ahash(im)
        if any(bin(h ^ s).count("1") <= 3 for s in seen):
            continue
        seen.append(h)
        im = im.convert("RGB")
        im.thumbnail((1080, 1920))
        dst = folder / f"{i:03d}.jpg"
        im.save(dst, quality=88)
        lib["items"].append({
            "id": f"p{i}", "type": "image", "file": str(dst).replace("public/", ""), "category": cat,
            "name": f"{i:03d}", "tags": [t.strip() for t in tags.split(",")], "when": when,
            "size": f"{im.width}x{im.height}", "orientation": "вертикальное" if im.height > im.width else "горизонтальное",
            "flags": [f for f in flags.split(",") if f], "source": "my", "origin": f"чат {names[i]}",
        })
        kept += 1
    print(cat, kept)
    total += kept
Path("data/library.json").write_text(json.dumps(lib, ensure_ascii=False, indent=1), encoding="utf-8")
print("фото:", total)

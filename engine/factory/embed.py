"""Векторы Базы (производные, пересчитываются): текст — USER-bge-m3 (русский, ONNX INT8, CLS, 1024 числа),
картинки — SigLIP2 base 224 (ONNX, vision, 768 чисел). Хранение и поиск — sqlite-vec в .cache/vectors.sqlite.

Модели — в .cache/models/ (скачиваются заново: `tools/factory base embed --download`). Без PyTorch: onnxruntime.
Исследование выбора: knowledge/research/2026-11-04-base-downloader-critic.md §2; замер на M1 — knowledge/CHANGELOG.md (Б4).
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import struct
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np

from . import events as E
from .paths import BASE, CACHE

MODELS = CACHE / "models"
VEC_FILE = CACHE / "vectors.sqlite"
TEXT_DIR = MODELS / "user-bge-m3-int8"
IMG_DIR = MODELS / "siglip2-base-224"
IMG_MODEL = "onnx/vision_model.onnx"  # выбор по замеру Б4 (см. CHANGELOG)
TEXT_DIM, IMG_DIM = 1024, 768

# какие поля событий превращаются в текст для поиска по смыслу
TEXT_FIELDS = {
    "pattern.defined": ("name", "description"), "rule.proposed": ("text",), "error.found": ("symptom", "cause", "fix"),
    "feedback.said": ("quote",), "reaction.recorded": ("quote",), "decision.recorded": ("topic", "quote"),
    "style.created": ("name", "author"), "research.recorded": ("topic",), "critic.note": ("note",),
}


def download() -> None:
    from huggingface_hub import hf_hub_download
    for f in ("model_quantized.onnx", "tokenizer.json", "config.json"):
        hf_hub_download("skatzR/USER-BGE-M3-ONNX-INT8", f, local_dir=TEXT_DIR)
    for f in (IMG_MODEL, "preprocessor_config.json"):
        hf_hub_download("onnx-community/siglip2-base-patch16-224-ONNX", f, local_dir=IMG_DIR)


@lru_cache(maxsize=1)
def _text_model():
    import onnxruntime as ort
    from tokenizers import Tokenizer
    tok = Tokenizer.from_file(str(TEXT_DIR / "tokenizer.json"))
    tok.enable_truncation(512)
    tok.enable_padding()
    return tok, ort.InferenceSession(str(TEXT_DIR / "model_quantized.onnx"), providers=["CPUExecutionProvider"])


@lru_cache(maxsize=1)
def _img_model():
    import onnxruntime as ort
    return ort.InferenceSession(str(IMG_DIR / IMG_MODEL), providers=["CPUExecutionProvider"])


def _norm(x: np.ndarray) -> np.ndarray:
    return x / np.linalg.norm(x, axis=1, keepdims=True).clip(1e-9)


def embed_texts(texts: list[str], batch: int = 16) -> np.ndarray:
    tok, sess = _text_model()
    names = {i.name for i in sess.get_inputs()}
    out = []
    for i in range(0, len(texts), batch):
        enc = tok.encode_batch(texts[i:i + batch])
        feed = {"input_ids": np.array([e.ids for e in enc], np.int64),
                "attention_mask": np.array([e.attention_mask for e in enc], np.int64)}
        if "token_type_ids" in names:
            feed["token_type_ids"] = np.zeros_like(feed["input_ids"])
        hidden = sess.run(None, feed)[0]
        out.append(hidden[:, 0, :])  # CLS — как в 1_Pooling/config.json модели
    return _norm(np.concatenate(out)).astype(np.float32)


def _pixels(path: Path) -> np.ndarray:
    from PIL import Image
    with Image.open(path) as im:
        arr = np.asarray(im.convert("RGB").resize((224, 224), Image.BICUBIC), np.float32) / 255.0
    return ((arr - 0.5) / 0.5).transpose(2, 0, 1)


def embed_images(paths: list[Path], batch: int = 8) -> np.ndarray:
    sess = _img_model()
    out_names = [o.name for o in sess.get_outputs()]
    pick = "pooler_output" if "pooler_output" in out_names else out_names[-1]
    out = []
    for i in range(0, len(paths), batch):
        px = np.stack([_pixels(p) for p in paths[i:i + batch]])
        out.append(sess.run([pick], {sess.get_inputs()[0].name: px})[0])
    return _norm(np.concatenate(out)).astype(np.float32)


def _blob(v: np.ndarray) -> bytes:
    return struct.pack(f"{len(v)}f", *v.tolist())


@lru_cache(maxsize=1)
def _connect() -> sqlite3.Connection:
    """Одно подключение на процесс: sqlite-vec загружается один раз."""
    import sqlite_vec
    VEC_FILE.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(VEC_FILE)
    c.enable_load_extension(True)
    sqlite_vec.load(c)
    c.enable_load_extension(False)
    c.executescript(f"""
      CREATE TABLE IF NOT EXISTS items (rowid INTEGER PRIMARY KEY, kind TEXT, key TEXT UNIQUE, event TEXT, subject TEXT,
                                        label TEXT, hash TEXT);
      CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT);
      CREATE VIRTUAL TABLE IF NOT EXISTS vec_text USING vec0(embedding float[{TEXT_DIM}] distance_metric=cosine);
      CREATE VIRTUAL TABLE IF NOT EXISTS vec_image USING vec0(embedding float[{IMG_DIM}] distance_metric=cosine);
    """)
    return c


def _items() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Тексты и картинки живых (не исправленных) событий — один проход по журналу."""
    texts, images, seen = [], [], set()
    for ev in E.iter_live():
        d = ev["data"]
        fields = TEXT_FIELDS.get(ev["type"])
        if fields:
            text = " — ".join(str(d[f]) for f in fields if d.get(f))
            if text.strip():
                texts.append({"key": f"t:{ev['id']}", "event": ev["id"], "subject": ev["subject"], "label": text[:300],
                              "text": text})
        for p in [d.get("keyframe"), d.get("sheet"), *(d.get("sheets") or [])]:
            if p and p not in seen and (BASE / p).exists():
                seen.add(p)
                images.append({"key": f"i:{p}", "event": ev["id"], "subject": ev["subject"], "label": p, "path": BASE / p})
    return texts, images


def update(force: bool = False) -> dict[str, int]:
    """Досчитать векторы новых/изменённых записей (по хэшу). Если журнал не менялся с прошлого раза — ничего не делает."""
    c = _connect()
    sig = json.dumps(E.journal().signature())
    if not force and (row := c.execute("SELECT v FROM meta WHERE k='journal'").fetchone()) and row[0] == sig:
        return {"text": 0, "image": 0}
    have = {k: (rid, h) for rid, k, h in c.execute("SELECT rowid, key, hash FROM items")}
    texts, images = _items()
    live = {it["key"] for it in texts + images}
    for key, (rid, _) in have.items():  # исправленные события уходят из поиска (вектор — производный, база не трогается)
        if key not in live:
            c.execute(f"DELETE FROM {'vec_text' if key.startswith('t:') else 'vec_image'} WHERE rowid=?", (rid,))  # noqa: S608
            c.execute("DELETE FROM items WHERE rowid=?", (rid,))
    have = {k: v for k, v in have.items() if k in live}
    done = {"text": 0, "image": 0}
    for kind, items, table in (("text", texts, "vec_text"), ("image", images, "vec_image")):
        todo = []
        for it in items:
            it["hash"] = hashlib.sha1((it.get("text") or str(it["path"].stat().st_mtime)).encode()).hexdigest()[:16]
            if have.get(it["key"], (None, None))[1] != it["hash"]:
                todo.append(it)
        if not todo:
            continue
        vecs = embed_texts([t["text"] for t in todo]) if kind == "text" else embed_images([t["path"] for t in todo])
        for it, v in zip(todo, vecs):
            if it["key"] in have:
                rid = have[it["key"]][0]
                c.execute(f"DELETE FROM {table} WHERE rowid=?", (rid,))  # noqa: S608 — производный индекс, не база
                c.execute("UPDATE items SET hash=?, label=? WHERE rowid=?", (it["hash"], it["label"], rid))
            else:
                rid = c.execute("INSERT INTO items (kind, key, event, subject, label, hash) VALUES (?,?,?,?,?,?)",
                                (kind, it["key"], it["event"], it["subject"], it["label"], it["hash"])).lastrowid
            c.execute(f"INSERT INTO {table} (rowid, embedding) VALUES (?, ?)", (rid, _blob(v)))  # noqa: S608
        done[kind] = len(todo)
    c.execute("INSERT OR REPLACE INTO meta VALUES ('journal', ?)", (sig,))
    c.commit()
    return done


def _search(table: str, vec: np.ndarray, k: int) -> list[dict[str, Any]]:
    rows = _connect().execute(f"""SELECT i.subject, i.event, i.label, v.distance FROM {table} v JOIN items i ON i.rowid = v.rowid
                                  WHERE v.embedding MATCH ? AND k = ? ORDER BY v.distance""", (_blob(vec), k)).fetchall()  # noqa: S608
    return [{"subject": s, "event": e, "label": lab, "score": round(1 - d, 3)} for s, e, lab, d in rows]


def search_text(query: str, k: int = 10) -> list[dict[str, Any]]:
    return _search("vec_text", embed_texts([query])[0], k)


def search_image(path: Path, k: int = 10) -> list[dict[str, Any]]:
    return _search("vec_image", embed_images([Path(path)])[0], k)


def info() -> dict[str, Any]:
    c = _connect()
    return {"items": dict(c.execute("SELECT kind, count(*) FROM items GROUP BY kind").fetchall()),
            "models": {"text": TEXT_DIR.name, "image": f"{IMG_DIR.name}/{IMG_MODEL}"}}

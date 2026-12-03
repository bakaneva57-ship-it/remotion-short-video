#!/usr/bin/env python3
"""Build a private Mirror AI dataset from a Telegram HTML export using local Whisper."""
import argparse
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time
from urllib.parse import unquote, urlsplit

VOID = set("area base br col embed hr img input link meta param source track wbr".split())
MEDIA = {".ogg", ".opus", ".mp3", ".m4a", ".wav", ".aac", ".flac", ".mp4", ".mov", ".webm", ".mkv"}
DATALESS = 0x40000000


@dataclass
class Node:
    tag: str
    attrs: dict = field(default_factory=dict)
    content: list = field(default_factory=list)

    def has(self, name):
        return name in self.attrs.get("class", "").split()

    def walk(self):
        yield self
        for child in self.content:
            if isinstance(child, Node):
                yield from child.walk()

    def text(self):
        if self.tag == "br":
            return "\n"
        return "".join(x if isinstance(x, str) else x.text() for x in self.content)


class ExportParser(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.root = Node("root")
        self.stack = [self.root]
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.add(tag, attrs, tag not in VOID)

    def handle_startendtag(self, tag, attrs):
        self.add(tag, attrs, False)

    def add(self, tag, attrs, push):
        node = Node(tag, dict(attrs))
        self.stack[-1].content.append(node)
        if push:
            self.stack.append(node)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        self.stack[-1].content.append(data)


def classes(node, name):
    return next((x for x in node.walk() if x.has(name)), None)


def read_date(raw):
    return datetime.strptime(raw, "%d.%m.%Y %H:%M:%S UTC%z").isoformat()


def attachment(node):
    title_node = classes(node, "title")
    title = title_node.text().strip() if title_node else ""
    description = classes(node, "description")
    raw = node.attrs.get("href") or node.attrs.get("src")
    if not raw:
        raw = next((x.attrs.get("src") for x in node.walk() if x.tag in {"audio", "video", "source"} and x.attrs.get("src")), None)
    url = urlsplit(raw) if raw else None
    path = unquote(url.path) if url and not (url.scheme or url.netloc) else None
    recognized = title.casefold() in {"voice message", "video message", "audio file", "audio"}
    eligible = recognized or bool(path and Path(path).suffix.lower() in MEDIA)
    if title.casefold() == "video file" and not path:
        eligible = False
    status_node = classes(node, "status")
    return dict(type=title or ("Media" if eligible else "Attachment"), file=path, href=raw,
                size_or_duration=status_node.text().strip() if status_node else None,
                export_note=description.text().strip() if description else None, transcribe=eligible)


def read_export(root):
    posts = []
    for html in sorted(root.glob("messages*.html")):
        parsed = ExportParser(html.read_text(encoding="utf-8")).root
        for node in parsed.walk():
            message_id = node.attrs.get("id", "")
            if not node.has("message") or not re.fullmatch(r"message\d+", message_id):
                continue
            date = next(x.attrs["title"] for x in node.walk() if x.has("date") and x.attrs.get("title"))
            texts = [x.text().strip() for x in node.walk() if x.has("text")]
            media = [attachment(x) for x in node.walk() if x.has("media")]
            posts.append(dict(id=int(message_id[7:]), date=read_date(date), telegram_date=date,
                              source_html=html.name, source_anchor=message_id,
                              text="\n\n".join(texts), attachments=media,
                              links=[x.attrs["href"] for x in node.walk() if x.tag == "a" and x.attrs.get("href")]))
    ids = [m["id"] for m in posts]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("HTML does not contain a single set of unique publication IDs")
    return sorted(posts, key=lambda m: (datetime.fromisoformat(m["date"]), m["id"]))


def atomic(path, text):
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, encoding="utf-8", delete=False) as temp:
        temp.write(text)
        temp.flush()
        os.fsync(temp.fileno())
    os.replace(temp.name, path)


def save_json(path, value):
    atomic(path, json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def probe(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type:format=duration", "-of", "json", str(path)],
        capture_output=True, check=True, timeout=30,
    )
    media = json.loads(result.stdout)
    if not any(x["codec_type"] == "audio" for x in media["streams"]):
        raise ValueError("Файл не содержит звуковой дорожки")
    return float(media["format"]["duration"])


def speech(path, model):
    from mlx_whisper import transcribe

    duration = probe(path)
    started = time.monotonic()
    align_words = duration < 1500
    result = transcribe(str(path), path_or_hf_repo=str(model), language="ru", task="transcribe",
                        verbose=None, word_timestamps=align_words)
    segments = []
    for segment in result["segments"]:
        flags = []
        if segment["avg_logprob"] < -1.0:
            flags.append("низкая уверенность модели")
        if segment["compression_ratio"] > 2.4:
            flags.append("подозрительные повторы")
        if segment["no_speech_prob"] >= 0.6:
            flags.append("возможный шум или тишина")
        if any(word["probability"] < 0.35 for word in segment.get("words", [])):
            flags.append("есть слова с низкой уверенностью")
        segments.append({**segment, "flags": flags})
    return dict(duration_seconds=duration, processing_seconds=round(time.monotonic() - started, 2),
                language="ru", word_timestamps=align_words, text=result["text"], segments=segments)


def timestamp(seconds):
    millis = round(seconds * 1000)
    minutes, ms = divmod(millis, 60000)
    hours, minutes = divmod(minutes, 60)
    seconds, ms = divmod(ms, 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}.{ms:03d}"


def publish(out, posts, orphans):
    for post in posts:
        for entry in post["attachments"]:
            for segment in entry.get("transcription", {}).get("segments", []):
                marker = "модель вернула пустой сегмент"
                if not segment["text"].strip() and marker not in segment["flags"]:
                    segment["flags"].append(marker)
    save_json(out / "mirror_dataset.json", dict(schema_version=1, model="Whisper large-v3-turbo (MLX)",
              language="ru", archive=posts, unlinked_media=orphans))
    diary = ["# Дневник Mirror AI", ""]
    report = ["# Отчёт транскрибации", "", f"Публикаций: **{len(posts)}**.", ""]
    counts = Counter()
    flags = 0
    segments = 0
    recorded = 0
    elapsed = 0
    issues = []
    other_missing = []
    month = ""
    for post in posts:
        if post["date"][:7] != month:
            month = post["date"][:7]
            diary.extend([f"## {month}", ""])
        diary.extend([f"### {post['date']} · сообщение {post['id']}", "", post["text"], ""])
        for entry in post["attachments"]:
            kind, file = entry["type"], entry["file"]
            if not entry["transcribe"]:
                diary.extend([f"*Вложение: {kind} — {file or entry['export_note'] or 'без файла'}*", ""])
                if not file and entry["export_note"]:
                    counts[f"{kind} / прочие исключённые вложения"] += 1
                    other_missing.append(f"- Сообщение {post['id']} · {kind} · {entry['export_note']}")
                continue
            status = entry["status"]
            counts[f"{kind} / {status}"] += 1
            diary.extend([f"**{kind} · {file or 'файл не включён в экспорт'}**", ""])
            if status != "готово":
                note = entry.get("error") or entry.get("export_note") or status
                issues.append(f"- Сообщение {post['id']} · {post['date']} · {kind} · {file or 'нет ссылки'} — {note}")
                diary.extend([f"*{note}*", ""])
                continue
            transcription = entry["transcription"]
            recorded += transcription["duration_seconds"]
            elapsed += transcription["processing_seconds"]
            segments += len(transcription["segments"])
            if not transcription["segments"]:
                issues.append(f"- Сообщение {post['id']} · {file} — речь не распознана, нужна проверка на слух.")
                diary.extend(["*[Речь не распознана]*", ""])
            end = 0.0
            for segment in transcription["segments"]:
                if segment["start"] - end >= 15:
                    diary.extend([f"[{timestamp(end)}–{timestamp(segment['start'])}] [Нет распознанного текста: тишина, шум или пропуск, нужна сверка]", ""])
                end = max(end, segment["end"])
                marks = segment["flags"]
                flags += bool(marks)
                note = f" [проверить на слух: {', '.join(marks)}]" if marks else ""
                diary.extend([f"[{timestamp(segment['start'])}–{timestamp(segment['end'])}]{note} {segment['text'].strip()}", ""])
            if end and transcription["duration_seconds"] - end >= 15:
                diary.extend([f"[{timestamp(end)}–{timestamp(transcription['duration_seconds'])}] [Нет распознанного текста: тишина, шум или пропуск, нужна сверка]", ""])
    report += [f"- {key}: {count}" for key, count in sorted(counts.items())]
    report += [f"- Распознано медиа: {timestamp(recorded)}; время двигателя: {timestamp(elapsed)}.",
               f"- Сегментов: {segments}, из них помечены для сверки на слух: {flags}.",
               f"- Медиафайлов без привязки к публикации: {len(orphans)}.", "",
               "Метки уверенности автоматические. Они выделяют места для сверки и могут пропускать ошибки. "
               "Текст модели сохранён без литературной правки. Границы сегментов и доступные пословные вероятности — в JSON. "
               "Для длинной записи, на которой замедлилось выравнивание, сохранены таймкоды сегментов.", "",
               "## Ошибки, пропуски и прерванные записи", "", *issues,
               *[f"- Нет привязки к публикации: {name}" for name in orphans], "",
               "## Прочие отсутствующие вложения", "", *other_missing, ""]
    atomic(out / "mirror_diary.md", "\n".join(diary))
    atomic(out / "transcription_report.md", "\n".join(report))


def checkpoint_path(folder, root, post, index, filename, size, model):
    identity = (str(root), post["id"], post["date"], index, filename, size, str(model.resolve()), "v2")
    key = sha256(json.dumps(identity, ensure_ascii=False).encode()).hexdigest()
    return folder / f"{post['id']}-{key[:20]}.json"


def run(args):
    root = args.archive.resolve()
    out = args.output.resolve()
    out.mkdir(mode=0o700, parents=True, exist_ok=True)
    checkpoints = out / "progress"
    checkpoints.mkdir(mode=0o700, exist_ok=True)
    posts = read_export(root)
    queue = []
    linked = set()
    for post in posts:
        for i, entry in enumerate(post["attachments"]):
            relative = entry["file"]
            path = (root / relative).resolve() if relative else None
            if path is not None and path.is_relative_to(root):
                linked.add(path)
            if not entry["transcribe"]:
                continue
            if path is None or not path.is_relative_to(root) or not path.is_file():
                entry["status"] = "файл отсутствует"
                continue
            stat = path.stat()
            entry.update(status="в очереди", filename=path.name)
            if getattr(stat, "st_flags", 0) & DATALESS:
                entry.update(status="ожидает загрузки iCloud")
            checkpoint = checkpoint_path(checkpoints, root, post, i, relative, stat.st_size, args.model)
            if checkpoint.exists():
                entry.update(status="готово", transcription=json.loads(checkpoint.read_text()))
            else:
                queue.append((post["id"], entry, path, checkpoint))

    orphans = sorted(str(p.relative_to(root)) for p in root.rglob("*")
                     if p.is_file() and p.suffix.lower() in MEDIA and p.resolve() not in linked)
    publish(out, posts, orphans)
    print(f"Публикаций: {len(posts)}. Файлов в очереди: {len(queue)}.", flush=True)
    if args.inventory:
        return
    queue.sort(key=lambda item: item[1]["status"] == "ожидает загрузки iCloud")
    for i, (message_id, entry, path, checkpoint) in enumerate(queue, 1):
        try:
            staged = args.media_cache / path.name if args.media_cache else None
            if staged and staged.is_file() and staged.stat().st_size == path.stat().st_size:
                path_for_audio = staged
            else:
                path_for_audio = path
            result = speech(path_for_audio, args.model.resolve())
            save_json(checkpoint, result)
            entry.update(status="готово", transcription=result)
            print(f"{i}/{len(queue)} · ID {message_id} · {result['duration_seconds']:.0f} с аудио за {result['processing_seconds']:.1f} с", flush=True)
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            if getattr(path.stat(), "st_flags", 0) & DATALESS:
                entry.update(status="ожидает загрузки iCloud", error="macOS ещё не загрузила файл из iCloud")
            else:
                entry.update(status="ошибка", error=str(exc))
            print(f"{i}/{len(queue)} · ID {message_id} · ошибка: {type(exc).__name__}", flush=True)
        publish(out, posts, orphans)


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--inventory", action="store_true")
    parser.add_argument("--media-cache", type=Path, help="Private local copies of archival media, if already staged")
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(args.archive.resolve()):
        parser.error("Каталог результатов должен находиться вне исходного архива")
    if not args.inventory and not (args.model / "weights.safetensors").is_file():
        parser.error("Укажите каталог локальной модели MLX, содержащий weights.safetensors")
    run(args)


if __name__ == "__main__":
    main()

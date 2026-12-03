#!/usr/bin/env python3
"""Собирает JSON-сводку из публичных веб-превью Telegram."""
import argparse
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from statistics import median
import sys
from tempfile import NamedTemporaryFile
from time import sleep
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from factory.paths import KNOWLEDGE

DIGEST_DIR = KNOWLEDGE / "tg-digest"
USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64; rv:144.0) Gecko/20100101 Firefox/144.0"
BASELINE_POSTS = 20
VOID_TAGS = set("area base br col embed hr img input link meta param source track wbr".split())
VIEW_SCALE = {"": 1, "K": 1000, "M": 1000000, "B": 1000000000}


def parse_views(label):
    label = "".join(label.upper().split()).replace("−", "-")
    if re.fullmatch(r"\d{1,3}(,\d{3})+", label):
        return int(label.replace(",", ""))
    match = re.fullmatch(r"(\d+(?:[.,]\d+)?)([KMB]?)", label)
    if not match:
        return None
    value, suffix = match.groups()
    if not suffix:
        return int(value) if value.isdigit() else None
    return round(float(value.replace(",", ".")) * VIEW_SCALE[suffix])


class TelegramParser(HTMLParser):
    def __init__(self, channel):
        super().__init__()
        self.channel = channel
        self.posts = {}
        self.post = None
        self.div_depth = 0
        self.capture = None
        self.tags = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = set(attrs.get("class", "").split())
        if self.post is None:
            match = re.fullmatch(r"([\w]+)/([0-9]+)", attrs.get("data-post", ""))
            if tag == "div" and "tgme_widget_message" in classes and match:
                channel, post_id = match.groups()
                if channel.lower() == self.channel:
                    self.post = {
                        "id": int(post_id),
                        "link": f"https://t.me/{channel}/{post_id}",
                        "date": None,
                        "text": [],
                        "views": [],
                    }
                    self.div_depth = 1
            return

        if tag == "div":
            self.div_depth += 1
        if tag == "time" and self.post["date"] is None:
            try:
                date = datetime.fromisoformat(attrs.get("datetime", "").replace("Z", "+00:00"))
                if date.tzinfo is not None:
                    self.post["date"] = date
            except ValueError:
                pass
        if self.capture is not None:
            if tag == "br":
                self.post[self.capture].append("\n")
            if tag not in VOID_TAGS:
                self.tags.append(tag)
        elif "tgme_widget_message_text" in classes:
            self.capture, self.tags = "text", [tag]
        elif "tgme_widget_message_views" in classes:
            self.capture, self.tags = "views", [tag]

    def handle_endtag(self, tag):
        if self.post is None:
            return
        if self.capture is not None and self.tags[-1] == tag:
            self.tags.pop()
            if not self.tags:
                self.capture = None
        if tag == "div":
            self.div_depth -= 1
            if self.div_depth == 0:
                post = self.post
                if post["date"] is not None:
                    post["text"] = "".join(post["text"]).strip()
                    post["views"] = parse_views("".join(post["views"]))
                    self.posts[post["id"]] = post
                self.post = self.capture = None
                self.tags = []

    def handle_data(self, data):
        if self.capture is not None:
            self.post[self.capture].append(data)


def username(value):
    value = value.removeprefix("@")
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{3,31}", value):
        raise ValueError(f"Некорректный username: {value!r}")
    return value.lower()


def read_channels(path):
    channels = {}
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        value = line.split("#", 1)[0].strip()
        if value:
            try:
                channels[username(value)] = None
            except ValueError as error:
                raise ValueError(f"{path}:{number}: {error}") from error
    return list(channels)


def fetch_page(channel, before=None):
    url = f"https://t.me/s/{channel}"
    if before is not None:
        url += f"?before={before}"
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=20) as response:
        html = response.read().decode(response.headers.get_content_charset() or "utf-8")
    parser = TelegramParser(channel)
    parser.feed(html)
    parser.close()
    return parser.posts


def fetch_posts(channel, minimum, since=None):
    posts = {}
    before = None
    while True:
        page = fetch_page(channel, before)
        if before is not None:
            page = {post_id: post for post_id, post in page.items() if post_id < before}
        if not page:
            if before is None:
                raise ValueError("В веб-превью нет постов с датой. Проверьте публичность канала.")
            break
        posts.update(page)
        if len(posts) >= minimum and (
            since is None or min(post["date"] for post in page.values()) < since
        ):
            break
        before = min(page)
        if before <= 1:
            break
        sleep(2)
    return sorted(posts.values(), key=lambda post: (post["date"], post["id"]), reverse=True)


def serialize(post):
    return {**post, "date": post["date"].isoformat()}


def summarize(channel, now):
    since = now - timedelta(hours=48)
    posts = fetch_posts(channel, BASELINE_POSTS, since)
    baseline = posts[:BASELINE_POSTS]
    views = [post["views"] for post in baseline if post["views"] is not None]
    typical = median(views) if views else None
    recent = []
    for post in posts:
        if since <= post["date"] <= now:
            count = post["views"]
            above = None if typical is None or count is None else count > 1.5 * typical
            recent.append({**serialize(post), "above_norm": above})
    return {
        "channel": channel,
        "median_views": typical,
        "baseline_posts": len(baseline),
        "baseline_posts_with_views": len(views),
        "posts": recent,
    }


def run_digest(channels):
    now = datetime.now(timezone.utc)
    results = []
    errors = {}
    for index, channel in enumerate(channels):
        if index:
            sleep(2)
        try:
            results.append(summarize(channel, now))
        except (OSError, ValueError) as error:
            errors[channel] = str(error)
            print(f"@{channel}: {error}", file=sys.stderr)
    if not results:
        return 1

    raw_dir = DIGEST_DIR / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    path = raw_dir / f"{now.astimezone().date()}.json"
    digest = {"generated_at": now.isoformat(), "window_hours": 48, "channels": results, "errors": errors}
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=raw_dir, delete=False) as temporary:
        json.dump(digest, temporary, ensure_ascii=False, indent=2)
        temporary.write("\n")
    Path(temporary.name).replace(path)
    print(path)
    return int(bool(errors))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channels", type=Path, default=DIGEST_DIR / "channels.txt")
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("test", help="Печатает до трёх последних постов канала").add_argument("channel")
    args = parser.parse_args()
    try:
        if args.command == "test":
            for post in fetch_posts(username(args.channel), 3)[:3]:
                print(json.dumps(serialize(post), ensure_ascii=False))
            return 0
        channels = read_channels(args.channels)
        if not channels:
            raise ValueError(f"Добавьте хотя бы один username в {args.channels}")
        return run_digest(channels)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

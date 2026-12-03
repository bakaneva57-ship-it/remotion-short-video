"""Регрессии HTTP API Студии. Работают под pytest и unittest без запуска сервера."""
import asyncio
import json
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from factory import api, carousel_stats, events, insta, work
from factory.storage import file_lock, replacement

import codex_queue


async def request(method, path, payload=None):
    """Один ASGI-запрос без сети и обработчиков запуска Студии."""
    body = json.dumps(payload).encode() if payload is not None else b""
    messages = []

    async def receive():
        return {"type": "http.request", "body": body, "more_body": False}

    async def send(message):
        messages.append(message)

    await api.app(
        {"type": "http", "method": method, "path": path, "root_path": "", "query_string": b"",
         "headers": [(b"content-type", b"application/json")], "scheme": "http", "http_version": "1.1",
         "server": ("test", 80)},
        receive, send,
    )
    return messages[0]["status"], json.loads(messages[-1]["body"])


class StudioPersistence(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for module, key, value in (
            (api, "PLAN_FILE", self.root / "plan.json"),
            (api, "PICK_FILE", self.root / "photo-pick.json"),
            (api, "TG_FILE", self.root / "posts.json"),
            (api, "RESEARCH_DIR", self.root),
            (events, "EVENTS_DIR", self.root / "events"),
            (events, "_J", events._Journal()),
            (events, "_LIVE", {}),
        ):
            mock = patch.object(module, key, value)
            mock.start()
            self.addCleanup(mock.stop)

    def call(self, method, path, payload=None, *, status=200):
        actual, response = asyncio.run(request(method, path, payload))
        self.assertEqual(actual, status, response)
        return response

    def many(self, callback, count=20):
        with ThreadPoolExecutor(max_workers=8) as pool:
            return list(pool.map(callback, range(count)))

    def test_plan_parallel_writers_and_legacy_reader(self):
        api.PLAN_FILE.write_text(json.dumps({"tasks": [{"id": "t-test", "title": "Проверка", "status": "todo"}]}))
        self.assertEqual(self.call("GET", "/api/plan")["tasks"][0]["status"], "queue")

        def write(n):
            if n == 0:
                return self.call("POST", "/api/plan/task/t-test", {"status": "done", "closed_where": "Сборка прошла"})
            if n == 1:
                return self.call("POST", "/api/plan/task/t-test/board", {"board": "idea"})
            return self.call("POST", "/api/plan/week", {"kind": "you", "key": str(n), "value": n})

        self.many(write)
        plan = self.call("GET", "/api/plan")
        self.assertEqual(set(plan["week"]["marks"]), {str(n) for n in range(2, 20)})
        self.assertEqual(plan["tasks"][0]["status"], "done")
        self.assertEqual(plan["tasks"][0]["board"], "idea")
        self.assertIn("done_at", plan["tasks"][0])
        self.assertEqual(plan["tasks"][0]["closed_where"], "Сборка прошла")
        self.assertTrue(any("Сборка прошла" in e["data"]["quote"] for e in events.find("decision.recorded")))

    def test_parallel_photo_marks_and_rejection(self):
        with patch.object(api, "_pick_candidates", return_value=[]):
            self.many(lambda n: self.call("POST", "/api/photo-pick", {"file": f"{n}.jpg", "mark": "picked"}))
            self.call("POST", "/api/photo-pick", {"file": "0.jpg", "mark": "rejected"})
            self.call("POST", "/api/photo-pick", {"file": "1.jpg", "mark": "bad"}, status=400)
            saved = self.call("GET", "/api/photo-pick")
        self.assertEqual(set(saved["picked"]), {f"{n}.jpg" for n in range(1, 20)})
        self.assertEqual(saved["rejected"], ["0.jpg"])
        self.assertEqual(len(events.find("decision.recorded")), 21)

    def test_bad_photo_json_is_not_overwritten(self):
        api.PICK_FILE.write_text("{")
        self.call("POST", "/api/photo-pick", {"file": "a.jpg", "mark": "picked"}, status=503)
        self.assertEqual(api.PICK_FILE.read_text(), "{")

    def test_posts_preserve_text_and_status(self):
        api.TG_FILE.write_text(json.dumps({"posts": [{"id": str(n), "text": "before", "status": "draft"} for n in range(10)]}))

        def change(n):
            data = {"status": "approved"} if n % 2 else {"text": "Её текст"}
            return self.call("POST", f"/api/telegram/post/{n // 2}", data)

        self.many(change)
        self.call("POST", "/api/telegram/post/0", {"status": "bad"}, status=400)
        self.assertTrue(all(p["text"] == "Её текст" and p["status"] == "approved"
                            for p in self.call("GET", "/api/telegram")["posts"]))
        self.assertEqual(len(events.find("decision.recorded")), 10)
        edits = events.find("feedback.said")
        self.assertEqual(len(edits), 10)
        self.assertTrue(all(e["data"]["after"] == "Её текст" for e in edits))

    def test_research_notes_remain_readable_during_parallel_appends(self):
        (self.root / "test.md").write_text("# Исследование\n")
        path = "/api/research/notes/test.md"

        def append(n):
            response = self.call("POST", path, {"text": f" Вопрос {n} "})
            self.assertTrue(any(note["id"] == response["event"] for note in self.call("GET", path)))

        self.many(append)
        self.assertEqual({note["text"] for note in self.call("GET", path)}, {f"Вопрос {n}" for n in range(20)})
        self.call("POST", path, {"text": " "}, status=400)
        self.call("GET", "/api/research/notes/missing.md", status=404)

    def test_carousel_notes_skip_expensive_listing_and_use_base_schema(self):
        path = "/api/carousels/demo/07-example/notes"
        folder = self.root / "demo/carousels/07-example/png"
        with patch.object(api, "_carousel_dirs", return_value=[folder]), patch.object(
            api, "carousels", side_effect=AssertionError("note must not build the carousel list")
        ):
            saved = self.many(lambda n: self.call("POST", path, {"text": f" Правка {n} "}))
            self.call("POST", path, {"text": ""}, status=400)
            self.call("POST", "/api/carousels/demo/missing/notes", {"text": "Правка"}, status=404)
        notes = events.find("feedback.said", "video:demo/carousel-07")
        self.assertEqual({n["id"] for n in notes}, {n["event"] for n in saved})
        self.assertEqual({n["data"]["quote"] for n in notes}, {f"Правка {n}" for n in range(20)})

    def test_answer_creates_one_valid_work_order(self):
        with patch.object(api, "_unsent", return_value=["answer"]):
            self.many(lambda n: api._to_work("video:test", "answer"))
        orders = work.requests()
        self.assertEqual(len(orders), 1)
        self.assertEqual(orders[0]["event"]["data"]["kind"], "rework")

    def test_flow_cache_refreshes_when_events_change(self):
        self.addCleanup(api._flow_rows.cache_clear)
        api._flow_rows.cache_clear()
        self.assertEqual(self.call("GET", "/api/flow")["total"], 0)
        events.emit("video.version_rendered", "video:test", {"version": "v1", "path": "test.mp4",
                    "kind": "draft", "plan_path": ""}, actor="user")
        self.assertEqual(self.call("GET", "/api/flow")["total"], 1)

    def test_plan_answer_is_saved_in_plan_and_base(self):
        api.PLAN_FILE.write_text(json.dumps({"tasks": [{"id": "t-answer", "title": "Задача", "status": "wait"}]}))
        self.call("POST", "/api/plan/task/t-answer/answer", {"text": "Её ответ"})
        task = self.call("GET", "/api/plan")["tasks"][0]
        self.assertEqual(task["status"], "queue")
        self.assertEqual(task["answers"][0]["text"], "Её ответ")
        self.assertEqual(events.find("feedback.said")[0]["data"]["task"], "t-answer")

    def test_waiting_counts_and_linked_executor(self):
        from factory import autopilot

        api.PLAN_FILE.write_text(json.dumps({"tasks": [
            {"id": "t-wait", "title": "Выбор", "status": "ждёт тебя", "ask": "Какой вариант?"},
            {"id": "t-work", "title": "Уже делаю", "status": "work"},
        ]}))
        findings = self.root / "findings.json"
        items = [{"id": "f1", "title": "Исследование", "date": "2026-11-20", "ask": "Продолжить?"}]
        findings.write_text(json.dumps({"items": items}))
        subject = "video:dadaria-reels/example"
        q = events.emit("question.asked", subject, {"text": "Какой кадр?"}, actor="claude")
        with patch.object(api, "KNOWLEDGE", self.root), patch.object(autopilot, "for_you", return_value=[
            {"kind": "watch"}, {"kind": "place"},
        ]), patch.object(autopilot, "SEEN", self.root / "seen.json"), patch.object(api, "carousels", return_value=[]), patch.object(api, "_rows", return_value=[]):
            first = self.call("GET", "/api/me")
            self.assertEqual(first["waiting"], 3)
            self.assertEqual({t["kind"] for t in first["tasks"]}, {"watch", "answer", "finding", "plan"})
            self.call("POST", "/api/findings/f1/answer", {"text": "Да"})
            reply = events.find("feedback.said")[-1]
            req = work.request("project:dadaria-reels", "auto", [reply["id"]])
            work.update(req["id"], "plan", actor="script:codex")
            saved = self.call("GET", "/api/findings")["items"][0]
            self.assertFalse(saved["waiting_for_answer"])
            self.assertEqual(saved["reply_status"], {"state": "plan", "owner": "Codex"})
            items[0]["ask"] = "С какого шага?"
            findings.write_text(json.dumps({"items": items}))
            self.assertTrue(self.call("GET", "/api/findings")["items"][0]["waiting_for_answer"])
            events.emit("question.answered", subject, {"question": q["id"], "text": "Второй"}, actor="user")
            self.assertEqual(self.call("GET", "/api/me")["waiting"], 2)

    def test_upload_commit_rejects_conflicting_recipe(self):
        incoming = self.root / "incoming.part"
        incoming.write_bytes(b"new")
        dst = self.root / "video.mp4"
        dst.write_bytes(b"old")
        context = self.root / "recipe-context.json"
        context.write_text('{"id":"first"}')
        with self.assertRaises(api.HTTPException) as caught:
            api._commit_upload(incoming, dst, context, {"id": "second"})
        self.assertEqual(caught.exception.status_code, 409)
        self.assertEqual(dst.read_bytes(), b"old")
        api._commit_upload(incoming, dst, context, {"id": "first"})
        self.assertEqual(dst.read_bytes(), b"new")

    def test_queue_worker_checks_lock_and_preserves_log(self):
        jobs = self.root / "knowledge/queue"
        jobs.mkdir(parents=True)
        origin = self.root / "source.md"
        origin.write_text("Работа")
        logs = self.root / "logs"
        guard = self.root / "cache"
        guard.mkdir()
        with patch.multiple(codex_queue, ROOT=self.root, QUEUE=jobs, LOGS=logs, LOCK=guard / "old.lock"):
            paths = self.many(lambda n: codex_queue.add(f"job {n}", str(origin)))
            self.assertEqual(len({path.name.split("-")[0] for path in paths}), 20)
            with file_lock(guard / "codex-run"), patch.object(codex_queue, "_run") as run:
                codex_queue.run(False)
                run.assert_not_called()
            first = sorted(paths)[0]
            logs.mkdir()
            log = logs / f"queue-{first.stem}.log"
            log.write_text("первый запуск")
            with patch.object(codex_queue, "_codex", return_value=str(self.root / "missing")), patch.object(codex_queue, "_event"):
                self.assertEqual(codex_queue.run(False), 0)
            meta = dict(codex_queue.items())[first]
            self.assertEqual(meta["status"], "failed")
            self.assertEqual(meta["exit"], "127")
            self.assertIn("первый запуск", log.read_text())

    def test_carousel_stats_parallel_measurement_preserves_rows(self):
        carousel_stats._write(self.root, {"account": "dadaria_ai", "media_id": "123", "permalink": "link",
                                           "posted": "2026-11-20T01:00:00+0000", "measures": []})

        def insights(media_id):
            self.assertEqual(insta.ACCOUNT_OVERRIDE.get(), "dadaria_ai")
            return {"views": 1}

        with patch.object(insta, "insights", side_effect=insights):
            self.many(lambda n: carousel_stats.measure(self.root, label=str(n)))
            self.many(lambda n: carousel_stats.measure(self.root, day=1))
        measures = carousel_stats.read(self.root)["measures"]
        self.assertEqual(len(measures), 21)
        self.assertEqual({m["label"] for m in measures if m["day"] is None}, {str(n) for n in range(20)})

    def test_spa_reports_missing_build_and_unknown_api(self):
        if not hasattr(api, "spa"):
            self.skipTest("SPA route is only registered when dist exists at import")
        with patch.object(api, "DIST", self.root):
            self.call("GET", "/plan", status=503)
            self.call("GET", "/api/unknown", status=404)

    def test_failed_replacement_preserves_existing_file(self):
        file = self.root / "state"
        file.write_text("old")
        with self.assertRaises(RuntimeError):
            with replacement(file) as tmp:
                tmp.write_text("partial")
                self.assertEqual(file.read_text(), "old")
                raise RuntimeError("interrupted")
        self.assertEqual(file.read_text(), "old")


if __name__ == "__main__":
    unittest.main()

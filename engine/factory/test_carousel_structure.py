"""Студийный выбор и проверка доказательств без браузера, PNG и запуска рецензента."""
import json
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from . import api, carousel_critic as critic, events


class StudioStructureTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        items = [{"id": f"card-{i}", "page": "carousels", "section": "questions"} for i in range(20)]
        items += [{"id": "approved", "page": "carousels", "section": "mine", "approved": "order"},
                  {"id": "reference", "page": "carousels", "section": "refs"}]
        (self.root / "findings.json").write_text(json.dumps({"items": items}))
        self.enterContext(patch.object(api, "KNOWLEDGE", self.root))
        self.enterContext(patch.object(events, "EVENTS_DIR", self.root / "events"))
        self.enterContext(patch.object(events, "_J", events._Journal()))
        self.client = TestClient(api.app)
        self.addCleanup(self.client.close)

    def choose(self, card, structure):
        return self.client.post(f"/api/findings/{card}/structure", json={"structure": structure})

    def test_twenty_parallel_choices_persist_in_briefs_and_base(self):
        structures = ("story", "mistake", "myth")

        def choose(i):
            return self.choose(f"card-{i}", structures[i % len(structures)]).status_code

        with ThreadPoolExecutor(max_workers=20) as pool:
            self.assertEqual(list(pool.map(choose, range(20))), [200] * 20)
        logged = {e["data"]["card"]: e for e in events.find("decision.recorded")}
        self.assertEqual(len(logged), 20)
        items = self.client.get("/api/findings").json()["items"]
        for i, item in enumerate(items[:20]):
            fid = item["id"]
            expected = structures[i % len(structures)]
            self.assertEqual(item["structure"], expected)
            brief = json.loads((self.root / "carousel-briefs" / fid / "review-brief.json").read_text())
            self.assertEqual(brief["structure"], expected)
            self.assertEqual(brief["structure_event"], logged[fid]["id"])
            self.assertEqual(logged[fid]["actor"], "user")
            self.assertTrue(logged[fid]["data"]["quote"])

    def test_change_and_retry_preserve_fields_without_duplicate_events(self):
        path = api._carousel_finding_brief("card-0")
        path.parent.mkdir(parents=True)
        path.write_text('{"items":[{"id":"hook"}]}')
        self.assertEqual(self.choose("card-0", "story").status_code, 200)
        with patch.object(api, "atomic_text", side_effect=OSError("write failed")), TestClient(
            api.app, raise_server_exceptions=False
        ) as client:
            self.assertEqual(client.post("/api/findings/card-0/structure", json={"structure": "myth"}).status_code, 500)
        self.assertEqual(self.choose("card-0", "myth").status_code, 200)
        self.assertEqual(self.choose("card-0", "myth").status_code, 200)
        brief = json.loads(path.read_text())
        self.assertEqual(brief["items"], [{"id": "hook"}])
        self.assertEqual(brief["structure"], "myth")
        self.assertEqual([e["data"]["structure"] for e in events.find("decision.recorded")], ["story", "myth"])

    def test_invalid_structure_and_non_editable_card(self):
        self.assertEqual(self.choose("card-0", "other").status_code, 422)
        self.assertEqual(self.choose("approved", "story").status_code, 409)
        self.assertEqual(self.choose("reference", "story").status_code, 404)
        self.assertEqual(events.find("decision.recorded"), [])


class EditorialEvidenceTest(unittest.TestCase):
    def test_selected_structure_requires_ten_matching_steps_in_order(self):
        numbers = list(range(1, 11))
        rows = [dict(slide=number, matches=True, reason="Роль раскрыта") for number in numbers]
        taste = {"structure_review": {"structure": "myth", "slides": rows}}
        self.assertTrue(critic.structure_matches("myth", taste, numbers))
        self.assertFalse(critic.structure_matches("story", taste, numbers))
        self.assertFalse(critic.structure_matches("myth", taste, numbers[:-1]))
        rows[2], rows[3] = rows[3], rows[2]
        self.assertFalse(critic.structure_matches("myth", taste, numbers))
        rows[2], rows[3] = rows[3], rows[2]
        rows[2]["matches"] = False
        self.assertFalse(critic.structure_matches("myth", taste, numbers))

    def test_voice_requires_matching_verdict_and_quotes_from_both_sources(self):
        slides = {1: "Мой генетический тест", 2: "Что я узнала"}
        comparison = dict(slide=1, slide_quote="Мой генетический тест",
                          telegram_quote="Пришел мой генетический тест", guide_quote="Как редактировать для слайда",
                          reason="Та же личная перспектива")
        review = dict(matches=True, reviewed_slides=[1, 2], comparisons=[comparison])
        taste = {"telegram_voice": review}
        self.assertTrue(critic.telegram_voice_matches(taste, slides))
        for key in ("slide_quote", "telegram_quote", "guide_quote"):
            with self.subTest(key=key), patch.dict(comparison, {key: "Вымышленная цитата источника"}):
                self.assertFalse(critic.telegram_voice_matches(taste, slides))
        with patch.dict(review, {"reviewed_slides": [1]}):
            self.assertFalse(critic.telegram_voice_matches(taste, slides))
        with patch.dict(review, {"matches": False}):
            self.assertFalse(critic.telegram_voice_matches(taste, slides))

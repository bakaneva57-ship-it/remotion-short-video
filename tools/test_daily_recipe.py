"""Проверка сохранности дневной подборки, повторных действий и передачи темы вместе с исходником."""
import asyncio
import json
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'engine'))
from factory import daily_recipe as DR
from factory import api


class DailyRecipeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        authors = {f'@a{i}': {'mechanism': 'Демо', 'why': 'Гипотеза', 'topics': ['A', 'B', 'C'], 'analysis': 'knowledge/test.md'} for i in range(7)}
        videos = [{'author': a, 'url': f'https://example.com/{i}/{n}', 'title': a, 'views': 100, 'kind': 'top', 'ratio_to_author_median': 5} for i, a in enumerate(authors) for n in range(2)]
        (self.root / 'library.json').write_text(json.dumps({'generated': '2026-11-17', 'videos': videos}))
        (self.root / 'recipe-angles.json').write_text(json.dumps({'authors': authors}))

    def get(self, day='2026-11-18'):
        return DR.get(day, root=self.root)

    def test_stable_snapshot_even_if_library_changes(self):
        first = self.get()
        self.assertEqual(5, len({c['author'] for c in first['cards']}))
        (self.root / 'library.json').write_text('{}')
        self.assertEqual(first, self.get())

    def test_separate_days_and_concurrent_read(self):
        with ThreadPoolExecutor(max_workers=6) as pool:
            days = list(pool.map(lambda _: self.get(), range(10)))
        self.assertTrue(all(d == days[0] for d in days))
        tomorrow = self.get('2026-11-19')
        self.assertNotEqual([c['id'] for c in days[0]['cards']], [c['id'] for c in tomorrow['cards']])
        self.assertTrue((self.root / 'daily/2026-11-18.json').is_file())

    def test_repeated_selection_preserves_choice_and_context(self):
        cid = self.get()['cards'][0]['id']
        first = DR.select(cid, 1, root=self.root)
        self.assertEqual(first, DR.select(cid, 1, root=self.root))
        self.assertEqual('B', DR.context(cid, root=self.root)['topic'])
        self.assertIn('recipe=', first['upload_url'])
        with self.assertRaises(ValueError):
            DR.select(cid, 2, root=self.root)

    def test_reject_bad_dates_ids_and_topics(self):
        with self.assertRaises(ValueError): self.get('../2026-11-18')
        with self.assertRaises(ValueError): DR.context('../../secret', root=self.root)
        cid = self.get()['cards'][0]['id']
        with self.assertRaises(ValueError): DR.select(cid, -1, root=self.root)
        with self.assertRaises(ValueError): DR.select(cid, 3, root=self.root)
        with self.assertRaises(ValueError): DR.context(cid, root=self.root)

    def test_upload_saves_context_and_process_passes_it_on(self):
        cid = self.get()['cards'][0]['id']
        context = DR.select(cid, 2, root=self.root)['context']
        folder = self.root / 'uploaded'
        class Request:
            async def stream(self): yield b'example video bytes'
        with patch.object(api, '_batch_dir', return_value=folder), patch.object(DR, 'context', return_value=context):
            result = asyncio.run(api.upload(Request(), 'project:dadaria-reels', 'clip.mp4', recipe=cid))
        self.assertEqual(b'example video bytes', (folder / 'clip.mp4').read_bytes())
        self.assertEqual(context, json.loads((folder / 'recipe-context.json').read_text()))
        with patch.object(api, '_batch_dir', return_value=folder), patch.object(api, '_queue', return_value={'task': 'test'}), patch.object(api.W, 'request', return_value={'id': 'test'}) as request:
            api.process_batch(api.ProcessIn(project='project:dadaria-reels', batch=result['batch']))
        note = request.call_args.args[3]
        self.assertIn(context['reference'], note)
        self.assertIn(context['topic'], note)
        self.assertIn('clip.mp4', request.call_args.args[2])

    def test_upload_rejects_missing_recipe_before_reading_file(self):
        with patch.object(DR, 'context', side_effect=ValueError('not found')):
            with self.assertRaises(api.HTTPException) as error:
                asyncio.run(api.upload(None, 'project:dadaria-reels', 'clip.mp4', recipe='missing'))
        self.assertEqual(400, error.exception.status_code)


if __name__ == '__main__': unittest.main()

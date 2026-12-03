"""Регрессии допуска: отзыв от другой версии, провал, отсутствующий критерий и сломанный DOM не проходят."""
import json
import tempfile
import unittest
from pathlib import Path
from . import carousel_critic as C

class CarouselGateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)
        for d in ['html', 'png', 'qa', 'critic']:
            (self.folder / d).mkdir()
        from PIL import Image
        Image.new('RGB', (1080, 1350), 'white').save(self.folder / 'png/01.png')
        (self.folder / 'html/01.html').write_text('<h1>История</h1>')
        version = C.revision(self.folder)
        self.layout = {'revision': version, 'slides': [{'slide': 1, 'errors': []}]}
        self.taste = dict(revision=version, reviewer='Независимый редактор', viewed_slides=[1], sources=['её рассказ'], blockers=[],
                          criteria={k: {'score': 90, 'reason': 'Конкретное обоснование'} for k in C.CRITERIA})
        (self.folder / 'review-policy.json').write_text('{"short_ok":true}')
        self.taste['telegram_voice'] = dict(matches=True, reviewed_slides=[1], comparisons=[
            dict(slide=1, slide_quote='История', telegram_quote='Пришел мой генетический тест',
                 guide_quote='Как редактировать для слайда', reason='Пример заполнения редакторской сверки'),
        ])
        self.write()
    def write(self):
        (self.folder / 'qa/layout.json').write_text(json.dumps(self.layout))
        (self.folder / 'critic/taste.json').write_text(json.dumps(self.taste))
    def test_review_and_layout_allow_current_version(self):
        self.assertTrue(C.check(self.folder)['allowed'])
    def test_long_dash_in_visible_text_blocks_current_review(self):
        (self.folder / 'caption.txt').write_text('Мой текст — моя история')
        self.assertFalse(C.check(self.folder)['allowed'])
        (self.folder / 'caption.txt').write_text('Мой текст. Моя история')
        self.assertTrue(C.check(self.folder)['allowed'])
    def test_encoded_long_dash_is_visible_prose(self):
        (self.folder / 'html/01.html').write_text('<h1>Мой текст &#8212; история</h1>')
        self.layout['revision'] = self.taste['revision'] = C.revision(self.folder)
        self.write()
        self.assertFalse(C.check(self.folder)['allowed'])
    def test_missing_policy_does_not_skip_review(self):
        (self.folder / 'critic/taste.json').unlink()
        self.assertFalse(C.status(self.folder)['allowed'])
    def test_user_acceptance_pins_only_exact_version(self):
        (self.folder / 'critic/taste.json').unlink()
        (self.folder / 'critic/acceptance.json').write_text(json.dumps(dict(revision=C.revision(self.folder), accepted_by='user', source='её сообщение')))
        self.assertTrue(C.status(self.folder)['allowed'])
        (self.folder / 'html/01.html').write_text('Новая версия')
        self.assertFalse(C.status(self.folder)['allowed'])
    def test_changed_slide_invalidates_both_reviews(self):
        (self.folder / 'html/01.html').write_text('Другой текст')
        self.assertFalse(C.check(self.folder)['allowed'])
    def test_changed_png_invalidates_reviews(self):
        from PIL import Image
        Image.new('RGB', (1080, 1350), 'black').save(self.folder / 'png/01.png')
        self.assertFalse(C.check(self.folder)['allowed'])
    def test_blocker_overrides_high_average(self):
        self.taste['blockers'] = ['Повтор её замечания']; self.write()
        self.assertFalse(C.check(self.folder)['allowed'])
    def test_missing_voice_criterion_blocks(self):
        del self.taste['criteria']['voice']; self.write()
        self.assertFalse(C.check(self.folder)['allowed'])
    def test_weak_voice_blocks_high_average(self):
        self.taste['criteria']['voice']['score'] = 79; self.write()
        self.assertFalse(C.check(self.folder)['allowed'])
    def test_layout_error_blocks(self):
        self.layout['slides'][0]['errors'] = ['Заголовок слишком высоко']; self.write()
        self.assertFalse(C.check(self.folder)['allowed'])
    def test_incomplete_visual_review_blocks(self):
        self.taste['viewed_slides'] = []; self.write()
        self.assertFalse(C.check(self.folder)['allowed'])
    def test_malformed_reports_fail_closed(self):
        for bad in [[], {'slides': None}, {'slides': [None]}, {'slides': [{'slide': 1, 'errors': None}]}]:
            (self.folder / 'qa/layout.json').write_text(json.dumps(bad))
            self.assertFalse(C.check(self.folder)['allowed'])
        self.write()
        (self.folder / 'critic/taste.json').write_text('{"criteria":null}')
        self.assertFalse(C.status(self.folder)['allowed'])
    def test_truncated_png_blocks(self):
        p = self.folder / 'png/01.png'; p.write_bytes(p.read_bytes()[:24])
        self.assertFalse(C.check(self.folder)['allowed'])
    def test_new_build_requires_contrast_evidence(self):
        (self.folder / 'review-policy.json').write_text('{"short_ok":true,"contrast_required":true}')
        self.assertFalse(C.check(self.folder)['allowed'])
    def test_feedback_brief_must_be_reviewed_and_current(self):
        import hashlib
        brief = self.folder / 'review-brief.json'
        brief.write_text(json.dumps({'items':[{'id':'hook','requirement':'Понятная причина читать'}]}))
        self.assertFalse(C.check(self.folder)['allowed'])
        self.taste['brief_revision'] = hashlib.sha256(brief.read_bytes()).hexdigest()
        self.taste['feedback'] = {'hook':{'addressed':True,'evidence':'Слайд1: конкретная проблема и польза'}}
        self.write()
        self.assertTrue(C.check(self.folder)['allowed'])
        brief.write_text(json.dumps({'items':[{'id':'hook','requirement':'Новое замечание пользователя'}]}))
        self.assertFalse(C.status(self.folder)['allowed'])
    def test_wrong_dimensions_blocks(self):
        (self.folder / 'png/01.png').write_bytes(b'not png'); self.write()
        self.assertFalse(C.check(self.folder)['allowed'])

if __name__ == '__main__': unittest.main()

"""Независимые регрессии исправленного изолированного патча. Запуск Python-ом существующей .venv; данные только /tmp."""
from pathlib import Path
import importlib.util
import ast
import io
import sys
import tempfile
import types
import unittest
from unittest import mock
import subprocess

PATCH = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('audio_review', PATCH / 'engine/factory/audio_channels.py')
audio = importlib.util.module_from_spec(spec);spec.loader.exec_module(audio)

class AudioRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = Path(tempfile.mkdtemp(prefix='codex-audio-regression-'))
        def wave(name, left, right=None):
            dest = cls.folder / (name + '.wav')
            args=['ffmpeg','-v','error','-y','-f','lavfi','-i',left]
            if right is not None:
                args += ['-f','lavfi','-i',right,'-filter_complex','[0][1]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR']
            args += ['-c:a','pcm_s16le',str(dest)];subprocess.run(args,check=True)
            return dest
        cls.mono=wave('mono','sine=f=440:d=3:r=16000')
        cls.left=wave('left','sine=f=440:d=3:r=16000','anullsrc=r=16000:cl=mono:d=3')
        cls.right=wave('right','anullsrc=r=16000:cl=mono:d=3','sine=f=660:d=3:r=16000')
        cls.stereo=wave('stereo','sine=f=440:d=3:r=16000','sine=f=660:d=3:r=16000')
        cls.silent=wave('silent','anullsrc=r=16000:cl=stereo:d=3')
        cls.late=cls.folder/'late.wav'
        subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','sine=f=440:d=70:r=16000','-f','lavfi','-i','sine=f=660:d=70:r=16000','-filter_complex',"[1]volume='if(lt(t,65),0,1)':eval=frame[r];[0][r]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR",'-c:a','pcm_s16le',str(cls.late)],check=True)
        cls.segment=cls.folder/'segment.wav'
        subprocess.run(['ffmpeg','-v','error','-y','-ss','65','-i',str(cls.late),'-t','5','-c:a','pcm_s16le',str(cls.segment)],check=True)
        cls.swap=cls.folder/'swap.wav'
        subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','sine=f=440:d=6:r=16000','-f','lavfi','-i','sine=f=660:d=6:r=16000','-filter_complex',"[0]volume='if(lt(t,3),1,0)':eval=frame[l];[1]volume='if(gte(t,3),1,0)':eval=frame[r];[l][r]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR",'-c:a','pcm_s16le',str(cls.swap)],check=True)
        cls.master=cls.folder/'voice-and-music.wav'
        subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','sine=f=440:d=3:r=16000','-f','lavfi','-i','sine=f=660:d=3:r=16000','-filter_complex','[1]volume=0.1[r];[0][r]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR','-c:a','pcm_s16le',str(cls.master)],check=True)
        cls.no_audio=cls.folder/'no-audio.mp4'
        subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=s=64x64:d=1:r=1','-an','-c:v','libx264',str(cls.no_audio)],check=True)
    def test_mono_ok(self):
        self.assertEqual(audio.gate(self.mono)['kind'],'mono')
    def test_stereo_preserved(self):
        self.assertEqual(audio.filter_for(self.stereo),'')
        self.assertEqual(audio.gate(self.stereo)['kind'],'stereo')
        with self.assertRaises(RuntimeError):audio.fix(self.stereo,self.folder/'must-not-exist.m4a')
        self.assertFalse((self.folder/'must-not-exist.m4a').exists())
    def test_left_right_fixed(self):
        for src,kind in [(self.left,'right_dead'),(self.right,'left_dead')]:
            self.assertEqual(audio.analyze(src)['kind'],kind)
            self.assertEqual(audio.fix(src,self.folder/(kind+'.m4a'))['verdict'],'ok')
    def test_full_70_seconds_blocks_late_stereo(self):
        self.assertEqual(audio.analyze(self.late)['kind'],'partial')
        with self.assertRaises(RuntimeError):audio.filter_for(self.late)
        self.assertGreater(audio.analyze(self.late)['analyzed_seconds'],69)
    def test_exact_segment_is_stereo(self):
        self.assertEqual(audio.filter_for(self.segment),'')
    def test_alternating_blocks(self):
        self.assertEqual(audio.analyze(self.swap)['kind'],'channel_swap')
        with self.assertRaises(RuntimeError):audio.filter_for(self.swap)
    def test_missing_and_corrupt_fail_closed(self):
        corrupt=self.folder/'broken.wav';corrupt.write_bytes(b'broken')
        for f in [self.folder/'absent.wav',corrupt]:
            self.assertEqual(audio.analyze(f)['verdict'],'blocked')
            with self.assertRaises(RuntimeError):audio.gate(f)
    def test_silence_and_no_audio_fail_closed(self):
        self.assertEqual(audio.analyze(self.no_audio)['kind'],'no_audio')
        for f in [self.silent,self.no_audio]:
            with self.assertRaises(RuntimeError):audio.gate(f)
    def test_decode_error_fail_closed(self):
        class BrokenProcess:
            stdout=io.BytesIO(b'');stderr=io.BytesIO(b'decode failed')
            def wait(self):return 1
        with mock.patch.object(audio.subprocess,'Popen',return_value=BrokenProcess()):
            with mock.patch.object(audio.subprocess,'run',return_value=types.SimpleNamespace(returncode=0,stdout='{"streams":[{"channels":2}]}',stderr='')):
                self.assertEqual(audio.analyze(self.stereo)['kind'],'decode_error')
    def test_music_cannot_replace_voice_gate(self):
        self.assertEqual(audio.gate(self.master)['verdict'],'ok') # mixed master alone cannot establish voice placement
        with self.assertRaises(RuntimeError):audio.gate(self.left,'голос до музыки')
        final=(PATCH/'tools/final_render.py').read_text()
        self.assertLess(final.index('audio_gate(voice,'),final.index('r = subprocess.run(["npx"'))
        self.assertNotIn('_audio_bf(raw)',final)
        self.assertLess(final.index('audio_gate(candidate,'),final.index('candidate.rename(out)'))
    def test_existing_fix_output_not_overwritten(self):
        dest=self.folder/'keep.m4a';dest.write_bytes(b'keep')
        with self.assertRaises(RuntimeError):audio.fix(self.left,dest)
        self.assertEqual(dest.read_bytes(),b'keep')
    def test_critic_relative_import_and_fail_closed(self):
        package=types.ModuleType('audio_review_factory');package.__path__=[str(PATCH/'engine/factory')];sys.modules[package.__name__]=package
        source=(PATCH/'engine/factory/critic.py').read_text();node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='_channel_balance')
        env={'Path':Path,'__package__':package.__name__};exec(compile(ast.Module(body=[node],type_ignores=[]),'critic-regression','exec'),env)
        self.assertFalse(env['_channel_balance'](self.left)['ok'])
        self.assertTrue(env['_channel_balance'](self.stereo)['ok'])
        self.assertFalse(env['_channel_balance'](self.folder/'absent.mp4')['ok'])
    def test_etot_analyzes_extracted_raw(self):
        source=(PATCH/'tools/etot_build.py').read_text()
        self.assertIn('_voice_report = _audio_analyze(raw)',source)
        self.assertNotIn('_audio_bf(video)',source)
        self.assertIn('_audio_gate(base,',source)

if __name__=='__main__': unittest.main(verbosity=2)

"""Контраст: светлый фон не маскируется средним цветом фото, тёмная подложка и бумага проходят."""
import unittest
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw
from carousel_contrast import measure

class ContrastTest(unittest.TestCase):
    def run_case(self, background, foreground):
        with tempfile.TemporaryDirectory() as folder:
            d=Path(folder);bg=Image.new('RGB',(200,60),background);normal=bg.copy()
            ImageDraw.Draw(normal).rectangle((10,10,180,45),fill=foreground)
            normal.save(d/'text.png');bg.save(d/'bg.png')
            return measure(d/'text.png',d/'bg.png',[dict(x=0,y=0,right=200,bottom=60,color=list(foreground),fontSize=44,text='Тест')])
    def test_white_on_black(self):self.assertTrue(self.run_case((0,0,0),(255,255,255))['passed'])
    def test_white_on_grey(self):self.assertFalse(self.run_case((128,128,128),(255,255,255))['passed'])
    def test_white_on_white(self):self.assertFalse(self.run_case((255,255,255),(255,255,255))['passed'])
    def test_dark_on_paper(self):self.assertTrue(self.run_case((250,251,253),(23,33,43))['passed'])

if __name__=='__main__':unittest.main()

#!/usr/bin/env python3
"""Карусель 02: оригиналы из «Фото» (media/carousel02-orig/conv) → src/hq/<имя>.jpg, ширина ≤2160, поворот по EXIF."""
from pathlib import Path
from PIL import Image, ImageOps
D=Path(__file__).resolve().parent
C=D.parents[1]/'media/carousel02-orig/conv'
M={'sul-top':'5B0DB629','sul-bot':'C3FE328E','zima-top':'44B89B91','zima-her':'B0CC5349','zima-bot':'95E7DC68',
 'roza-top':'3D0AFF89','roza-her':'E40E157B','roza-bot':'74928611','voda-top':'CED18D18','voda-bot':'DF0B542D',
 'rabota-top':'5C855242','rabota-her':'06E72D39','rabota-bot':'E31CB41B','okean-top':'1DB96DC1','okean-her':'68537D2A','okean-bot':'88F91A86',
 'noch-top':'2A163F85','noch-her':'2885923B','noch-bot':'58689A91'}
(D/'src/hq').mkdir(exist_ok=True)
for name,u in M.items():
    f=next(C.glob(u+'*.jpg'))
    im=ImageOps.exif_transpose(Image.open(f)).convert('RGB')
    if im.width>2160: im=im.resize((2160,round(im.height*2160/im.width)),Image.LANCZOS)
    im.save(D/'src/hq'/f'{name}.jpg',quality=93); print(name,im.size)

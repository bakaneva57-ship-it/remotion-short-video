"""Flipnote v6. Pillow draws the cels and FFmpeg renders the 34-second MP4."""
import argparse
from bisect import bisect_right
from functools import lru_cache
import math
from pathlib import Path
import random
import re
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
WAV = Path.home() / "Desktop/DASH BASH - TO SLOW d1.wav"
OUT = Path.home() / "Movies/Ролики/ЧЕРНОВИКИ/flipnote-test-v6.mp4"
W, H, FPS, DURATION = 540, 960, 30, 34
START, CUT_IN, CUT_OUT, END = 10.60, 21.50, 23.16, 46.46
TEMPO = (CUT_IN - START + END - CUT_OUT) / DURATION
WHITE, INK = "#fffdf7", "#202029"
PINK, GOLD, MINT, BLUE = "#f389af", "#ffd35e", "#79d6b1", "#7b9ef4"
SKIN, HAIR, RED = "#f8cbac", "#554366", "#ff6970"
FONT = "/System/Library/Fonts/MarkerFelt.ttc"

# Source-track seconds. Rows follow lyrics-her.txt after excluding the parenthesis.
# Speech recognition anchors the clear rows. The soft line and repeats use estimates.
WORD_TIMES = (
    (10.66, 11.30, 11.42, 11.63, 11.94, 12.10, 12.62, 12.86, 13.22),
    (13.70, 14.06, 14.42, 14.62, 14.72, 14.82, 15.26),
    (16.14, 16.30, 16.58, 16.74, 17.02),
    (17.74, 18.22, 18.46, 19.22, 19.82, 20.26, 20.50, 20.86),
    (23.16, 23.62, 23.64, 24.06, 24.44, 24.52),
    (24.83, 25.03, 25.11, 25.47, 25.63, 25.87, 26.15),
    (26.35, 26.55, 26.83, 27.11, 27.55),
    (27.91, 28.07, 28.35, 28.63, 28.95, 29.23),
    (29.51, 29.87, 29.99, 30.31, 30.55),
    (31.03, 31.15, 31.43, 31.75, 31.99, 32.19),
    (32.71, 32.87, 33.23, 33.43, 33.67, 33.91),
    (34.19, 34.31, 34.47, 34.63, 34.87, 34.95, 35.23, 35.34, 35.49),
    (35.91, 36.03, 36.18, 36.62, 37.10),
    (37.54, 37.67, 37.82, 38.38, 38.54, 39.10),
    (40.18, 40.38, 40.58, 40.74, 40.90, 41.02, 41.38, 42.06),
    (42.50, 42.70, 42.94, 43.46, 43.58, 43.77, 44.18),
    (44.42, 44.58, 44.69, 45.02, 45.46, 45.55, 45.62, 45.94, 46.18),
)
ACCENTS = {
    "ноги", "пародия", "рапсодия", "слюни", "твёрже", "слаба", "кожу",
    "дороже", "стиль", "мантра", "богу", "подмога", "джипити", "раздетый", "тип",
}


def lyrics():
    source = re.sub(r"\([^)]*\)", "", (HERE / "lyrics-her.txt").read_text())
    rows = [line.split() for line in source.splitlines() if line.strip(" —")]
    for words, times in zip(rows, WORD_TIMES, strict=True):
        for word, time in zip(words, times, strict=True):
            yield time, word


WORDS = tuple(lyrics())


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


@lru_cache(maxsize=64)
def font(size):
    return ImageFont.truetype(FONT, size)


@lru_cache(maxsize=32)
def dots(size, color):
    tile = Image.new("RGB", (8, 8), color)
    d = ImageDraw.Draw(tile)
    for x, y in ((1, 1), (5, 5)):
        d.rectangle((x, y, x + 1, y + 1), fill=WHITE)
    return repeat_tile(tile, size)


def repeat_tile(tile, size):
    result = Image.new("RGB", size)
    strip = Image.new("RGB", (8, size[1]))
    for y in range(0, size[1], 8):
        strip.paste(tile, (0, y))
    for x in range(0, size[0], 8):
        result.paste(strip, (x, 0))
    return result


class Cel:
    def __init__(self, frame):
        self.image = Image.new("RGB", (W, H), WHITE)
        self.draw = ImageDraw.Draw(self.image)
        self.rng = random.Random(frame // 3)
        self.layer = Image.new("L", (W, H))
        self.mask = ImageDraw.Draw(self.layer)

    def poly(self, points, color, width=4):
        points = [(x + self.rng.uniform(-1.5, 1.5), y + self.rng.uniform(-1.5, 1.5))
                  for x, y in points]
        if color not in (WHITE, INK):
            self.mask.rectangle((0, 0, W, H), fill=0)
            self.mask.polygon(points, fill=255)
            self.image.paste(dots((W, H), color), (0, 0), self.layer)
        else:
            self.draw.polygon(points, fill=color)
        self.draw.line(points + points[:1], fill=INK, width=width, joint="curve")

    def box(self, x, y, w, h, color):
        self.poly([(x, y), (x+w, y), (x+w, y+h), (x, y+h)], color)

    def oval(self, x, y, rx, ry, color):
        self.poly([(x+rx*math.cos(i*math.tau/36), y+ry*math.sin(i*math.tau/36))
                   for i in range(36)], color)

    def line(self, points, width=5, color=INK):
        self.draw.line(points, fill=color, width=width, joint="curve")

    def text(self, x, y, word, size, fill=INK, stroke=0):
        self.draw.text((x, y), word, font=font(size), anchor="mm", fill=fill,
                       stroke_width=stroke, stroke_fill=INK)

    def burst(self, x, y, radius, color=GOLD):
        self.poly([(x + radius*(1 if i % 2 == 0 else .44)*math.cos(i*math.pi/8),
                    y + radius*(1 if i % 2 == 0 else .44)*math.sin(i*math.pi/8))
                   for i in range(16)], color)

    def ground(self, y):
        self.line([(20, y+3), (123, y-2), (317, y+2), (520, y)], 4)

    def face(self, x, y, s, girl=False, mood="neutral", variant=0):
        if girl:
            self.oval(x, y+22*s, 65*s, 81*s, HAIR)
        self.oval(x, y, 55*s, 57*s, SKIN)
        self.poly([(x+a*s, y+b*s) for a,b in
                   [(-54, -18), (-48, -48), (-13, -61), (32, -55), (53, -29),
                    (13, -35-5*variant), (-2, -20), (-11, -38), (-45, -18)]],
                  HAIR if girl else (INK, HAIR, GOLD)[variant % 3])
        for side in (-1, 1):
            ex = x + side*20*s
            if mood == "prayer":
                self.line([(ex-7*s,y), (ex,y+4*s), (ex+7*s,y)], 3)
            else:
                self.oval(ex + (5*s if mood == "thought" else 0), y-1*s, 4*s, 8*s, INK)
            if girl:
                self.oval(ex, y+15*s, 9*s, 4*s, PINK)
        if mood in ("smile", "drool"):
            self.poly([(x-34*s,y+15*s), (x+34*s,y+13*s), (x+22*s,y+34*s),
                       (x-7*s,y+42*s), (x-29*s,y+31*s)], WHITE)
            self.line([(x-28*s,y+24*s), (x+26*s,y+22*s)], 3)
        elif mood == "ugh":
            self.oval(x-10*s, y+26*s, 12*s, 8*s, INK)
            self.line([(x-32*s,y-16*s), (x-12*s,y-9*s)], 4)
        else:
            self.line([(x-10*s,y+26*s), (x+4*s,y+28*s), (x+12*s,y+22*s)], 3)

    def person(self, x, y, s, girl=False, mood="neutral", pose="stand", variant=0,
               step=0, gpt=False):
        color = PINK if girl else (MINT, BLUE, GOLD)[variant % 3]
        def point(a, b):
            return x+a*s, y+b*s

        def limb(points, width, fill):
            points = [point(a,b) for a,b in points]
            self.line(points, width+max(3, round(4*s)))
            self.line(points, width, fill)

        if pose == "kneel":
            legs = [[(-17,87),(-49,131),(-11,140)], [(17,87),(32,130),(66,138)]]
        elif pose == "sit":
            legs = [[(-18,89),(-38,116),(-38,154)], [(18,89),(53,111),(53,151)]]
        else:
            legs = [[(-17,87),(-26-step,123),(-30-step,158)],
                    [(17,87),(26+step,123),(30+step,158)]]
        for leg in legs:
            limb(leg, max(4, round(18*s)), SKIN if girl else HAIR)
            ex, ey = point(*leg[-1])
            self.oval(ex+5*s, ey, 16*s, 8*s, WHITE)

        self.poly([point(a,b) for a,b in
                   [(-29,37),(25,35),(38,91),(16,99),(-39,94)]], color)
        arm_poses = {
            "prayer": [[(-27,49),(-30,81),(0,48)],[(27,49),(30,81),(0,48)]],
            "shoo": [[(-27,48),(-53,35),(-63,9)],[(27,49),(49,76),(27,82)]],
            "reach": [[(-27,48),(-43,70),(-43,92)],[(27,48),(48,44),(75,35)]],
            "think": [[(-27,48),(-44,78),(-13,91)],[(27,48),(45,78),(19,31)]],
        }
        default = [[(-27,48),(-43-step/3,72),(-48-step/2,90)],
                   [(27,48),(41+step/3,72),(45+step/2,94)]]
        for arm in arm_poses.get(mood if mood != "thought" else "think", default):
            limb(arm, max(4, round(12*s)), SKIN)
        if gpt:
            self.box(x-57*s,y-55*s,114*s,100*s,MINT)
            self.box(x-46*s,y-43*s,92*s,72*s,WHITE)
            self.text(x,y-12*s,"GPT",max(14,round(29*s)))
            self.line([point(-54,-56),point(-65,-78)],4)
            self.oval(*point(-65,-80),5*s,5*s,GOLD)
        else:
            self.face(x,y,s,girl,mood,variant)

    def dog(self, x, y, s, lick=0):
        self.line([(x-90*s,y+36*s),(x-121*s,y+9*s),(x-135*s,y-15*s)], max(4,int(9*s)))
        self.oval(x-56*s,y+38*s,55*s,33*s,GOLD)
        for foot in (-79,-29):
            self.oval(x+foot*s,y+64*s,13*s,10*s,GOLD)
        self.oval(x,y,40*s,36*s,GOLD)
        self.oval(x-26*s,y+9*s,13*s,26*s,HAIR)
        self.oval(x+24*s,y+13*s,26*s,16*s,SKIN)
        self.oval(x+44*s,y+6*s,9*s,7*s,INK)
        self.oval(x+9*s,y-8*s,4*s,6*s,INK)
        if lick:
            self.oval(x+(33+lick/2)*s,y+22*s,lick*s/2,7*s,PINK)

    def feet(self, x, y, step=0):
        for i in (0, 1):
            xx, yy = x + 76*i, y - step*i
            self.poly([(xx-24,yy-210),(xx+17,yy-207),(xx+12,yy-28),
                       (xx+39,yy-13),(xx+47,yy+8),(xx+22,yy+17),
                       (xx-30,yy+14),(xx-38,yy-5),(xx-29,yy-37)], SKIN)
            self.line([(xx+22,yy+1),(xx+25,yy+12)],3)

    def building(self, x, ground, width, height, color, rich=False):
        y = ground-height
        self.box(x,y,width,height,color)
        if rich:
            self.poly([(x-6,y),(x+width/2,y-31),(x+width+6,y)],GOLD)
        for xx in range(int(x+11),int(x+width-16),26):
            for yy in range(int(y+17),int(ground-24),37):
                self.box(xx,yy,13,17,WHITE)

    def note(self, x, y, s):
        self.oval(x,y,15*s,10*s,MINT)
        self.line([(x+13*s,y),(x+13*s,y-53*s),(x+37*s,y-39*s)], max(3,round(s*6)))

    def banknote(self, x, y, s):
        self.poly([(x-35*s,y-10*s),(x+29*s,y-20*s),(x+37*s,y+9*s),
                   (x-29*s,y+20*s)],MINT)
        self.text(x,y,"$",max(14,int(s*25)))

    def prop_pop(self, x, y, side=1):
        # A flat cartoon prop, with an exaggerated star-shaped muzzle.
        self.poly([(x+side*a,y+b) for a,b in
                   [(0,-16),(58,-20),(67,0),(30,6),(20,34),(3,35),(7,4)]], BLUE)
        self.oval(x+side*60,y-10,9,14,WHITE)


def dog_scene(c, t, start):
    if t < 12.86:
        c.ground(738)
        c.person(335,475,1.62,True,"thought")
        c.dog(152,631,1.18)
        c.line([(257,540),(202,594),(173,596)],3,HAIR)
    else:
        c.ground(727)
        c.feet(318,704)
        lick = 32 + 29*abs(math.sin((t-12.86)*12))
        c.dog(173,660,1.45,lick)
        if lick > 48:
            c.burst(351,650,19,PINK)


def suitors(c, t, start):
    if t < 16.14:
        for i, (x,y) in enumerate(((90,515),(444,530),(128,678),(424,686))):
            u = ease((t-start-i*.19)/.4)
            c.face(x+(x-270)*(1-u),y, .94, mood="smile", variant=i)
        c.person(270,500,1.46,True,"thought")
    elif t < 17.36:
        i = min(2,int((t-16.14)/.39))
        c.face(270,571,2.8,mood="smile",variant=i)
        c.burst(405,616,27,GOLD)
    else:
        for i in range(5):
            c.face(90+88*i,550+110*(i%2),.95,mood="smile",variant=i)


def pedestal(c, t, start):
    c.ground(752)
    top = 747-302*ease((t-start)/.60)
    c.box(302,top,143,752-top,GOLD)
    c.box(285,top-14,177,24,WHITE)
    c.box(288,724,169,28,WHITE)
    c.person(151,512,1.46,True,"thought")
    if top < 470:
        c.burst(393,384,33,GOLD)
        c.line([(482,644),(482,493),(467,516)],4)


def drool(c, t, start):
    recoil = ease((t-20.42)/.29)
    c.face(128,556,1.93,mood="drool",variant=1)
    if t >= 19.82:
        for i in range(3):
            y = 630+((t-19.82)*185+i*38)%136
            c.oval(163-i*15,y,7+i*2,12+i*2,MINT)
    c.person(382+48*recoil,548,1.35,True,"shoo" if recoil else "thought")
    if recoil:
        c.burst(371,456,51,WHITE)
        c.text(371,458,"ФУ",34)


def butter(c, t, start):
    cut = ease((t-24.49)/.20)
    c.oval(268,675,190,46,WHITE)
    c.box(132-19*cut,553,106,105,GOLD)
    c.box(238+24*cut,553,147,105,GOLD)
    y = 424 + 178*ease((t-24.12)/.46)
    c.poly([(222,y),(434,y-114),(430,y-78),(240,y+23),(207,y+15)],WHITE)
    c.poly([(402,y-99),(479,y-143),(495,y-108),(429,y-69)],HAIR)
    c.oval(476,y-122,29,24,SKIN)


def footing(c, t, start):
    if t < 25.87:
        drop = 83*(1-ease((t-start)/.36))
        c.ground(741)
        c.feet(229,717-drop,drop*.55)
        if drop < 8 and t < 25.40:
            c.burst(150,707,28,GOLD)
            c.burst(385,712,22,PINK)
    else:
        c.face(270,575,2.45,True,"neutral")
        c.line([(193,520),(220,513),(238,517)],5)
        c.line([(302,517),(326,513),(347,520)],5)


def city(c, t, start):
    p = t-start
    c.ground(762)
    for i, x in enumerate((18,82,160,213,353,442)):
        collapse = {1: .26, 3: .70, 4: 1.14}.get(i, math.inf)
        if p < collapse:
            c.building(x,750,65,145+42*(i%3),[BLUE,MINT,GOLD][i%3])
    c.person(137+121*p,329,2.48,True,step=31*math.sin(p*8))
    for i, x in enumerate((111,244,384)):
        hit = .26+i*.44
        if p >= hit:
            u = p-hit
            c.poly([(x-48,749),(x-28,694),(x-8,715),(x+13,686),(x+41,751)],WHITE)
            for k in range(4):
                xx = x+(k-1.5)*(19+60*u)
                yy = 710-(80+10*k)*math.sin(min(1,u*2.5)*math.pi/2)+92*u*u
                if yy < 763:
                    c.box(xx,yy,15,12,[BLUE,MINT,GOLD][i])
            if u < .22:
                c.burst(x,693,47*(1-u),GOLD)


def words_objects(c, t, start):
    c.person(132,538,1.37,True,"reach")
    if t < 28.35:
        c.oval(320,483,81,46,WHITE)
        c.oval(230,518,11,8,WHITE)
    else:
        p = ease((t-28.35)/.69)
        x, y = 250+160*p, 590-129*math.sin(p*math.pi*.8)
        if t < 28.90:
            c.text(x,y,"СЛОВА",50+int(20*p),PINK,2)
            c.line([(x-82,y+19),(x-123,y+41)],3)
        else:
            scale = ease((t-28.90)/.33)
            c.burst(374,473,31+94*(1-scale),GOLD)
            if scale > .12:
                c.note(406,465,scale*1.46)
                c.poly([(337,571),(370,532),(422,556),(405,609),(353,608)], PINK)
                c.line([(337,571),(381,576),(422,556),(381,576),(405,609)],3)


def rich_street(c, t, start):
    if t < 30.31:
        c.poly([(84,725),(137,545),(354,463),(426,568),(294,620),(225,752)],SKIN)
        for i in range(9):
            c.oval(141+i*28,662-i*15+10*math.sin(t*12+i),4,5,PINK)
        for x in (110,411):
            c.line([(x,492),(x+15,474),(x+3,455),(x+17,430)],4)
        return
    c.ground(776)
    for i,x in enumerate((8,104,360,451)):
        c.building(x,717,81,283+i%2*56,[BLUE,GOLD,MINT,PINK][i],True)
    for i,(x,y) in enumerate(((59,560),(482,558),(118,625),(455,639),(40,690),(502,696))):
        arrival = ease((t-30.31-i*.15)/.42)
        c.person(x+(x-270)*(1-arrival),y,.74,False,"smile",variant=i)
        if t >= 31.43:
            reach = ease((t-31.43-i*.08)/.38)
            c.banknote(x+(270-x)*.42*reach,y+47+6*math.sin(t*10+i),.79)
    c.person(278,500,1.52,True,"neutral")
    if t >= 33.91:
        c.box(357,510,38,64,INK)
        c.box(362,515,28,46,MINT)


def television(c, t, start):
    if t < 34.54:
        c.line([(234,428),(184,372),(234,427),(290,364)],6)
        c.box(112,425,316,235,BLUE)
        c.box(133,447,238,188,WHITE)
        c.face(249,529,1.06,True,"smile")
        c.oval(397,492,11,11,GOLD)
        for i,x in enumerate((86,243,434)):
            c.oval(x,733,54,68,HAIR if i==1 else GOLD)
    else:
        c.face(220,571,1.6,True,"ugh")
        c.face(363,549,1.38,mood="smile",variant=1)
        c.box(78,548,52,91,INK)
        c.box(84,555,40,70,BLUE)
        c.burst(128,517,35,GOLD)


def prayer(c, t, start):
    if t < 35.33:
        c.face(270,507,1.88,True,"prayer")
        for x in (253,287):
            c.oval(x,643,18,53,SKIN)
        c.burst(333,397,31,GOLD)
    else:
        c.ground(757)
        c.person(172,508,1.48,True,"prayer")
        c.person(391,558,1.30,False,"prayer","kneel",1)


def backup(c, t, start):
    for i,(x,y) in enumerate(((108,501),(267,470),(421,526),(148,667),(363,671))):
        q = ease((t-start-i*.04)/.18)
        c.face(x,y-62*(1-q),1.20,mood="smile",variant=i)
    for i, mark in enumerate((36.18,36.62,37.10)):
        age = t-mark
        if 0 <= age < .31:
            x, y = ((118,619),(438,482),(274,660))[i]
            c.prop_pop(x-100,y)
            c.burst(x,y,94*(1-.65*age),GOLD if i!=1 else RED)
            c.burst(x+54,y-49,26,WHITE)


def date(c, t, start):
    c.box(183,397,172,177,BLUE)
    c.line([(269,396),(269,573),(184,489),(354,489)],4)
    c.person(126,527,1.22,True,"thought" if t < 39.10 else "ugh","sit")
    scale = 1.32 + .28*(ease((t-37.82)/.18)-ease((t-38.7)/.38))
    c.person(408,520,scale,False,"neutral","sit",1,gpt=t>=37.82)
    c.oval(265,673,170,37,GOLD)
    c.line([(268,700),(268,775)],10)
    for x in (210,320):
        c.oval(x,656,23,9,WHITE)
        c.box(x-12,620,24,31,MINT)
        c.oval(x+16,633,7,7,WHITE)


def outfit(c, t, start):
    if t >= 41.55:
        c.person(327,532,1.83,True,"shoo")
    else:
        c.poly([(117,409),(210,359),(330,360),(425,413),(465,705),
                (350,736),(165,734),(78,708)], GOLD)
        c.poly([(240,385),(304,397),(306,541),(279,626),(234,545)], MINT)
        for x,y in ((138,478),(360,433),(177,611),(369,618)):
            c.box(x,y,37,34,PINK)
            c.line([(x,y),(x+37,y+34),(x+37,y),(x,y+34)],3)
        for i in range(8):
            c.oval(115+i*49,483+(i%3)*81-15*math.sin(t*7+i),5,6,WHITE)


def bed(c, t, start):
    final = t >= 44.42
    shot = t >= 45.62
    c.box(32,524,36,235,BLUE)
    c.box(58,669,443,79,BLUE)
    c.oval(147,641,71,37,WHITE)
    c.oval(282,615,104,39,SKIN)
    c.face(143,606-14*ease((t-44.42)/.47),.88,mood="smile",variant=1)
    c.poly([(326,588),(374,590),(411,622),(375,650),(325,639)], MINT)
    if not shot:
        c.line([(368,622),(428,615),(463,642)],22,SKIN)
        c.oval(470,641,17,11,SKIN)
        if final:
            c.line([(216,585),(269,529),(298,529)],4)
            c.oval(302,520,24,14,GOLD)
    if final:
        c.face(451,428,1.03,True,"ugh")
        c.line([(423,473),(370,509),(338,519)],19,SKIN)
        c.prop_pop(340,521,-1)
    if shot:
        age = t-45.62
        if age < .21:
            c.burst(264,529,85,GOLD)
        c.burst(237,608,71+35*ease(age/.2),PINK)
        for i in range(3):
            c.burst(116+107*i,476+22*(i%2)-33*ease(age/.25),17+i*3,GOLD)


SCENES = (
    (START, dog_scene), (13.70, suitors), (17.74, pedestal), (19.22, drool),
    (CUT_OUT, butter), (24.83, footing), (26.35, city), (27.91, words_objects),
    (29.51, rich_street), (34.19, television), (34.87, prayer), (35.91, backup),
    (37.54, date), (40.18, outfit), (42.50, bed),
)
SCENE_STARTS = [time for time, _ in SCENES]


def caption(c, t):
    # Keep the current phrase in a clear field. The stressed word gets its own beat.
    shown = [(time, word) for time, word in WORDS if time <= t]
    if not shown:
        return
    time, last = shown[-1]
    row = max(row[0] for row in WORD_TIMES if row[0] <= time)
    context = " ".join(word for when, word in shown[-4:-1] if when >= row)
    if context:
        size = 39
        while font(size).getlength(context) > 435:
            size -= 1
        c.text(255,169,context,size)
    emphasis = last.strip(",.!?").lower() in ACCENTS
    size = 62 if emphasis else 48
    size += round(9*(1-ease((t-time)/.14)))
    while font(size).getlength(last) > 435:
        size -= 1
    if emphasis:
        tile = Image.new("RGBA",(475,120))
        ImageDraw.Draw(tile).text((237,60),last.upper(),anchor="mm",font=font(size),
                                  fill=GOLD,stroke_width=3,stroke_fill=INK)
        tilting = tile.rotate(-5 if int(time*10)%2 else 4, Image.Resampling.BICUBIC)
        c.image.paste(tilting,(19,180),tilting)
    else:
        c.text(258,231,last,size,BLUE,1)


def draw_frame(frame):
    elapsed = frame/FPS*TEMPO
    source = START+elapsed if elapsed < CUT_IN-START else CUT_OUT+elapsed-(CUT_IN-START)
    cel = Cel(frame)
    start, draw = SCENES[bisect_right(SCENE_STARTS,source)-1]
    draw(cel,source,start)
    caption(cel,source)
    return cel.image


def render(audio, out):
    out = out.expanduser()
    # Open a temporary file on the output volume before starting the encoder.
    with tempfile.NamedTemporaryFile(dir=out.parent, suffix=".mp4") as temp:
        audio_graph = (
            f"[1:a]atrim={START}:{CUT_IN},asetpts=PTS-STARTPTS,"
            f"afade=t=out:st={CUT_IN-START-.012}:d=0.012[a];"
            f"[1:a]atrim={CUT_OUT}:{END},asetpts=PTS-STARTPTS,"
            "afade=t=in:d=0.012[b];"
            f"[a][b]concat=n=2:v=0:a=1,atempo={TEMPO:.10f},"
            f"apad,atrim=duration={DURATION},afade=t=in:d=0.03,"
            f"afade=t=out:st={DURATION-.06}:d=0.06[score]"
        )
        command = [
            "ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24",
            "-s",f"{W}x{H}","-r",str(FPS),"-i","-",
            *([] if audio is None else ["-i",str(audio),"-filter_complex",audio_graph]),
            "-map","0:v",
            *([] if audio is None else ["-map","[score]","-c:a","aac","-b:a","256k"]),
            "-vf","scale=1080:1920:flags=neighbor","-c:v","libx264","-preset","veryfast",
            "-crf","18","-pix_fmt","yuv420p",
            "-movflags","+faststart","-t",str(DURATION),temp.name,
        ]
        with subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
            try:
                for frame in range(DURATION*FPS):
                    encoder.stdin.write(draw_frame(frame).tobytes())
                encoder.stdin.close()
            except BaseException:
                encoder.kill()
                raise
            if encoder.wait():
                raise subprocess.CalledProcessError(encoder.returncode, command)
        # Exclusive creation preserves existing drafts if two renders target one path.
        with out.open("xb") as destination:
            temp.seek(0)
            while chunk := temp.read(1024*1024):
                destination.write(chunk)
    print(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audio",type=Path,default=WAV)
    parser.add_argument("--out",type=Path,default=OUT)
    parser.add_argument("--silent",action="store_true",help="render the picture without audio")
    args = parser.parse_args()
    if args.silent and args.out == OUT:
        parser.error("--silent requires a separate --out path")
    render(None if args.silent else args.audio.expanduser(),args.out)

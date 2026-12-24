"""Sahneler. Her sahnenin sabit bir arka planı (bir kez çizilir) ve hareketli katmanı vardır."""
import math
import random

import skia

from .cizim import (acik, cizgi, cokgen, dolgu, gecis, isik, karistir, koyu, kutu, nesne, oval, yildiz_yolu, yumru,
                    yuvarlat, _ay, _bulut, _gunes)

G, Y = 1920, 1080
PX, PY = 220, 130          # kamera hareketi için kenar payı
ZEMIN = 880                # karakterlerin bastığı çizgi


def tepe(noktalar):
    """Yumuşak tepe silueti."""
    p = skia.Path()
    p.moveTo(-PX, Y + PY)
    p.lineTo(-PX, noktalar[0][1])
    x0, y0 = -PX, noktalar[0][1]
    for x, y in noktalar:
        o = (x0 + x) / 2
        p.cubicTo(o, y0, o, y, x, y)
        x0, y0 = x, y
    p.lineTo(G + PX, y0)
    p.lineTo(G + PX, Y + PY)
    p.close()
    return p


def boyali(c, renk1, renk2):
    c.drawPaint(gecis(renk1, renk2, 0, 760))


def cim(c, r, tohum, y0=800, y1=1080, n=70, cicek=True):
    z = random.Random(tohum)
    for _ in range(n):
        x, y = z.uniform(-PX, G + PX), z.uniform(y0, y1)
        for d in (-9, 0, 9):
            c.drawLine(x + d * 0.5, y, x + d, y - z.uniform(13, 22), cizgi(r, 5))
    if cicek:
        for _ in range(26):
            x, y = z.uniform(-PX, G + PX), z.uniform(y0 + 10, y1)
            k = z.choice(["#ffffff", "#ffd84a", "#ff9ec4", "#c9a7ff"])
            for a in range(5):
                q = math.radians(a * 72)
                oval(c, x + 8 * math.cos(q), y + 8 * math.sin(q), 6.5, 6.5, dolgu(k))
            oval(c, x, y, 5, 5, dolgu("#ffb52e"))


def agac(c, x, y, s=1.0, renk="#4fbf62", elma=False):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    oval(c, 0, 0, 120, 18, dolgu("#1d1838", 34))
    c.drawPath(cokgen((-30, 0), (-20, -190), (20, -190), (32, 0)), yuvarlat("#a5703f", 14))
    c.drawLine(8, -150, 60, -215, cizgi("#a5703f", 20))
    for dx, dy, r in ((-98, -238, 88), (96, -244, 92), (0, -330, 122), (-46, -262, 96), (52, -270, 98)):
        oval(c, dx, dy, r, r * 0.94, dolgu(renk))
    for dx, dy, r in ((-60, -330, 52), (40, -370, 58), (92, -278, 40), (-108, -262, 38)):
        oval(c, dx, dy, r, r * 0.86, dolgu(acik(renk, 0.22), 170))
    if elma:
        for dx, dy in ((-120, -224), (-66, -300), (-8, -240), (30, -330), (108, -222), (76, -300), (-20, -390), (-52, -208)):
            oval(c, dx, dy, 19, 19, isik("#ff8a86", "#ef3b4a", dx - 6, dy - 7, 26))
            c.drawLine(dx, dy - 16, dx + 4, dy - 27, cizgi("#7a4a2a", 5))
    c.restore()


def cit(c, y, renk="#fff6e6"):
    for dy in (-74, -34):
        kutu(c, -PX, y + dy, G + 2 * PX, 17, 6, dolgu(koyu(renk, 0.10)))
    for x in range(-PX, G + PX, 76):
        c.drawPath(cokgen((x, y), (x, y - 104), (x + 21, y - 130), (x + 42, y - 104), (x + 42, y)), yuvarlat(renk, 9))


def bulutlar(c, t, tohum=1, n=5, y0=70, y1=300, renk="#ffffff"):
    z = random.Random(tohum)
    for i in range(n):
        s, y, h = z.uniform(0.9, 1.7), z.uniform(y0, y1), z.uniform(9, 20)
        x = (z.uniform(0, G + 600) + t * h) % (G + 700) - 350
        c.save()
        c.translate(x, y)
        c.scale(s, s)
        _bulut(c, t, renk)
        c.restore()


class Sahne:
    def __init__(self):
        s = skia.Surface(G + 2 * PX, Y + 2 * PY)
        c = s.getCanvas()
        c.translate(PX, PY)
        self.arka(c)
        self.resim = s.makeImageSnapshot()

    def ciz(self, c, t, v):
        c.drawImage(self.resim, -PX, -PY, skia.SamplingOptions(skia.FilterMode.kLinear))
        self.canli(c, t, v)

    def arka(self, c):
        pass

    def canli(self, c, t, v):
        pass

    def on(self, c, t, v):
        """Karakterlerin önünde kalan katman."""


class Cayir(Sahne):
    def arka(self, c):
        boyali(c, "#6ccbff", "#e2f7ff")
        c.drawPath(tepe([(0, 600), (380, 520), (820, 610), (1300, 500), (1920, 590)]), gecis("#b5ecb0", "#9ce09b", 500, 760))
        c.drawPath(tepe([(0, 700), (460, 640), (1000, 700), (1560, 620), (1920, 680)]), gecis("#8edb84", "#76cd73", 620, 860))
        for x, y, s in ((90, 716, 0.62), (330, 690, 0.46), (1640, 690, 0.56), (1850, 712, 0.72)):
            agac(c, x, y, s, "#58c468")
        c.drawPath(tepe([(0, 790), (600, 750), (1240, 795), (1920, 755)]), gecis("#72d070", "#4fb75c", 750, 1080))
        cim(c, "#43a552", 3)

    def canli(self, c, t, v):
        c.save()
        c.translate(1640, 190)
        c.scale(1.35 + 0.04 * v, 1.35 + 0.04 * v)
        _gunes(c, t)
        c.restore()
        bulutlar(c, t, 2)
        for i, r in enumerate(("#c77dff", "#ff9f1c")):
            c.save()
            c.translate(420 + i * 980 + 150 * math.sin(t * 0.5 + i * 2), 470 + 60 * math.sin(t * 1.3 + i))
            c.scale(0.34, 0.34)
            nesne(c, "kelebek", t + i)
            c.restore()


class Oda(Sahne):
    def arka(self, c):
        c.drawPaint(gecis("#ffe9d6", "#ffd9c9", 0, 760))
        for i in range(-3, 28):
            for j in range(9):
                x, y = i * 90 + (45 if j % 2 else 0), 10 + j * 88
                c.save()
                c.translate(x, y)
                c.drawPath(yildiz_yolu(11), dolgu("#ffffff", 120))
                c.restore()
        kutu(c, -PX, 738, G + 2 * PX, 30, 0, dolgu("#fff7ee"))
        c.drawRect(skia.Rect.MakeLTRB(-PX, 766, G + PX, Y + PY), gecis("#e3ad78", "#cf9561", 766, 1100))
        for y in (830, 910, 1010):
            c.drawLine(-PX, y, G + PX, y, cizgi("#bf8450", 4, 140))
        # halı
        oval(c, 960, 935, 760, 118, dolgu("#8fd3ff"))
        oval(c, 960, 935, 660, 96, dolgu("#c4e9ff"))
        oval(c, 960, 935, 560, 76, dolgu("#8fd3ff"))
        # yatak
        kutu(c, -140, 430, 60, 440, 24, dolgu("#a86f43"))
        kutu(c, -100, 640, 520, 170, 34, dolgu("#c98d5a"))
        c.drawPath(yumru(40, 610, 130, 62, 0.8), dolgu("#ffffff"))
        kutu(c, 60, 590, 370, 170, 46, gecis("#7f9bff", "#6a84f0", 590, 760))
        for x, y in ((130, 640), (230, 690), (330, 635), (170, 720), (370, 710)):
            c.save()
            c.translate(x, y)
            c.drawPath(yildiz_yolu(17), dolgu("#ffd84a"))
            c.restore()
        kutu(c, 400, 560, 46, 300, 22, dolgu("#a86f43"))
        # raf
        kutu(c, 1390, 372, 430, 22, 8, dolgu("#b87a4b"))
        x = 1412
        for g, h, r in ((34, 120, "#ff6b7a"), (28, 100, "#ffb52e"), (38, 132, "#4aa8ff"), (26, 108, "#3ecf8e"), (34, 122, "#9b7bff")):
            kutu(c, x, 372 - h, g, h, 6, dolgu(r))
            kutu(c, x, 372 - h + 18, g, 9, 0, dolgu("#ffffff", 150))
            x += g + 5
        c.save()
        c.translate(1712, 318)
        c.scale(0.55, 0.55)
        nesne(c, "bas_ayi", 0)
        c.restore()
        # komodin ve lamba
        kutu(c, 1560, 600, 300, 210, 18, dolgu("#d79c68"))
        for y in (626, 716):
            kutu(c, 1584, y, 252, 74, 12, dolgu("#e6b27f"))
            oval(c, 1710, y + 37, 11, 11, dolgu("#a86f43"))
        kutu(c, 1700, 520, 16, 82, 6, dolgu("#8a5a34"))
        c.drawPath(cokgen((1650, 530), (1766, 530), (1740, 440), (1676, 440)), yuvarlat("#ffd84a", 16))

    def canli(self, c, t, v):
        # pencere
        kutu(c, 700, 90, 520, 430, 34, dolgu("#ffffff"))
        r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(726, 116, 468, 378), 20, 20)
        c.save()
        c.clipRRect(r, True)
        c.drawRect(skia.Rect.MakeXYWH(700, 90, 520, 430), gecis("#7fd3ff", "#e6f8ff", 110, 500))
        c.save()
        c.translate(1040, 240 + 6 * math.sin(t))
        c.scale(0.95 + 0.04 * v, 0.95 + 0.04 * v)
        _gunes(c, t)
        c.restore()
        c.save()
        c.translate(780 + (t * 10) % 520 - 60, 200)
        _bulut(c, t)
        c.restore()
        c.drawPath(tepe([(700, 440), (900, 400), (1220, 450)]), dolgu("#86d97e"))
        c.restore()
        kutu(c, 952, 110, 15, 390, 0, dolgu("#ffffff"))
        kutu(c, 720, 300, 480, 15, 0, dolgu("#ffffff"))
        kutu(c, 640, 66, 640, 18, 9, dolgu("#b87a4b"))
        for s, x in ((-1, 690), (1, 1230)):
            k = 9 * math.sin(t * 1.2 + s)
            p = skia.Path()
            p.moveTo(x - 62, 74)
            p.lineTo(x + 62, 74)
            p.cubicTo(x + 52, 260, x + 40 + k, 420, x + 58 + k, 560)
            p.lineTo(x - 58 + k, 560)
            p.cubicTo(x - 40 + k, 420, x - 52, 260, x - 62, 74)
            p.close()
            c.drawPath(p, dolgu("#ff9eb5"))
            for d in (-26, 0, 26):
                c.drawLine(x + d, 84, x + d + k * 0.8, 552, cizgi("#f584a0", 6))


class Banyo(Sahne):
    def arka(self, c):
        c.drawPaint(gecis("#c8f3f4", "#a8e6ea", 0, 780))
        for i in range(-2, 19):
            for j in range(-2, 7):
                kutu(c, i * 122 + 5, j * 122 + 5, 112, 112, 13, dolgu("#d9f8f8" if (i + j) % 2 else "#c9f1f3"))
        c.drawRect(skia.Rect.MakeLTRB(-PX, 780, G + PX, Y + PY), gecis("#8fc7e8", "#7ab3d8", 780, 1100))
        for i in range(-3, 30):
            c.drawLine(i * 120 - 200, 780, i * 170 - 660, 1210, cizgi("#a9d8f2", 5, 160))
        for y in (850, 950):
            c.drawLine(-PX, y, G + PX, y, cizgi("#a9d8f2", 5, 160))
        # ayna
        oval(c, 960, 320, 300, 232, dolgu("#ffcf7a"))
        oval(c, 960, 320, 272, 206, gecis("#f4fdff", "#c3e8fb", 110, 520))
        for d, w in ((0, 34), (72, 15)):
            c.drawLine(800 + d, 380, 920 + d, 210, cizgi("#ffffff", w, 190))
        # lavabo
        kutu(c, 1380, 560, 470, 36, 16, dolgu("#ffffff"))
        kutu(c, 1410, 590, 410, 210, 20, dolgu("#ffb3c4"))
        for x in (1436, 1626):
            kutu(c, x, 616, 172, 160, 14, dolgu("#ffc9d6"))
            oval(c, x + (146 if x < 1500 else 26), 696, 10, 10, dolgu("#ffffff"))
        c.drawPath(yumru(1615, 556, 142, 34), dolgu("#eef8ff"))
        p = skia.Path()
        p.moveTo(1700, 540)
        p.cubicTo(1700, 452, 1622, 448, 1622, 500)
        c.drawPath(p, cizgi("#9fb4cc", 21))
        # bardak ve macun
        kutu(c, 1440, 484, 62, 76, 12, dolgu("#ffd84a"))
        c.drawLine(1456, 490, 1440, 420, cizgi("#4aa8ff", 11))
        c.drawLine(1484, 490, 1500, 414, cizgi("#3ecf8e", 11))
        # küvet
        kutu(c, -60, 560, 520, 230, 90, gecis("#ffffff", "#e3eef9", 560, 790))
        kutu(c, -90, 540, 580, 42, 20, dolgu("#ffffff"))
        for x, y, r in ((10, 530, 44), (80, 508, 56), (160, 522, 50), (240, 502, 60), (330, 524, 48), (400, 536, 36)):
            oval(c, x, y, r, r * 0.9, isik("#ffffff", "#dff4ff", x - 10, y - 14, r * 1.3))
        c.save()
        c.translate(250, 420)
        c.scale(0.7, 0.7)
        nesne(c, "bas_ordek", 0)
        c.restore()
        kutu(c, 560, 800, 800, 150, 74, dolgu("#ffe08a"))
        kutu(c, 584, 818, 752, 114, 56, dolgu("#ffedb8"))

    def canli(self, c, t, v):
        z = random.Random(5)
        for i in range(16):
            x, h, r = z.uniform(-60, G), z.uniform(36, 90), z.uniform(13, 40)
            y = 900 - (z.uniform(0, 1100) + t * h) % 1100
            x += 26 * math.sin(t * 0.9 + i)
            oval(c, x, y, r, r, isik("#ffffff", "#a9e4ff", x - r * 0.3, y - r * 0.3, r * 1.2, 50, 130))
            oval(c, x, y, r, r, cizgi("#ffffff", 3.5, 220))
            oval(c, x - r * 0.35, y - r * 0.4, r * 0.2, r * 0.14, dolgu("#ffffff"))


class Bahce(Sahne):
    def arka(self, c):
        boyali(c, "#7fd6ff", "#f1fbff")
        c.drawPath(tepe([(0, 620), (500, 560), (1100, 640), (1920, 560)]), gecis("#bfeab0", "#a3dd98", 560, 780))
        for x, s in ((60, 0.5), (420, 0.44), (960, 0.42), (1400, 0.46), (1800, 0.5)):
            agac(c, x, 690, s, "#79cf72", True)
        cit(c, 780)
        c.drawPath(tepe([(0, 772), (700, 752), (1300, 780), (1920, 750)]), gecis("#80d672", "#55b95c", 750, 1080))
        agac(c, 120, 850, 1.55, "#4dbb5e", True)
        agac(c, 1800, 850, 1.55, "#4dbb5e", True)
        cim(c, "#46a854", 8)

    def canli(self, c, t, v):
        c.save()
        c.translate(960, 160)
        c.scale(1.1 + 0.04 * v, 1.1 + 0.04 * v)
        _gunes(c, t)
        c.restore()
        bulutlar(c, t, 7, 4, 90, 250)


class Gece(Sahne):
    def arka(self, c):
        c.drawPaint(gecis("#1f2060", "#6a57b8", 0, 860))
        z = random.Random(12)
        for _ in range(150):
            x, y, r = z.uniform(-PX, G + PX), z.uniform(-PY, 620), z.uniform(1.4, 3.6)
            oval(c, x, y, r, r, dolgu("#fff6d8", z.randint(110, 230)))
        c.drawPath(tepe([(0, 640), (430, 560), (900, 650), (1450, 550), (1920, 630)]), gecis("#4a469c", "#413d90", 560, 780))
        c.drawPath(tepe([(0, 730), (520, 670), (1080, 740), (1640, 660), (1920, 700)]), gecis("#3b3b86", "#34347a", 660, 880))
        for x, s in ((250, 0.75), (1690, 0.9)):
            agac(c, x, 770, s, "#35539a")
        # uyuyan ev
        kutu(c, 1180, 560, 210, 180, 10, dolgu("#5b4c9e"))
        c.drawPath(cokgen((1150, 572), (1285, 460), (1420, 572)), yuvarlat("#7a5bc0", 20))
        for x in (1212, 1308):
            kutu(c, x, 606, 50, 52, 9, dolgu("#ffdf7e"))
        c.drawPath(tepe([(0, 800), (640, 760), (1300, 806), (1920, 764)]), gecis("#3a5a96", "#294479", 760, 1080))
        cim(c, "#466fae", 4, cicek=False)

    def canli(self, c, t, v):
        oval(c, 430, 235, 300, 300, isik("#fff3b0", "#fff3b0", 430, 235, 300, 80, 0))
        c.save()
        c.translate(430, 235 + 8 * math.sin(t * 0.7))
        c.scale(1.55, 1.55)
        _ay(c, t)
        c.restore()
        z = random.Random(4)
        for i in range(17):
            x, y = z.uniform(640, G + 60) if i % 3 else z.uniform(-60, 200), z.uniform(40, 460)
            s = z.uniform(9, 21) * (0.75 + 0.35 * math.sin(t * z.uniform(1.4, 3.2) + i))
            c.save()
            c.translate(x, y)
            c.rotate(10 * math.sin(t + i))
            c.drawPath(yildiz_yolu(s, 0.45), dolgu("#ffe88f"))
            c.restore()
        q = (t % 11) / 1.1
        if q < 1:
            x, y = 1760 - 640 * q, 90 + 230 * q
            c.drawLine(x, y, x + 130, y - 47, cizgi("#ffffff", 5, int(170 * (1 - q))))
            oval(c, x, y, 8, 8, dolgu("#ffffff", int(255 * (1 - q))))
        for i in range(12):
            x, y = z.uniform(0, G) + 50 * math.sin(t * 0.6 + i), z.uniform(620, 900) + 26 * math.sin(t * 0.9 + 2 * i)
            a = int(120 + 110 * math.sin(t * 2.2 + i * 1.7))
            oval(c, x, y, 20, 20, isik("#f9ff9b", "#f9ff9b", x, y, 20, max(0, a), 0))
            oval(c, x, y, 4, 4, dolgu("#fdffd0", max(0, a)))


class Ciftlik(Sahne):
    def arka(self, c):
        boyali(c, "#74cfff", "#fff4dc")
        c.drawPath(tepe([(0, 610), (560, 540), (1200, 620), (1920, 540)]), gecis("#d8e88f", "#c4db78", 540, 780))
        for i in range(9):
            c.drawLine(720 + i * 60, 590 + 4 * i, 560 + i * 130, 790, cizgi("#b0cb65", 9, 170))
        # ahır
        kutu(c, 160, 420, 470, 350, 6, gecis("#e8503f", "#cf4030", 420, 770))
        c.drawPath(cokgen((110, 440), (206, 290), (395, 214), (584, 290), (680, 440)), yuvarlat("#8a3a34", 16))
        c.drawPath(cokgen((176, 436), (236, 320), (395, 258), (554, 320), (614, 436)), yuvarlat("#e8503f", 8))
        kutu(c, 340, 330, 110, 92, 46, dolgu("#fff3df"))
        kutu(c, 358, 346, 74, 60, 30, dolgu("#5e2c2c"))
        kutu(c, 296, 540, 198, 230, 6, dolgu("#fff3df"))
        kutu(c, 312, 556, 166, 214, 4, dolgu("#b7372b"))
        for a, b in (((312, 556), (478, 770)), ((478, 556), (312, 770))):
            c.drawLine(*a, *b, cizgi("#fff3df", 13))
        # silo
        kutu(c, 676, 380, 118, 390, 14, gecis("#e6ecf4", "#c5cfde", 380, 770))
        oval(c, 735, 384, 59, 50, dolgu("#e8503f"))
        # yel değirmeni gövdesi
        c.drawPath(cokgen((1560, 770), (1610, 380), (1690, 380), (1740, 770)), yuvarlat("#fff1d8", 10))
        c.drawPath(cokgen((1590, 392), (1650, 306), (1710, 392)), yuvarlat("#c9643e", 12))
        kutu(c, 1622, 660, 56, 110, 26, dolgu("#a8683a"))
        cit(c, 802, "#ffffff")
        c.drawPath(tepe([(0, 794), (680, 776), (1300, 800), (1920, 772)]), gecis("#8bd66d", "#62bb58", 770, 1080))
        for x, y in ((1330, 790), (1450, 806), (1390, 730)):
            oval(c, x, y, 70, 62, isik("#ffe08a", "#e8b548", x - 20, y - 20, 90))
            oval(c, x, y, 38, 34, cizgi("#cf9a34", 6))
            oval(c, x, y, 15, 13, cizgi("#cf9a34", 6))
        cim(c, "#4fa84c", 6)

    def canli(self, c, t, v):
        c.save()
        c.translate(1090, 150)
        c.scale(1.15 + 0.04 * v, 1.15 + 0.04 * v)
        _gunes(c, t)
        c.restore()
        bulutlar(c, t, 9, 4, 70, 230)
        c.save()
        c.translate(1650, 400)
        c.rotate(t * 34)
        for _ in range(4):
            c.rotate(90)
            c.drawLine(0, 0, 0, -205, cizgi("#a8683a", 11))
            kutu(c, 6, -200, 52, 150, 8, dolgu("#ffffff"))
            for y in (-165, -128, -90):
                c.drawLine(8, y, 54, y, cizgi("#d9c3a4", 5))
        oval(c, 0, 0, 19, 19, dolgu("#8a5a34"))
        c.restore()


class Deniz(Sahne):
    def arka(self, c):
        c.drawPaint(gecis("#3fc6f0", "#1b6fc4", -60, 900))
        c.drawPath(tepe([(0, 700), (420, 620), (900, 720), (1420, 610), (1920, 700)]), dolgu("#2b86cf", 170))
        c.drawPath(tepe([(0, 800), (560, 768), (1240, 806), (1920, 762)]), gecis("#ffe3a3", "#f2c878", 760, 1080))
        z = random.Random(3)
        for _ in range(60):
            x, y = z.uniform(-PX, G + PX), z.uniform(830, 1080)
            oval(c, x, y, z.uniform(3, 9), z.uniform(2, 5), dolgu("#e0b062", 170))
        for x, y, r in ((180, 812, "#ff7f8f"), (1700, 806, "#ff9f5a"), (1480, 836, "#c77dff")):
            for a, u in ((-46, 120), (-18, 165), (12, 150), (40, 112)):
                q = math.radians(a)
                c.drawLine(x, y, x + u * math.sin(q), y - u * math.cos(q), cizgi(r, 32))
                oval(c, x + u * math.sin(q), y - u * math.cos(q), 22, 22, dolgu(acik(r, 0.25)))
        for x, y in ((420, 930), (1330, 960)):
            c.save()
            c.translate(x, y)
            c.drawPath(yildiz_yolu(40, 0.5), yuvarlat("#ff8a5c", 14))
            c.restore()

    def canli(self, c, t, v):
        for i in range(6):
            x = 80 + i * 360 + 50 * math.sin(t * 0.35 + i)
            c.drawPath(cokgen((x, -PY), (x + 120, -PY), (x + 330, 900), (x + 40, 900)), gecis("#ffffff", "#ffffff", 0, 800, 0) if i % 2 else dolgu("#ffffff", 20))
        for x, n, r in ((60, 7, "#3fc98a"), (330, 5, "#2fae78"), (1590, 6, "#3fc98a"), (1850, 8, "#2fae78")):
            p = skia.Path()
            p.moveTo(x, 830)
            for k in range(1, n + 1):
                p.quadTo(x + (24 if k % 2 else -24) + 12 * math.sin(t * 1.6 + k * 0.7), 830 - k * 44 + 22,
                         x + 16 * math.sin(t * 1.6 + k * 0.7), 830 - k * 44)
            c.drawPath(p, cizgi(r, 25))
        z = random.Random(6)
        for i, r in enumerate(("#ff8a2b", "#ffd84a", "#ff7fb8", "#7df0c8", "#c77dff", "#ff8a2b")):
            h, y, s = z.uniform(50, 110), z.uniform(120, 600), z.uniform(0.45, 0.8)
            x = G + 200 - (z.uniform(0, G) + t * h) % (G + 400)
            c.save()
            c.translate(x, y + 22 * math.sin(t * 1.5 + i))
            c.scale(s, s)
            from .cizim import _balik
            _balik(c, t + i, r)
            c.restore()
        for i in range(24):
            x, h, r = z.uniform(-40, G + 40), z.uniform(60, 140), z.uniform(5, 17)
            y = 950 - (z.uniform(0, 1100) + t * h) % 1100
            oval(c, x + 14 * math.sin(t * 2 + i), y, r, r, dolgu("#ffffff", 60))
            oval(c, x + 14 * math.sin(t * 2 + i), y, r, r, cizgi("#ffffff", 3, 190))


class Sehir(Sahne):
    def arka(self, c):
        boyali(c, "#7dd3ff", "#fdf3e4")
        z = random.Random(21)
        x = -PX
        while x < G + PX:
            g = z.randint(110, 180)
            h = z.randint(200, 390)
            kutu(c, x, 740 - h, g - 8, h, 12, dolgu("#bfe0f2"))
            x += g
        x, i = -PX + 20, 0
        renkler = ["#ff8f7d", "#ffd06b", "#8fd9a8", "#9db8ff", "#ffb0cf", "#c5a7ff"]
        while x < G + PX:
            g, h, r = z.randint(190, 260), z.randint(230, 370), renkler[i % 6]
            kutu(c, x, 780 - h, g, h, 8, dolgu(r))
            if i % 2:
                c.drawPath(cokgen((x - 14, 786 - h), (x + g / 2, 690 - h), (x + g + 14, 786 - h)), yuvarlat(koyu(r, 0.25), 14))
            else:
                kutu(c, x - 10, 766 - h, g + 20, 26, 9, dolgu(koyu(r, 0.2)))
            for yy in range(int(806 - h), 640, 86):
                for k in range(2):
                    kutu(c, x + 30 + k * (g - 112), yy, 52, 56, 8, dolgu("#fffbe6"))
                    kutu(c, x + 36 + k * (g - 112), yy + 6, 40, 44, 5, dolgu("#9fe0ff"))
            kutu(c, x + g / 2 - 26, 690, 52, 92, 12, dolgu(koyu(r, 0.4)))
            x += g + 26
            i += 1
        c.drawRect(skia.Rect.MakeLTRB(-PX, 776, G + PX, 830), dolgu("#dfe3ee"))
        c.drawRect(skia.Rect.MakeLTRB(-PX, 826, G + PX, Y + PY), gecis("#7c84a0", "#69708b", 826, 1100))
        kutu(c, -PX, 820, G + 2 * PX, 12, 0, dolgu("#f6f7fb"))
        for x in range(-PX, G + PX, 190):
            kutu(c, x, 962, 108, 16, 8, dolgu("#ffffff", 210))

    def canli(self, c, t, v):
        c.save()
        c.translate(300, 150)
        _gunes(c, t)
        c.restore()
        bulutlar(c, t, 5, 5, 60, 220)
        for i, (ad, h, s) in enumerate((("araba", 170, 0.95), ("otobus", 120, 1.2), ("araba", 210, 0.9))):
            x = (i * 900 + t * h) % (G + 900) - 450
            c.save()
            c.translate(x, 800 - 40 * s + 4 * math.sin(t * 12 + i))
            c.scale(s, s)
            nesne(c, ad, t)
            c.restore()
        kutu(c, 1756, 420, 17, 400, 6, dolgu("#4c5270"))
        kutu(c, 1724, 300, 82, 200, 24, dolgu("#3a3f5a"))
        f = int(t / 2.5) % 3
        for i, r in enumerate(("#ff4d57", "#ffd22e", "#3ddc74")):
            oval(c, 1765, 338 + i * 62, 23, 23, dolgu(r if i == f else koyu(r, 0.68)))


class Kis(Sahne):
    def arka(self, c):
        boyali(c, "#8fc9f5", "#f3f9ff")
        c.drawPath(tepe([(0, 590), (420, 480), (900, 610), (1420, 470), (1920, 580)]), gecis("#dcebfb", "#c9def5", 480, 760))
        c.drawPath(tepe([(0, 700), (560, 640), (1160, 710), (1920, 640)]), gecis("#eff6ff", "#dbe9fa", 640, 860))
        for x, y, s in ((70, 770, 1.15), (310, 740, 0.8), (1590, 742, 0.85), (1840, 780, 1.25)):
            kutu(c, x - 15 * s, y - 50 * s, 30 * s, 56 * s, 6, dolgu("#96683f"))
            for i in range(3):
                q, yy = (125 - i * 27) * s, y - (40 + i * 82) * s
                c.drawPath(cokgen((x - q, yy), (x, yy - 145 * s), (x + q, yy)), yuvarlat("#3f9b77", 18 * s))
                c.drawPath(cokgen((x - q * 0.45, yy - 80 * s), (x, yy - 145 * s), (x + q * 0.45, yy - 80 * s)), yuvarlat("#ffffff", 14 * s))
        c.drawPath(tepe([(0, 792), (640, 756), (1300, 800), (1920, 760)]), gecis("#ffffff", "#dfeaf9", 756, 1080))
        c.save()
        c.translate(480, 690)
        c.scale(1.25, 1.25)
        nesne(c, "kardanadam", 0)
        c.restore()

    def on(self, c, t, v):
        z = random.Random(9)
        for i in range(90):
            h, r = z.uniform(60, 150), z.uniform(3.5, 9)
            x = (z.uniform(0, G) + 34 * math.sin(t * 0.8 + i)) % G
            y = (z.uniform(0, 1100) + t * h) % 1120 - 20
            oval(c, x, y, r, r, dolgu("#ffffff", 225))


class Disko(Sahne):
    """Nakaratlarda kullanılan renkli gösteri sahnesi."""

    RENK = ["#ff7f8f", "#ffb45a", "#ffe07a", "#8fe3a2", "#7fc8ff", "#b99bff"]

    def arka(self, c):
        c.drawPaint(dolgu("#ffd9ec"))

    def canli(self, c, t, v):
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(-PX, -PY, G + PX, 800))
        for i in range(24):
            a0, a1 = math.radians(i * 15 + t * 5), math.radians((i + 1) * 15 + t * 5 + 0.3)
            c.drawPath(cokgen((960, 560), (960 + 1700 * math.cos(a0), 560 + 1700 * math.sin(a0)),
                              (960 + 1700 * math.cos(a1), 560 + 1700 * math.sin(a1))), dolgu(acik(self.RENK[i % 6], 0.35)))
        c.restore()
        oval(c, 960, 560, 520 + 26 * v, 520 + 26 * v, isik("#ffffff", "#ffffff", 960, 560, 560, 190, 0))
        c.drawRect(skia.Rect.MakeLTRB(-PX, 790, G + PX, Y + PY), gecis("#a986ff", "#7e5fe0", 790, 1080))
        kutu(c, -PX, 782, G + 2 * PX, 22, 0, dolgu("#ffd84a"))
        for i in range(-3, 26):
            yan = (i + int(t * 3)) % 3 == 0
            oval(c, i * 88, 793, 10, 10, dolgu("#ffffff" if yan else "#ffb52e"))
        oval(c, 960, 925, 820, 90, dolgu("#c3a9ff", 150))
        for i, r in enumerate(self.RENK + self.RENK[:4]):
            x = -60 + i * 226
            y = 190 + 46 * math.sin(t * 1.1 + i * 1.9) + (330 if 2 < i < 7 else 120) * 0
            c.save()
            c.translate(x, y - (70 if 3 <= i <= 6 else 0))
            c.scale(0.82, 0.82)
            from .cizim import _balon
            _balon(c, t, koyu(r, 0.06))
            c.restore()

    def on(self, c, t, v):
        z = random.Random(31)
        for i in range(46):
            h, r = z.uniform(70, 150), self.RENK[i % 6]
            x = (z.uniform(0, G) + 40 * math.sin(t + i)) % G
            y = (z.uniform(0, 1100) + t * h) % 1120 - 20
            c.save()
            c.translate(x, y)
            c.rotate(t * 160 + i * 40)
            c.scale(1, 0.35 + 0.65 * abs(math.sin(t * 3 + i)))
            kutu(c, -9, -6, 18, 12, 3, dolgu(koyu(r, 0.05)))
            c.restore()


class Uzay(Sahne):
    def arka(self, c):
        c.drawPaint(gecis("#191347", "#5b2f8f", 0, 900))
        z = random.Random(77)
        for _ in range(230):
            x, y, r = z.uniform(-PX, G + PX), z.uniform(-PY, 800), z.uniform(1.2, 4)
            oval(c, x, y, r, r, dolgu(z.choice(["#ffffff", "#ffe9a8", "#a8e3ff"]), z.randint(120, 240)))
        for x, y, r, r1, r2 in ((330, 260, 130, "#ffc07a", "#f07a4f"), (1650, 200, 92, "#9ff0df", "#36b5b0"), (1240, 330, 48, "#ffb3dd", "#e45fa8")):
            oval(c, x, y, r, r, isik(r1, r2, x - r * 0.35, y - r * 0.4, r * 1.5))
        c.save()
        c.translate(330, 260)
        c.rotate(-16)
        oval(c, 0, 14, 218, 40, cizgi("#ffe3b0", 17))
        c.clipRect(skia.Rect.MakeLTRB(-140, -140, 140, 10))
        oval(c, 0, 0, 130, 130, isik("#ffc07a", "#f07a4f", -45, -52, 195))
        c.restore()
        c.drawPath(tepe([(0, 800), (560, 752), (1240, 806), (1920, 756)]), gecis("#d9c8ff", "#a78fe0", 752, 1080))
        for x, y, r in ((260, 900, 70), (980, 1000, 96), (1590, 880, 80), (640, 850, 40), (1290, 850, 34)):
            oval(c, x, y, r, r * 0.32, dolgu("#927ad0"))
            oval(c, x, y + r * 0.06, r * 0.86, r * 0.24, dolgu("#7f68bd"))

    def canli(self, c, t, v):
        q = (t * 0.06) % 1
        c.save()
        c.translate(-200 + 2400 * q, 520 - 420 * q)
        c.rotate(74)
        a = 14 * math.sin(t * 25)
        c.drawPath(cokgen((-24, 80), (0, 160 + a), (24, 80)), yuvarlat("#ff9f1c", 12))
        for s in (-1, 1):
            c.drawPath(cokgen((s * 30, 20), (s * 74, 88), (s * 30, 80)), yuvarlat("#ff5d6c", 12))
        c.drawPath(yumru(0, 0, 46, 100, 0.5), dolgu("#ffffff"))
        oval(c, 0, -20, 22, 22, dolgu("#4aa8ff"))
        oval(c, 0, -20, 22, 22, cizgi("#ff5d6c", 8))
        c.restore()
        z = random.Random(4)
        for i in range(14):
            x, y = z.uniform(0, G), z.uniform(40, 520)
            s = z.uniform(9, 18) * (0.7 + 0.4 * math.sin(t * 2.4 + i * 1.3))
            c.save()
            c.translate(x, y)
            c.drawPath(yildiz_yolu(s, 0.42, 4), dolgu("#fff3c4"))
            c.restore()


SAHNELER = {"cayir": Cayir, "oda": Oda, "banyo": Banyo, "bahce": Bahce, "gece": Gece, "ciftlik": Ciftlik, "deniz": Deniz,
            "sehir": Sehir, "kis": Kis, "disko": Disko, "uzay": Uzay}
_bellek = {}


def sahne(ad):
    if ad not in _bellek:
        if len(_bellek) >= 3:
            _bellek.pop(next(iter(_bellek)))
        _bellek[ad] = SAHNELER[ad]()
    return _bellek[ad]

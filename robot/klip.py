"""Şarkıyı animasyonlu klibe çevirir: dans, dudak eşlemesi, sözler, sahne ve kamera."""
import bisect
import math
import random
import subprocess

import skia

from .cizim import Poz, dolgu, isik, karakter_ciz, nesne, oval, yazi, yazi_gen, kutu, koyu, NESNELER, SAYI_RENK
from .ortam import FFMPEG
from .sahneler import G, Y, ZEMIN, sahne
from .sozler import hece_agzi, hecele, kelime_hareketi, kelime_nesnesi, sayi_oku

FPS = 25
SAYI_AD = ["", "BİR", "İKİ", "ÜÇ", "DÖRT", "BEŞ", "ALTI", "YEDİ", "SEKİZ", "DOKUZ", "ON"]
GECIT = 10.0                # bir geçidin süresi
SOZ_RENK = ["#ffd84a", "#7df0c8", "#ff9ec4", "#8fdcff"]


def yumusak(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def esnek(x):
    """Zıplayarak büyüme."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    return 1 - math.exp(-6 * x) * math.cos(11 * x)


class Yazici:
    """Kareleri ffmpeg'e akıtır."""

    def __init__(self, yol):
        self.yuzey = skia.Surface(G, Y)
        self.s = subprocess.Popen(
            [FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra" if self.yuzey.imageInfo().colorType() == skia.kBGRA_8888_ColorType else "rgba",
             "-s", f"{G}x{Y}", "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "veryfast", "-tune", "animation",
             "-crf", "19", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
             "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-g", str(FPS * 2), str(yol)], stdin=subprocess.PIPE)

    def kare(self):
        self.s.stdin.write(self.yuzey.makeImageSnapshot().tobytes())

    def bitir(self):
        self.s.stdin.close()
        if self.s.wait():
            raise RuntimeError("ffmpeg video yazamadı")


def iris(c, o, renk="#2b2140"):
    """o=1 tamamen açık, 0 kapalı daire geçişi."""
    if o >= 1:
        return
    p = skia.Path()
    p.addRect(skia.Rect.MakeWH(G, Y))
    p.addCircle(G / 2, 520, max(0.1, 1160 * yumusak(o)))
    p.setFillType(skia.PathFillType.kEvenOdd)
    c.drawPath(p, dolgu(renk))


def afis(c, m, y, boy, renk, o, alt=None):
    """Renkli hap içinde başlık. o: 0-1 giriş."""
    s = esnek(o)
    if s <= 0.01:
        return
    boy = min(boy, boy * 1400 / max(1, yazi_gen(m, boy)))
    g = yazi_gen(m, boy) + 150
    c.save()
    c.translate(G / 2, y)
    c.scale(s, s)
    kutu(c, -g / 2 + 5, -boy * 0.80 + 12, g, boy * 1.5, boy * 0.75, dolgu("#2b2140", 70))
    kutu(c, -g / 2 - 9, -boy * 0.80 - 9, g + 18, boy * 1.5 + 18, boy * 0.82, dolgu("#ffffff"))
    kutu(c, -g / 2, -boy * 0.80, g, boy * 1.5, boy * 0.75, dolgu(renk))
    yazi(c, m, 0, boy * 0.30, boy, "#ffffff", koyu(renk, 0.45), boy * 0.12)
    c.restore()


class Oyuncu:
    """Bir karakterin hareket durumu; pozlar yumuşatılarak akar."""

    def __init__(self, ad, x, y, olcek, i):
        self.ad, self.x, self.y, self.olcek, self.i = ad, x, y, olcek, i
        self.z = random.Random(ad)
        self.kol = [22.0, 18.0, 22.0, 18.0]
        self.kirp, self.sonraki = 0.0, 1.0 + self.z.random() * 2
        self.d = dict(yat=0.0, bas=0.0, ezil=0.0, zipla=0.0, acik=0.0)
        self.donus = 1.0

    def guncelle(self, t, vurus, hareket, h_t, agiz, acik, gece):
        i, sn = self.i, math.sin
        f = vurus % 1
        p = Poz()
        dp = math.pi * vurus
        yavas = 0.45 if gece else 1.0
        # temel dans
        ezil = 0.42 * math.cos(2 * math.pi * f) * yavas
        yat = 3.6 * sn(dp + i * 0.9) * yavas
        bas = 6 * sn(dp + 0.5 + i * 1.3) * yavas
        ziplama = 0.0
        q = sn(dp + i * 1.6) * yavas
        stil = (i + int(vurus // 16)) % 3
        kol = {0: [30 + 20 * q, 26, 30 - 20 * q, 26], 1: [42 + 8 * q, 88 + 20 * q, 42 - 8 * q, 88 - 20 * q],
               2: [58 + 36 * q, 30, 58 - 36 * q, 30]}[stil]
        goz, el, donus = "acik", "", 1.0
        if gece:
            goz = "kapali" if (t * 0.32 + i * 0.37) % 1 < 0.45 else "acik"
            kol = [24 + 8 * q, 20, 24 - 8 * q, 20]
        if hareket == "zipla":
            ziplama = 118 * abs(sn(math.pi * f))
            ezil = 0.7 * (1 - 2.2 * abs(sn(math.pi * f)))
            kol = [100 + 26 * sn(math.pi * f), 14] * 2
            goz = "mutlu"
        elif hareket == "kaldir":
            kol, ezil = [132 + 7 * q, 8, 132 - 7 * q, 8], -0.45 + 0.15 * math.cos(2 * math.pi * f)
        elif hareket == "sallan":
            yat, bas, kol = 13 * sn(dp), 9 * sn(dp), [82 + 22 * q, 10, 82 - 22 * q, 10]
        elif hareket == "alkis":
            a = -58 - 46 * max(0.0, math.cos(2 * math.pi * f))
            kol, goz = [22, a, 22, a], "mutlu"
        elif hareket == "fircala":
            u = sn(t * 17)
            kol, el, bas = [26, 20, 57 + 5 * u, 113 - 5 * u], "firca", 3 * sn(dp)
            agiz, acik = "i", 0.95
        elif hareket == "ufle":
            kol, goz, bas, yat = [20, 34, 20, 34], "kapali", 5, 4 + 2 * sn(t * 5)
            agiz, acik = "u", 0.75
        elif hareket == "burun":
            kol = [26, 20, 57, 113 + 3 * sn(t * 9)]
        elif hareket == "uyu":
            goz, yat, bas = "kapali", 2.5 * sn(dp / 2), 12 + 3 * sn(dp / 2)
            kol = [14, -52, 14, -52]
        elif hareket == "yika":
            u = sn(t * 13)
            kol, goz = [48 + 6 * u, 118, 48 - 6 * u, 118], "kapali"
        elif hareket == "don":
            donus = math.cos(2 * math.pi * min(1.0, h_t / 1.1) * 1.0)
            kol = [84, 8, 84, 8]
        elif hareket == "kos":
            p.ayak = sn(2 * dp)
            ziplama = 14 * abs(sn(2 * dp))
            kol = [34 + 34 * sn(2 * dp), 62, 34 - 34 * sn(2 * dp), 62]
        elif hareket == "uc":
            k = sn(2 * dp)
            kol, ziplama = [88 + 34 * k, 10 * k, 88 + 34 * k, 10 * k], 46 + 24 * sn(dp)
        elif hareket == "saril":
            kol, goz, bas = [26, -92, 26, -92], "mutlu", 8 * sn(dp)
        elif hareket == "elsalla":
            kol, goz = [26 + 8 * q, 22, 122, 14 + 24 * sn(t * 11)], "mutlu"
        elif hareket == "mutlu":
            goz, bas = "mutlu", 10 * sn(dp)
        h = 1 - math.exp(-15 / FPS)
        self.kol = [a + (b - a) * h for a, b in zip(self.kol, kol)]
        for ad, hedef, hiz in (("yat", yat, 13), ("bas", bas, 11), ("ezil", ezil, 24), ("zipla", ziplama, 30), ("acik", acik, 26)):
            self.d[ad] += (hedef - self.d[ad]) * (1 - math.exp(-hiz / FPS))
        self.donus += (donus - self.donus) * (0.6 if hareket == "don" else 0.4)
        if t > self.sonraki:
            self.sonraki = t + 2.2 + 2.6 * self.z.random()
            self.kb = t
        kb = t - getattr(self, "kb", -9)
        p.kirp = max(0.0, 1 - abs(kb - 0.08) / 0.08) if kb < 0.16 else 0.0
        p.kol, p.goz, p.el, p.agiz, p.acik = self.kol, goz, el, agiz, self.d["acik"]
        p.yat, p.bas, p.ezil, p.zipla = self.d["yat"], self.d["bas"], self.d["ezil"], self.d["zipla"]
        p.kulak = -self.d["yat"] * 1.6 + 7 * sn(dp + i) * yavas - (self.d["zipla"] * 0.05)
        p.bak = (0.5 * sn(t * 0.7 + i), 0.0)
        return p

    def ciz(self, c, p):
        c.save()
        s = self.donus
        c.translate(self.x, 0)
        c.scale(s if abs(s) > 0.06 else 0.06, 1)
        karakter_ciz(c, self.ad, 0, self.y, self.olcek, p)
        c.restore()


def yerlesim(ekip):
    """Şarkıcı ortada, arkadaşlar yanlarda."""
    n = len(ekip)
    yer = {1: [], 2: [(1430, 0.86)], 3: [(490, 0.86), (1430, 0.86)], 4: [(560, 0.84), (1360, 0.84), (190, 0.76)],
           5: [(590, 0.82), (1330, 0.82), (215, 0.74), (1705, 0.74)]}[min(5, max(1, n))]
    o = [Oyuncu(ekip[0], 960 if n != 2 else 640, ZEMIN + 6, 0.97, 0)]
    for i, (x, s) in enumerate(yer, 1):
        o.append(Oyuncu(ekip[i], x, ZEMIN - 24 - (22 if s < 0.8 else 0), s, i))
    return o


# Sahnenin kendisinde zaten çizili olanlar; üstüne ikincisi konmaz.
SAHNEDE_VAR = {"gece": ("ay", "yildiz"), "cayir": ("gunes", "bulut"), "bahce": ("gunes", "agac"), "ciftlik": ("gunes",),
               "kis": ("kar",), "sehir": ("gunes",), "oda": ("yastik",), "disko": ("balon",)}


class Klip:
    def __init__(self, sarki, satirlar, vuruslar, sure, renk, nesneler=None, konuklar=()):
        self.ek = nesneler or {}
        self.konuklar = list(konuklar)
        self.q, self.s, self.v, self.sure, self.renk = sarki, satirlar, vuruslar, sure, renk
        self.oyuncular = yerlesim([sarki["bas"], *sarki["ekip"]][:5])
        self.gece = all(b["sahne"] in ("gece",) for b in sarki["bolumler"])
        # bölüm sınırları
        self.bolum = []
        for b in range(len(sarki["bolumler"])):
            ilk = next(s for s in satirlar if s["bolum"] == b)
            self.bolum.append(0.0 if b == 0 else max(self.bolum[-1] + 0.5, ilk["bas"] - 0.45))
        self.heceler = self._heceler()
        self.olay, self.sayim = self._olaylar()
        self.kam = [960.0, 540.0, 1.0]
        self.ilk_soz = satirlar[0]["bas"]
        # sözsüz yerlerde konunun nesneleri arkadan geçit yapar
        self.gecit, uc = [], [(0.0, satirlar[0]["bas"])] + [(a["son"], b["bas"]) for a, b in zip(satirlar, satirlar[1:])] + [(satirlar[-1]["son"], sure)]
        for a, b in uc if self.konuklar else []:
            if b - a > 3.5 and (not self.gecit or a - self.gecit[-1] > GECIT):
                self.gecit.append(a + 0.4)

    def _heceler(self):
        h = []
        for s in self.s:
            for k, a, b in s["k"]:
                p = hecele(k)
                for i, x in enumerate(p):
                    h.append((a + (b - a) * i / len(p), a + (b - a) * (i + 1) / len(p), hece_agzi(x)))
        return h

    def _olaylar(self):
        """Söylenen kelimeye göre beliren nesneler ve sayma sahneleri."""
        olay, sayim, yer = [], [], 0
        say = self.ek.get(self.q.get("say"), self.q.get("say"))
        for s in self.s:
            kel, sayilan = [k[0] for k in s["k"]], set()
            for j, (k, a, b) in enumerate(s["k"]):
                sayi = sayi_oku(kel, j, self.ek) if say else None
                if sayi:
                    n, nes, yeri = sayi
                    nes = nes or say
                    sayilan.add(yeri)
                    o = sayim[-1] if sayim and sayim[-1]["satir"] is s and sayim[-1]["nes"] == nes else None
                    geri = bool(o and o["n"] == n + 1)              # beş, dört, üç...
                    sayim.append(dict(n=n, nes=nes, bas=a, son=s["son"] + 1.6, satir=s, geri=geri,
                                      ust=o["ust"] if geri else n, devam=bool(o and o["n"] == n - 1)))
                    continue
                if j in sayilan:
                    continue
                if sayim and sayim[-1]["geri"] and sayim[-1]["n"] == 1 and kelime_hareketi(k) == "ufle":
                    sayim.append(dict(sayim[-1], n=0, bas=a, son=s["son"] + 0.8, satir=s))      # hepsi söndü
                ad = kelime_nesnesi(k, self.ek)
                sn = self.q["bolumler"][s["bolum"]]["sahne"]
                if not ad or (say and ad == say) or ad in SAHNEDE_VAR.get(sn, ()):
                    continue
                var = next((o for o in olay if o["ad"] == ad and a - o["vur"][-1] < 5.0 and o["son"] > a - 0.4), None)
                if var:
                    var["vur"].append(a)
                    var["son"] = max(var["son"], s["son"] + 0.7, a + 2.4)
                else:
                    yer += sn == "gece" and yer % 4 == 0        # sol üstte ay var
                    olay.append(dict(ad=ad, bas=a - 0.05, son=max(s["son"] + 0.7, a + 2.6), vur=[a], yer=yer % 4))
                    yer += 1
        for i, a in enumerate(sayim[:-1]):
            a["son"] = min(a["son"], sayim[i + 1]["bas"])
        return olay, sayim

    def vurus_no(self, t):
        i = max(0, min(len(self.v) - 2, bisect.bisect_right(self.v, t) - 1))
        return i + (t - self.v[i]) / (self.v[i + 1] - self.v[i])

    def satir(self, t):
        """Ekranda durması gereken satır."""
        for i, s in enumerate(self.s):
            bas = s["bas"] - 0.7
            if i:
                bas = max(bas, min(self.s[i - 1]["son"] + 0.12, s["bas"] - 0.12))
            son = s["son"] + 0.9
            if i + 1 < len(self.s):
                n = self.s[i + 1]
                son = min(son, max(n["bas"] - 0.7, min(s["son"] + 0.12, n["bas"] - 0.12)))
            if bas <= t < son:
                return i, s, bas, son
        return None

    def agiz(self, t):
        for a, b, tur in self.heceler:
            if a - 0.02 <= t < b:
                q = max(0.0, (t - a) / max(0.05, b - a))
                return tur, 0.35 + 0.65 * math.sin(math.pi * min(1, q * 0.9 + 0.1)) ** 0.6
        return "kapali", 0.0

    def hareket(self, t):
        """(hareket, başladığından beri geçen süre)"""
        for i, s in enumerate(self.s):
            bitis = self.s[i + 1]["bas"] - 0.25 if i + 1 < len(self.s) else s["son"] + 1.0
            bitis = min(bitis, s["son"] + 1.6)
            if s["bas"] - 0.15 <= t < bitis:
                son = None
                for k, a, b in s["k"]:
                    h = kelime_hareketi(k)
                    if h and (son is None or t >= a - 0.12):
                        son = (h, t - a)
                return son or (None, 0)
        # sözsüz yer: dört vuruşta bir değişen dans
        if self.gece or t > self.sure - 1.5:
            return None, 0
        vn = self.vurus_no(t)
        return ("sallan", "zipla", "alkis", "don")[int(vn // 4) % 4], (vn % 4) * 60 / self.q["bpm"]

    def kare(self, c, t):
        b = bisect.bisect_right(self.bolum, t) - 1
        nakarat = self.q["bolumler"][b]["tur"] == "nakarat"
        vn = self.vurus_no(t)
        v = math.exp(-4.5 * (vn % 1))
        st = self.satir(t)
        har, ht = self.hareket(t)
        tur, acik = self.agiz(t)
        # sayım varsa geniş plan; yoksa satırlara göre yakın/geniş plan
        say = next((s for s in self.sayim if s["bas"] - 0.05 <= t < s["son"]), None)
        i = st[0] if st else 0
        hedef = [960, 540, 1.0]
        if not say and st and not nakarat and len(self.oyuncular) > 1:
            hedef = [[960, 540, 1.0], [self.oyuncular[0].x, 505, 1.26], [900, 530, 1.08], [1010, 530, 1.10]][i % 4]
        elif nakarat and not say:
            hedef = [960 + 26 * math.sin(vn * math.pi / 8), 535, 1.045]
        elif say:
            hedef = [960, 500, 0.86]                     # üstte sayma ekranına yer aç
        h = 1 - math.exp(-2.6 / FPS)
        self.kam = [a + (q - a) * h for a, q in zip(self.kam, hedef)]

        def cizdir(bn):
            sh = sahne(self.q["bolumler"][bn]["sahne"])
            c.save()
            kx, ky, z = self.kam
            c.translate(G / 2, Y / 2)
            c.scale(z, z)
            c.translate(-kx, -ky)
            sh.ciz(c, t, v)
            self.gecit_ciz(c, t, vn)
            sira = sorted(self.oyuncular, key=lambda o: o.y)
            for o in sira:
                o.ciz(c, self.pozlar[o.i])
            sh.on(c, t, v)
            c.restore()

        gece = self.q["bolumler"][b]["sahne"] == "gece"
        self.pozlar = {}
        for o in self.oyuncular:
            if o.i == 0 or nakarat:
                a, k = tur, acik
            else:
                a, k = "kapali", 0.0
            # arkadaşlar hareketi yarım vuruş arkadan taklit eder
            self.pozlar[o.i] = o.guncelle(t, vn - 0.06 * o.i, har if (o.i == 0 or nakarat or ht > 0.25) else None, ht, a, k, gece)
        gec = t - self.bolum[b]
        if b and gec < 0.6 and self.q["bolumler"][b]["sahne"] != self.q["bolumler"][b - 1]["sahne"]:
            cizdir(b - 1)
            p = skia.Path()
            p.addCircle(G / 2, 560, 1220 * yumusak(gec / 0.6))
            c.save()
            c.clipPath(p, True)
            cizdir(b)
            c.restore()
        else:
            cizdir(b)
        if say:
            self.say_ciz(c, t, say)
        else:
            self.nesneler(c, t, vn)
        # şarkı adı, sözler başlamadan
        bitis = min(5.0, self.ilk_soz - 0.8)
        if bitis > 1.2 and t < bitis + 0.4:
            afis(c, self.q["ad"], 985, 92, self.renk, (t - 0.5) / 0.7 if t < bitis else (1 - (t - bitis) / 0.25) * 0.3)
        elif st:
            self.soz(c, t, st)

    def gecit_ciz(self, c, t, vn):
        bas = next((a for a in self.gecit if a <= t < a + GECIT), None)
        if bas is None:
            return
        for i in range(3):
            x = G + 260 + i * 460 - (t - bas) / GECIT * (G + 520 + 920)       # emoji hayvanlar sola bakar
            if -260 < x < G + 260:
                h = abs(math.sin(math.pi * vn + i * 1.1))
                oval(c, x, ZEMIN - 78, 120 - 26 * h, 17, dolgu("#1d3b2a", 60))
                c.save()
                c.translate(x, ZEMIN - 225 - 46 * h)
                c.rotate(5 * math.sin(math.pi * vn + i))
                c.scale(1.28, 1.28)
                nesne(c, self.konuklar[i % len(self.konuklar)], t + i)
                c.restore()

    def nesneler(self, c, t, vn):
        yerler = [(300, 285), (1620, 285), (215, 600), (1705, 600)]
        for o in self.olay:
            if not o["bas"] <= t < o["son"]:
                continue
            s = esnek((t - o["bas"]) / 0.55)
            if t > o["son"] - 0.25:
                s = yumusak((o["son"] - t) / 0.25)
            son = max((q for q in o["vur"] if q <= t), default=o["bas"])
            s *= 1.3 if o["ad"] in self.ek.values() else 1.0
            s *= 1.12 + 0.22 * math.exp(-7 * (t - son)) * (len(o["vur"]) > 1)
            x, y = yerler[o["yer"]]
            c.save()
            c.translate(x, y + 12 * math.sin(t * 2.6 + o["yer"]))
            c.rotate(5 * math.sin(math.pi * vn))
            c.scale(s, s)
            oval(c, 0, 0, 190, 190, isik("#ffffff", "#ffffff", 0, 0, 190, 190, 0))
            nesne(c, o["ad"], t)
            c.restore()

    def say_ciz(self, c, t, s):
        """Sayma ekranı: solda büyük rakam ve adı, sağda tek tek beliren o kadar nesne."""
        n, ust, nes = s["n"], s["ust"], s["nes"]
        if n:
            o = esnek((t - s["bas"]) / 0.45)
            c.save()
            c.translate(215, 165)
            c.scale(1.45 * o, 1.45 * o)
            c.rotate(5 * math.sin(t * 5))
            nesne(c, f"sayi_{n}", t)
            c.restore()
            yazi(c, SAYI_AD[n], 215, 398, 88 * min(1, max(0.01, o)), SAYI_RENK[(n - 1) % 10], "#ffffff", 20)
        if nes == "parmak" and n <= 5:
            z = 1.35 * (1 + 0.16 * math.exp(-6 * (t - s["bas"])))
            c.save()
            c.translate(1010, 190)
            c.scale(z, z)
            oval(c, 0, 0, 190, 170, isik("#ffffff", "#ffffff", 0, 0, 185, 215, 0))
            nesne(c, f"parmak_{n}", t)
            c.restore()
            return
        mumlu = nes == "mum"
        ara = min(150 if mumlu else 232, 1240 / ust)
        z = (0.98 if mumlu else 1.08) * min(1, ara / (125 if mumlu else 200))
        y = 128 if mumlu else 142
        if mumlu:
            self.pasta(c, 1060, 200, ara * max(ust, 2) + 90)
        for i in range(ust):
            q = 1.0
            if not s["geri"] and (i == n - 1 or not s["devam"]):
                q = esnek((t - s["bas"] - (0 if s["devam"] else (0.05 if mumlu else 0.13) * i)) / (0.3 if mumlu else 0.45))
            if q <= 0.01:
                continue
            x = 1060 + (i - (ust - 1) / 2) * ara
            c.save()
            c.translate(x, y + (0 if mumlu else 7 * math.sin(t * 4 + i)))
            c.scale(z * q, z * q)
            if mumlu:
                nesne(c, "mum" if i < n else "mum_sonuk", t + i)
            else:
                oval(c, 0, 0, 150, 150, isik("#ffffff", "#ffffff", 0, 0, 150, 215, 0))
                if i >= n:
                    c.saveLayerAlpha(None, 70)
                nesne(c, nes, t + i * 0.4)
                if i >= n:
                    c.restore()
            c.restore()
            if ust > 1 and not s["geri"] and not mumlu:
                yazi(c, str(i + 1), x, y + 164, 78 * min(1, q), SAYI_RENK[i % 10], "#ffffff", 18)

    def pasta(self, c, x, y, g):
        """Mumların altındaki uzun doğum günü pastası."""
        kutu(c, x - g / 2, y, g, 106, 26, dolgu("#f3b06b"))
        kutu(c, x - g / 2 + 4, y + 62, g - 8, 13, 6, dolgu("#fff1d6"))
        kutu(c, x - g / 2 - 8, y - 14, g + 16, 44, 22, dolgu("#ff9ec4"))
        k = max(3, int(g / 52))
        for i in range(k):
            oval(c, x - g / 2 + g * (i + 0.5) / k, y + 24, g / k * 0.36, 17 + 9 * (i % 2), dolgu("#ff9ec4"))
        kutu(c, x - g / 2 - 46, y + 100, g + 92, 20, 10, dolgu("#ffffff"))

    def soz(self, c, t, st):
        i, s, bas, son = st
        boy = 82
        kel = [k[0] for k in s["k"]]
        bosluk = yazi_gen(" ", boy) + boy * 0.28
        top = sum(yazi_gen(k, boy) for k in kel) + bosluk * (len(kel) - 1)
        if top > 1660:
            boy *= 1660 / top
            bosluk = yazi_gen(" ", boy) + boy * 0.28
            top = sum(yazi_gen(k, boy) for k in kel) + bosluk * (len(kel) - 1)
        o = min(1, (t - bas) / 0.18, (son - t) / 0.12)
        x = G / 2 - top / 2
        renk = SOZ_RENK[s["bolum"] % 4]
        c.save()
        c.translate(0, 18 * (1 - o))
        if o < 1:
            c.saveLayerAlpha(None, int(255 * max(0, o)))
        for (k, a, b), g in zip(s["k"], [yazi_gen(k, boy) for k in kel]):
            c.save()
            sirada = a - 0.03 <= t < b + 0.05
            z = 1.0
            if sirada:
                z = 1 + 0.13 * yumusak((t - a + 0.03) / 0.09)
            c.translate(x + g / 2, 1012 - (10 if sirada else 0))
            c.scale(z, z)
            yazi(c, k, 0, 0, boy, renk if t >= a - 0.03 else "#ffffff", "#2b2140", boy * 0.24)
            c.restore()
            x += g + bosluk
        if o < 1:
            c.restore()
        c.restore()

    def yaz(self, yol, bildir=None):
        y = Yazici(yol)
        n = int(round(self.sure * FPS))
        for f in range(n):
            t = f / FPS
            c = y.yuzey.getCanvas()
            self.kare(c, t)
            iris(c, min(t / 0.7, (self.sure - t) / 0.7))
            y.kare()
            if bildir and f % (FPS * 20) == 0:
                bildir(f / n)
        y.bitir()
        return n


def acilis(yol, baslik, ekip, sure, sn="disko", alt=None):
    """Video başı ve sonu kartları."""
    y = Yazici(yol)
    oy = yerlesim(ekip)
    har = {0: "elsalla", 1: "zipla", 2: "elsalla", 3: "alkis", 4: "elsalla"}
    kelime = baslik.split()
    for f in range(int(round(sure * FPS))):
        t = f / FPS
        c = y.yuzey.getCanvas()
        vn = t * 2
        sh = sahne(sn)
        sh.ciz(c, t, math.exp(-4 * (vn % 1)))
        for o in sorted(oy, key=lambda o: o.y):
            p = o.guncelle(t, vn, har[o.i], t, "a" if o.i == 0 else "e", 0.6 + 0.3 * math.sin(t * 9 + o.i), sn == "gece")
            o.ciz(c, p)
        sh.on(c, t, 0)
        boy = min(128, 128 * 1640 / max(1, yazi_gen(baslik, 128) + 60))
        x = G / 2 - (sum(yazi_gen(k, boy) for k in kelime) + yazi_gen(" ", boy) * (len(kelime) - 1)) / 2
        for i, k in enumerate(kelime):
            g = yazi_gen(k, boy)
            s = esnek((t - 0.35 - i * 0.16) / 0.6)
            if s > 0.02:
                c.save()
                c.translate(x + g / 2, 1000 + 5 * math.sin(t * 4 + i))
                c.scale(s, s)
                yazi(c, k, 0, 0, boy, SOZ_RENK[i % 4], "#2b2140", boy * 0.23)
                c.restore()
            x += g + yazi_gen(" ", boy)
        iris(c, min(t / 0.5, (sure - t) / 0.5))
        y.kare()
    y.bitir()

"""Karakterler, nesneler ve yazı. Karakterler ve temel nesneler kodla çizilir; ötekiler Noto Emoji yazı tipinden gelir."""
import math
from dataclasses import dataclass, field
from pathlib import Path

import skia

VARLIK = Path(__file__).resolve().parent.parent / "varlik"
MURDUM = 0xFF2B2140
_yazitipi = skia.Typeface.MakeFromFile(str(VARLIK / "Baloo2-ExtraBold.ttf"))
_emojitipi = skia.Typeface.MakeFromFile(str(VARLIK / "NotoEmoji-COLRv1.ttf"))
_emoji_resim = {}


# ---------------------------------------------------------------- yardımcılar
def rgb(h, a=255):
    h = h.lstrip("#")
    return (a << 24) | int(h, 16)


def karistir(h1, h2, o):
    a = [int(h1.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4)]
    b = [int(h2.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * o) for x, y in zip(a, b))


def koyu(h, o=0.2):
    return karistir(h, "#2b2140", o)


def acik(h, o=0.25):
    return karistir(h, "#ffffff", o)


def dolgu(h, a=255):
    return skia.Paint(AntiAlias=True, Color=rgb(h, a))


def cizgi(h, k, a=255):
    return skia.Paint(AntiAlias=True, Color=rgb(h, a), Style=skia.Paint.kStroke_Style, StrokeWidth=k,
                      StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)


def gecis(h1, h2, y0, y1, a=255):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [rgb(h1, a), rgb(h2, a)]))
    return p


def isik(h1, h2, x, y, r, a1=255, a2=255):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x, y), r, [rgb(h1, a1), rgb(h2, a2)]))
    return p


def oval(c, x, y, rx, ry, p):
    c.drawOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), p)


def kutu(c, x, y, g, h, r, p):
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y, g, h), r, r, p)


def yumru(x, y, rx, ry, k=0.62):
    """Ovalden biraz daha köşeli, yumuşak şekil."""
    p = skia.Path()
    p.moveTo(x, y - ry)
    p.cubicTo(x + rx * k, y - ry, x + rx, y - ry * k, x + rx, y)
    p.cubicTo(x + rx, y + ry * k, x + rx * k, y + ry, x, y + ry)
    p.cubicTo(x - rx * k, y + ry, x - rx, y + ry * k, x - rx, y)
    p.cubicTo(x - rx, y - ry * k, x - rx * k, y - ry, x, y - ry)
    p.close()
    return p


def cokgen(*n, kapali=True):
    p = skia.Path()
    p.moveTo(*n[0])
    for q in n[1:]:
        p.lineTo(*q)
    if kapali:
        p.close()
    return p


def yuvarlat(h, r, a=255):
    p = dolgu(h, a)
    p.setPathEffect(skia.CornerPathEffect.Make(r))
    return p


def yildiz_yolu(r, ic=0.5, n=5):
    noktalar = []
    for i in range(n * 2):
        q = r if i % 2 == 0 else r * ic
        a = -math.pi / 2 + i * math.pi / n
        noktalar.append((q * math.cos(a), q * math.sin(a)))
    return cokgen(*noktalar)


def kalp_yolu(r):
    p = skia.Path()
    p.moveTo(0, r * 0.85)
    p.cubicTo(-r * 1.5, -r * 0.1, -r * 0.8, -r * 1.1, 0, -r * 0.35)
    p.cubicTo(r * 0.8, -r * 1.1, r * 1.5, -r * 0.1, 0, r * 0.85)
    p.close()
    return p


# ---------------------------------------------------------------------- yazı
def yazi_font(boy):
    f = skia.Font(_yazitipi, boy)
    f.setSubpixel(True)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    return f


def yazi_gen(m, boy):
    return yazi_font(boy).measureText(m)


def yazi(c, m, x, y, boy, renk="#ffffff", kontur=None, kk=0, orta=True, golge=True):
    f = yazi_font(boy)
    if orta:
        x -= f.measureText(m) / 2
    if kontur:
        if golge:
            g = cizgi("#2b2140", kk, 70)
            c.drawString(m, x, y + boy * 0.07, f, g)
        c.drawString(m, x, y, f, cizgi(kontur, kk))
    c.drawString(m, x, y, f, dolgu(renk))


# ----------------------------------------------------------------- karakterler
@dataclass
class Poz:
    zipla: float = 0.0       # px yukarı
    ezil: float = 0.0        # -1..1 (artı: basık)
    yat: float = 0.0         # gövde eğimi, derece
    bas: float = 0.0         # baş eğimi, derece
    kol: list = field(default_factory=lambda: [22.0, 18.0, 22.0, 18.0])  # sol a,b sağ a,b
    ayak: float = 0.0        # -1..1 adım
    agiz: str = "kapali"
    acik: float = 0.0        # ağız açıklığı 0..1
    goz: str = "acik"
    kirp: float = 0.0        # göz kırpma 0..1
    bak: tuple = (0.0, 0.0)
    kulak: float = 0.0       # kulak salınımı, derece
    el: str = ""             # elde tutulan nesne


KARAKTERLER = {
    # ad: (tür, ana renk, karın/yüz rengi, kıyafet rengi, kıyafet)
    "pofi": dict(tur="tavsan", ana="#fdf6ee", yuz="#ffffff", ic="#ffb3c4", giysi="#4aa8ff", kesim="tulum"),
    "boncuk": dict(tur="kedi", ana="#ffa94d", yuz="#fff1dc", ic="#ffb3a7", giysi="#3ecf8e", kesim="atki"),
    "tonton": dict(tur="ayi", ana="#b97a4b", yuz="#f1d3ae", ic="#e8b98a", giysi="#ff5d6c", kesim="tisort"),
    "vakvak": dict(tur="ordek", ana="#ffd84a", yuz="#ffe98a", ic="#ffb52e", giysi="#8b6bff", kesim="papyon"),
    "karamel": dict(tur="kopek", ana="#e9b872", yuz="#fff3de", ic="#b5793b", giysi="#19b5c9", kesim="atki"),
    "bulut": dict(tur="koyun", ana="#ffffff", yuz="#ffe3d0", ic="#ffc2ae", giysi="#ff8ac0", kesim="papyon"),
    "minnos": dict(tur="inek", ana="#ffffff", yuz="#ffd2c4", ic="#ffb7a6", giysi="#ff9f1c", kesim="atki"),
    "zipzip": dict(tur="kurbaga", ana="#6fd36b", yuz="#d9f7c0", ic="#4db04f", giysi="#ff7a45", kesim="papyon"),
}


def _agiz(c, x, y, tur, a, s=1.0):
    """Ses biçimine göre ağız. a: açıklık 0..1"""
    if tur == "kapali" or a < 0.12:
        p = skia.Path()
        p.moveTo(x - 27 * s, y - 4 * s)
        p.quadTo(x, y + 21 * s, x + 27 * s, y - 4 * s)
        c.drawPath(p, cizgi("#5a2a3c", 7 * s))
        return
    g, h = {"a": (37, 50), "e": (40, 34), "i": (40, 24), "o": (26, 44), "u": (19, 30)}.get(tur, (34, 38))
    g, h = g * s * (0.75 + 0.25 * a), h * s * a
    p = skia.Path()
    if tur in "ou":
        p.addOval(skia.Rect.MakeLTRB(x - g, y - 8 * s, x + g, y - 8 * s + h * 1.15))
    else:
        p.moveTo(x - g, y - 6 * s)
        p.quadTo(x, y + 2 * s, x + g, y - 6 * s)
        p.cubicTo(x + g * 1.02, y + h * 0.75, x + g * 0.5, y + h, x, y + h)
        p.cubicTo(x - g * 0.5, y + h, x - g * 1.02, y + h * 0.75, x - g, y - 6 * s)
        p.close()
    c.save()
    c.clipPath(p, True)
    c.drawPaint(dolgu("#7c2440"))
    oval(c, x, y + h * 0.95, g * 0.75, h * 0.42, dolgu("#ff7d92"))
    if tur not in "ou":
        kutu(c, x - g * 0.62, y - 14 * s, g * 1.24, 17 * s, 6 * s, dolgu("#ffffff"))
    c.restore()
    c.drawPath(p, cizgi("#5a2a3c", 5 * s))


def _gozler(c, dx, y, poz, r=(23, 31), renk="#35264f"):
    for s in (-1, 1):
        x = s * dx
        if poz.goz == "mutlu":
            p = skia.Path()
            p.moveTo(x - 25, y + 8)
            p.quadTo(x, y - 30, x + 25, y + 8)
            c.drawPath(p, cizgi(renk, 9))
            continue
        if poz.goz == "kapali":
            p = skia.Path()
            p.moveTo(x - 25, y)
            p.quadTo(x, y + 22, x + 25, y)
            c.drawPath(p, cizgi(renk, 8))
            continue
        ry = r[1] * max(0.08, 1 - poz.kirp)
        bx, by = x + poz.bak[0] * 5, y + poz.bak[1] * 5
        oval(c, bx, by, r[0], ry, gecis(renk, "#6a4a86", y - 20, y + 45))
        if poz.kirp < 0.5:
            oval(c, bx - 7, by - ry * 0.4, 9, 10, dolgu("#ffffff"))
            oval(c, bx + 8, by + ry * 0.38, 4.5, 5, dolgu("#ffffff", 220))
        if poz.goz == "uykulu":
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(x - 34, y - 42, x + 34, y - 1), skia.ClipOp.kIntersect, True)
            oval(c, bx, by, r[0] + 3, ry + 3, dolgu(poz_kapak))
            c.restore()
            c.drawLine(x - 25, y, x + 25, y, cizgi(renk, 6))


poz_kapak = "#ffffff"


def _golgeli(c, yol, renk, x, y, r):
    """Dolgun görünüm: üstten ışık, alttan yumuşak gölge."""
    c.drawPath(yol, isik(acik(renk, 0.35), renk, x - r * 0.35, y - r * 0.45, r * 1.25))
    c.save()
    c.clipPath(yol, True)
    g = skia.Path()
    g.addRect(skia.Rect.MakeLTRB(x - 3 * r, y - 3 * r, x + 3 * r, y + 3 * r))
    g.addPath(yumru(x - r * 0.14, y - r * 0.16, r * 1.06, r * 1.0))
    g.setFillType(skia.PathFillType.kEvenOdd)
    c.drawPath(g, dolgu(koyu(renk, 0.55), 34))
    c.restore()


def _kulaklar(c, k, poz):
    t, ana, ic = k["tur"], k["ana"], k["ic"]
    if t == "tavsan":
        for s in (-1, 1):
            c.save()
            c.translate(s * 62, -500)
            c.rotate(s * 9 + poz.kulak * (1.0 if s > 0 else 0.7))
            p = skia.Path()
            p.moveTo(-32, 30)
            p.cubicTo(-52, -70, -40, -190, 0, -196)
            p.cubicTo(40, -190, 52, -70, 32, 30)
            p.close()
            c.drawPath(p, gecis(ana, koyu(ana, 0.10), -190, 30))
            q = skia.Path()
            q.moveTo(-15, 10)
            q.cubicTo(-29, -70, -20, -158, 0, -163)
            q.cubicTo(20, -158, 29, -70, 15, 10)
            q.close()
            c.drawPath(q, dolgu(ic))
            c.restore()
    elif t == "kedi":
        for s in (-1, 1):
            c.save()
            c.translate(s * 92, -492)
            c.rotate(s * 16 + poz.kulak * 0.4)
            c.drawPath(cokgen((-58, 48), (0, -72), (58, 48)), yuvarlat(ana, 34))
            c.drawPath(cokgen((-31, 40), (0, -36), (31, 40)), yuvarlat(ic, 22))
            c.restore()
    elif t == "ayi":
        for s in (-1, 1):
            oval(c, s * 112, -496, 52, 50, dolgu(ana))
            oval(c, s * 112, -494, 29, 28, dolgu(ic))
    elif t == "ordek":
        for a, u in ((-24, 44), (0, 58), (24, 46)):
            c.save()
            c.translate(0, -518)
            c.rotate(a + poz.kulak * 0.7)
            oval(c, 0, -u * 0.6, 12, u * 0.6, dolgu(ana))
            c.restore()
    elif t == "inek":
        for s in (-1, 1):
            c.save()
            c.translate(s * 74, -512)
            c.rotate(s * 16)
            c.drawPath(cokgen((-20, 20), (0, -46), (20, 20)), yuvarlat("#f3dcb0", 16))
            c.restore()
            c.save()
            c.translate(s * 142, -462)
            c.rotate(s * (18 + poz.kulak * 0.5))
            oval(c, s * 26, 0, 52, 27, dolgu(ana))
            oval(c, s * 28, 2, 32, 15, dolgu(ic))
            c.restore()


def _bas_ustu(c, k, poz):
    t = k["tur"]
    if t == "kopek":
        for s in (-1, 1):
            c.save()
            c.translate(s * 124, -486)
            c.rotate(-s * 10 + poz.kulak * 0.8)
            p = skia.Path()
            p.moveTo(-s * 36, -18)
            p.cubicTo(s * 30, -40, s * 66, 60, s * 26, 122)
            p.cubicTo(-s * 6, 146, -s * 34, 90, -s * 36, -18)
            p.close()
            c.drawPath(p, gecis(k["ic"], koyu(k["ic"], 0.15), -20, 130))
            c.restore()
    elif t == "koyun":
        for x, y, r in ((-92, -500, 46), (-46, -532, 52), (12, -542, 54), (66, -520, 50), (104, -488, 40), (-118, -462, 34), (122, -452, 30)):
            oval(c, x, y, r, r * 0.94, isik("#ffffff", "#eef0fa", x - 12, y - 18, r * 1.3))
        for s in (-1, 1):
            c.save()
            c.translate(s * 142, -428)
            c.rotate(s * (28 + poz.kulak * 0.5))
            oval(c, s * 20, 0, 42, 21, dolgu(k["yuz"]))
            oval(c, s * 22, 2, 26, 11, dolgu(k["ic"]))
            c.restore()


def bas_ciz(c, k, poz):
    """Başı çizer. Orijin ayak ortasıdır; baş merkezi (0,-400)."""
    global poz_kapak
    t, ana, yuz = k["tur"], k["ana"], k["yuz"]
    poz_kapak = koyu(ana if t != "koyun" else yuz, 0.12)
    _kulaklar(c, k, poz)
    if t == "kurbaga":
        for s in (-1, 1):
            oval(c, s * 78, -506, 50, 50, dolgu(ana))
    if t == "koyun":
        for a in range(0, 360, 30):
            x, y = 146 * math.cos(math.radians(a)), -402 + 122 * math.sin(math.radians(a))
            oval(c, x, y, 40, 38, dolgu("#f3f4fc"))
    by = yumru(0, -400, 158, 131, 0.66)
    _golgeli(c, by, ana if t != "koyun" else yuz, 0, -400, 158)
    c.save()
    c.clipPath(by, True)
    if t == "kedi":
        oval(c, 0, -326, 92, 74, dolgu(yuz))
        for dx in (-34, 0, 34):
            c.drawLine(dx, -536, dx * 0.8, -492 + abs(dx) * -0.3, cizgi(koyu(ana, 0.28), 13))
        for s in (-1, 1):
            for dy in (0, 30):
                c.drawLine(s * 164, -408 + dy, s * 134, -404 + dy, cizgi(koyu(ana, 0.28), 11))
    elif t == "ayi":
        oval(c, 0, -342, 72, 58, dolgu(yuz))
    elif t == "kopek":
        oval(c, 0, -336, 82, 70, dolgu(yuz))
        oval(c, 72, -420, 56, 62, dolgu(k["ic"], 120))
    elif t == "inek":
        oval(c, -92, -450, 74, 84, dolgu("#5b4a57"))
        oval(c, 0, -322, 112, 66, dolgu(yuz))
    elif t == "kurbaga":
        oval(c, 0, -306, 128, 62, dolgu(yuz))
    elif t == "tavsan":
        oval(c, 0, -330, 78, 56, dolgu(yuz))
    c.restore()
    _bas_ustu(c, k, poz)

    for s in (-1, 1):
        oval(c, s * 108, -358, 29, 19, dolgu("#ff8fa3", 120))
    if t == "kurbaga":
        for s in (-1, 1):
            oval(c, s * 78, -508, 34, 36, dolgu("#ffffff"))
        c.save()
        c.translate(0, -104)
        _gozler(c, 78, -404, poz, (20, 25))
        c.restore()
        _agiz(c, 0, -372, poz.agiz, poz.acik, 1.5)
        for s in (-1, 1):
            oval(c, s * 13, -408, 5, 5, dolgu(koyu(ana, 0.4)))
        return
    _gozler(c, 66, -408, poz)
    if t == "ordek":
        a = poz.acik if poz.agiz != "kapali" else 0
        if a > 0.12:
            alt = skia.Path()
            alt.moveTo(-50, -352)
            alt.cubicTo(-44, -340 + 58 * a, 44, -340 + 58 * a, 50, -352)
            alt.close()
            c.drawPath(alt, dolgu("#7c2440"))
            c.save()
            c.clipPath(alt, True)
            oval(c, 0, -330 + 42 * a, 32, 18, dolgu("#ff7d92"))
            c.restore()
            c.drawPath(alt, cizgi("#f08a16", 11))
        ust = skia.Path()
        ust.moveTo(-68, -356)
        ust.cubicTo(-46, -398, 46, -398, 68, -356)
        ust.cubicTo(40, -336, -40, -336, -68, -356)
        ust.close()
        c.drawPath(ust, gecis("#ffb347", "#ff9a1f", -392, -336))
        for s in (-1, 1):
            oval(c, s * 13, -372, 4, 3, dolgu("#c96a08"))
        return
    if t == "inek":
        for s in (-1, 1):
            oval(c, s * 36, -346, 10, 8, dolgu("#d98775"))
        _agiz(c, 0, -316, poz.agiz, poz.acik, 0.95)
        return
    burun = {"tavsan": "#ff8fa3", "kedi": "#ff7f8f", "koyun": "#e58c86"}.get(t, "#4a3340")
    ny, buyuk = (-368, 1.35) if t in ("ayi", "kopek") else (-372, 1.0)
    c.save()
    c.translate(0, ny)
    c.scale(buyuk, buyuk)
    c.drawPath(cokgen((-17, -10), (17, -10), (0, 11)), yuvarlat(burun, 9))
    oval(c, -5, -6, 5, 3, dolgu("#ffffff", 130))
    c.restore()
    if t == "tavsan" and poz.acik < 0.12:
        kutu(c, -13, -340, 26, 25, 6, dolgu("#ffffff"))
        c.drawLine(0, -338, 0, -318, cizgi("#d9d3de", 3))
    _agiz(c, 0, -342, poz.agiz, poz.acik)
    if t == "kedi":
        for s in (-1, 1):
            for dy, e in ((-6, -8), (10, 6)):
                c.drawLine(s * 88, -348 + dy, s * 168, -352 + dy + e, cizgi("#ffffff", 5, 220))


def _kol(c, k, s, a, b, poz):
    x0, y0 = s * 76, -262
    a1, a2 = math.radians(a), math.radians(a + b)
    uz = 1 + 0.5 * max(0, min(1, (a - 80) / 50))   # kalkan kol biraz uzar, yüzü kapatmaz
    x1, y1 = x0 + s * 66 * uz * math.sin(a1), y0 + 66 * uz * math.cos(a1)
    x2, y2 = x1 + s * 60 * uz * math.sin(a2), y1 + 60 * uz * math.cos(a2)
    renk = k["ana"] if k["tur"] != "koyun" else "#f3f4fc"
    p = skia.Path()
    p.moveTo(x0, y0)
    p.quadTo(x1, y1, x2, y2)
    c.drawPath(p, cizgi(koyu(renk, 0.10), 46))
    if k["kesim"] == "tisort":
        q = skia.Path()
        q.moveTo(x0, y0)
        q.lineTo(x0 + (x1 - x0) * 0.62, y0 + (y1 - y0) * 0.62)
        c.drawPath(q, cizgi(koyu(k["giysi"], 0.08), 54))
    if poz.el and s > 0:
        c.save()
        c.translate(x2, y2)
        elde(c, poz.el, a + b)
        c.restore()
    oval(c, x2, y2, 28, 28, isik(acik(renk, 0.3), koyu(renk, 0.05), x2 - 8, y2 - 10, 38))


def elde(c, ad, aci):
    if ad == "firca":
        c.save()
        c.rotate(-6)
        kutu(c, -118, -10, 170, 20, 10, dolgu("#35b6ff"))
        kutu(c, -122, -30, 50, 24, 6, dolgu("#ffffff"))
        for i in range(4):
            c.drawLine(-114 + i * 11.5, -28, -114 + i * 11.5, -12, cizgi("#bfe8ff", 3))
        oval(c, -98, -34, 24, 9, dolgu("#7df0c8"))
        c.restore()
    else:
        c.save()
        c.translate(0, -52)
        c.scale(0.62, 0.62)
        nesne(c, ad, 0)
        c.restore()


def karakter_ciz(c, ad, x, y, olcek, poz, golge=True):
    k = KARAKTERLER[ad]
    t = k["tur"]
    renk = k["ana"] if t != "koyun" else "#f8f9ff"
    c.save()
    c.translate(x, y)
    c.scale(olcek, olcek)
    if golge:
        o = max(0.45, 1 - poz.zipla / 420)
        oval(c, 0, 2, 138 * o, 22 * o, dolgu("#1d1838", int(58 * o)))
    c.translate(0, -poz.zipla)
    c.scale(1 + 0.10 * poz.ezil, 1 - 0.10 * poz.ezil)
    c.rotate(poz.yat)
    # kuyruk
    if t == "tavsan":
        oval(c, -98, -128, 34, 32, dolgu("#ffffff"))
    elif t == "kedi":
        p = skia.Path()
        p.moveTo(70, -110)
        p.cubicTo(170, -90, 190, -190 + poz.kulak * 2, 148 + poz.kulak, -262)
        c.drawPath(p, cizgi(koyu(renk, 0.08), 34))
    elif t == "kopek":
        c.save()
        c.translate(84, -140)
        c.rotate(-36 + poz.kulak * 2.2)
        oval(c, 34, -22, 52, 17, dolgu(koyu(renk, 0.1)))
        c.restore()
    elif t == "ordek":
        c.drawPath(cokgen((60, -100), (150, -170), (96, -188)), yuvarlat(koyu(renk, 0.06), 24))
    elif t == "inek":
        p = skia.Path()
        p.moveTo(76, -150)
        p.cubicTo(150, -160, 140, -80, 168 + poz.kulak, -96)
        c.drawPath(p, cizgi("#e9e4ee", 12))
        oval(c, 170 + poz.kulak, -92, 18, 22, dolgu("#5b4a57"))
    # bacaklar
    ayak = {"ordek": "#ff9a1f", "inek": "#5b4a57"}.get(t, koyu(renk, 0.06) if t != "koyun" else k["yuz"])
    for s in (-1, 1):
        kal = max(0, s * poz.ayak) * 34
        c.drawLine(s * 46, -100, s * 50, -26 - kal, cizgi(koyu(renk, 0.12) if t != "ordek" else "#ff9a1f", 48 if t != "ordek" else 22))
        c.drawPath(yumru(s * 56, -18 - kal, 45, 24), dolgu(ayak))
    # gövde
    g = skia.Path()
    g.moveTo(0, -306)
    g.cubicTo(66, -306, 92, -252, 104, -170)
    g.cubicTo(114, -92, 76, -62, 0, -62)
    g.cubicTo(-76, -62, -114, -92, -104, -170)
    g.cubicTo(-92, -252, -66, -306, 0, -306)
    g.close()
    if t == "koyun":
        for a in range(0, 360, 30):
            oval(c, 92 * math.cos(math.radians(a)), -172 + 96 * math.sin(math.radians(a)), 36, 34, dolgu("#f3f4fc"))
    _golgeli(c, g, renk, 0, -180, 120)
    c.save()
    c.clipPath(g, True)
    if k["kesim"] == "tulum":
        kutu(c, -130, -196, 260, 160, 8, gecis(k["giysi"], koyu(k["giysi"], 0.14), -200, -60))
        kutu(c, -58, -254, 116, 90, 18, dolgu(k["giysi"]))
        for s in (-1, 1):
            c.drawLine(s * 48, -238, s * 74, -312, cizgi(k["giysi"], 21))
            oval(c, s * 45, -236, 9, 9, dolgu("#ffd84a"))
        kutu(c, -34, -196, 68, 48, 14, dolgu(koyu(k["giysi"], 0.18)))
        c.drawPath(_kay(yildiz_yolu(15), 0, -172), dolgu("#ffd84a"))
    elif k["kesim"] == "tisort":
        kutu(c, -130, -320, 260, 196, 6, gecis(k["giysi"], koyu(k["giysi"], 0.12), -300, -120))
        kutu(c, -130, -236, 260, 24, 0, dolgu("#ffffff", 225))
        oval(c, 0, -84, 62, 34, dolgu(k["yuz"], 160))
    else:
        oval(c, 0, -150, 66, 84, dolgu(k["yuz"], 235))
        if t == "inek":
            oval(c, 86, -210, 44, 50, dolgu("#5b4a57"))
            oval(c, -92, -110, 36, 34, dolgu("#5b4a57"))
    c.restore()
    if k["kesim"] == "atki":
        c.drawPath(yumru(0, -284, 84, 25), dolgu(k["giysi"]))
        c.save()
        c.translate(46, -276)
        c.rotate(-10 + poz.kulak * 0.7)
        kutu(c, -20, 0, 42, 86, 12, dolgu(koyu(k["giysi"], 0.12)))
        kutu(c, -20, 56, 42, 11, 0, dolgu("#ffffff", 190))
        c.restore()
    # kollar önde, baş en üstte; eller başa gelirse baştan sonra
    onde = [poz.kol[0] + poz.kol[1] > 105, poz.kol[2] + poz.kol[3] > 105]
    if not onde[0]:
        _kol(c, k, -1, poz.kol[0], poz.kol[1], poz)
    if not onde[1]:
        _kol(c, k, 1, poz.kol[2], poz.kol[3], poz)
    if k["kesim"] == "papyon":
        for s in (-1, 1):
            c.drawPath(cokgen((0, -274), (s * 46, -298), (s * 46, -250)), yuvarlat(k["giysi"], 12))
        oval(c, 0, -274, 13, 13, dolgu(koyu(k["giysi"], 0.2)))
    c.save()
    c.translate(0, -300)
    c.rotate(poz.bas)
    c.translate(0, 300)
    bas_ciz(c, k, poz)
    c.restore()
    if onde[0]:
        _kol(c, k, -1, poz.kol[0], poz.kol[1], poz)
    if onde[1]:
        _kol(c, k, 1, poz.kol[2], poz.kol[3], poz)
    c.restore()


def _kay(yol, x, y):
    q = skia.Path(yol)
    q.offset(x, y)
    return q


# -------------------------------------------------------------------- nesneler
# Her nesne (0,0) merkezli ve yaklaşık 100 px yarıçaplıdır.
def _yuz(c, y=0, s=1.0, uyku=False):
    for q in (-1, 1):
        if uyku:
            p = skia.Path()
            p.moveTo(q * 30 * s - 13 * s, y)
            p.quadTo(q * 30 * s, y + 13 * s, q * 30 * s + 13 * s, y)
            c.drawPath(p, cizgi("#4a3350", 6 * s))
        else:
            oval(c, q * 30 * s, y, 9 * s, 12 * s, dolgu("#4a3350"))
            oval(c, q * 30 * s - 3 * s, y - 4 * s, 3.4 * s, 4 * s, dolgu("#ffffff"))
        oval(c, q * 52 * s, y + 20 * s, 13 * s, 8 * s, dolgu("#ff7d92", 120))
    p = skia.Path()
    p.moveTo(-15 * s, y + 18 * s)
    p.quadTo(0, y + 34 * s, 15 * s, y + 18 * s)
    c.drawPath(p, cizgi("#4a3350", 6 * s))


def _gunes(c, t):
    c.save()
    c.rotate(t * 18)
    for i in range(12):
        c.rotate(30)
        c.drawPath(cokgen((-15, -78), (0, -116 - 6 * math.sin(t * 4 + i)), (15, -78)), yuvarlat("#ffb52e", 8))
    c.restore()
    oval(c, 0, 0, 76, 76, isik("#fff0a0", "#ffcc33", -20, -24, 110))
    _yuz(c, -6)


def _ay(c, t):
    oval(c, 0, 0, 92, 92, isik("#fffbe0", "#ffe38a", -26, -30, 130))
    for x, y, r in ((44, -44, 13), (60, -8, 8), (-50, 48, 11), (20, 62, 8)):
        oval(c, x, y, r, r, dolgu("#f2cf6b", 150))
    _yuz(c, -4, 1.1, uyku=True)


def _yildiz(c, t):
    c.save()
    c.rotate(8 * math.sin(t * 3))
    c.drawPath(yildiz_yolu(104, 0.56), yuvarlat("#ffb52e", 26))
    c.drawPath(yildiz_yolu(88, 0.58), yuvarlat("#ffd84a", 24))
    _yuz(c, 0, 0.9)
    c.restore()


def _bulut(c, t, renk="#ffffff"):
    for x, y, r in ((-62, 18, 42), (-22, -14, 56), (38, -4, 50), (76, 24, 36)):
        oval(c, x, y, r, r, dolgu(renk))
    kutu(c, -98, 14, 208, 50, 25, dolgu(renk))


def _bulutlu(c, t):
    _bulut(c, t)
    _yuz(c, 14, 0.85)


def _cicek(c, t, renk="#ff7ab6"):
    c.save()
    c.rotate(6 * math.sin(t * 2.4))
    c.drawLine(0, 20, 0, 112, cizgi("#3fae5a", 13))
    oval(c, 28, 78, 27, 12, dolgu("#55c46e"))
    oval(c, -28, 92, 27, 12, dolgu("#55c46e"))
    for i in range(6):
        a = math.radians(i * 60)
        oval(c, 44 * math.cos(a), -16 + 44 * math.sin(a), 31, 31, dolgu(renk))
    oval(c, 0, -16, 34, 34, dolgu("#ffd84a"))
    _yuz(c, -22, 0.52)
    c.restore()


def _kalp(c, t):
    s = 1 + 0.06 * math.sin(t * 7)
    c.scale(s, s)
    c.drawPath(kalp_yolu(92), gecis("#ff6b88", "#f0365e", -80, 80))
    c.save()
    c.rotate(-32)
    oval(c, -20, -56, 24, 12, dolgu("#ffffff", 150))
    c.restore()


def _elma(c, t, renk="#ff4d57"):
    p = skia.Path()
    p.moveTo(0, -44)
    p.cubicTo(38, -80, 98, -50, 90, 14)
    p.cubicTo(84, 74, 34, 100, 0, 82)
    p.cubicTo(-34, 100, -84, 74, -90, 14)
    p.cubicTo(-98, -50, -38, -80, 0, -44)
    p.close()
    c.drawLine(0, -44, 9, -88, cizgi("#7a4a2a", 11))
    c.save()
    c.translate(36, -80)
    c.rotate(-24)
    oval(c, 0, 0, 32, 15, dolgu("#56c45e"))
    c.restore()
    c.drawPath(p, isik(acik(renk, 0.25), koyu(renk, 0.12), -28, -20, 130))
    c.save()
    c.rotate(-28)
    oval(c, -34, -34, 13, 24, dolgu("#ffffff", 150))
    c.restore()


def _portakal(c, t):
    oval(c, 0, 8, 82, 80, isik("#ffc15e", "#ff8a1f", -26, -22, 130))
    oval(c, 26, -76, 32, 14, dolgu("#4fb85a"))
    oval(c, -28, -26, 20, 14, dolgu("#ffffff", 120))


def _muz(c, t):
    p = skia.Path()
    p.moveTo(-84, -30)
    p.cubicTo(-60, 74, 46, 96, 100, 6)
    p.cubicTo(46, 44, -22, 22, -52, -46)
    p.close()
    c.drawPath(p, yuvarlat("#ffd93b", 16))
    c.drawLine(-70, -40, -80, -66, cizgi("#8a6a2a", 15))
    p2 = skia.Path()
    p2.moveTo(-62, -14)
    p2.cubicTo(-34, 50, 36, 66, 80, 22)
    c.drawPath(p2, cizgi("#eab61d", 7))


def _cilek(c, t):
    p = skia.Path()
    p.moveTo(0, 96)
    p.cubicTo(-70, 50, -100, -10, -70, -44)
    p.cubicTo(-40, -70, 40, -70, 70, -44)
    p.cubicTo(100, -10, 70, 50, 0, 96)
    p.close()
    c.drawPath(p, isik("#ff7a80", "#ef2f4a", -22, -20, 130))
    for x, y in ((-36, -14), (0, -22), (36, -14), (-20, 18), (20, 18), (0, 50)):
        oval(c, x, y, 5, 8, dolgu("#ffe08a"))
    for a in (-56, -28, 0, 28, 56):
        c.save()
        c.translate(0, -54)
        c.rotate(a)
        oval(c, 0, -14, 12, 26, dolgu("#4fb85a"))
        c.restore()


def _havuc(c, t):
    for a in (-24, 0, 24):
        c.save()
        c.translate(0, -52)
        c.rotate(a)
        oval(c, 0, -28, 13, 32, dolgu("#4fb85a"))
        c.restore()
    c.drawPath(cokgen((-42, -54), (42, -54), (0, 104)), yuvarlat("#ff8a2b", 26))
    for y, g in ((-24, 26), (6, 20), (36, 12)):
        c.drawLine(-g, y, -g + 16, y + 2, cizgi("#e06a10", 6))


def _karpuz(c, t):
    p = skia.Path()
    p.moveTo(-100, -26)
    p.cubicTo(-90, 90, 90, 90, 100, -26)
    p.close()
    c.drawPath(p, dolgu("#3fae5a"))
    c.save()
    c.scale(0.86, 0.84)
    c.translate(0, -8)
    c.drawPath(p, dolgu("#eafbd9"))
    c.scale(0.92, 0.92)
    c.translate(0, -3)
    c.drawPath(p, dolgu("#ff5468"))
    c.restore()
    for x, y in ((-42, -2), (0, 2), (42, -2), (-20, 26), (22, 26)):
        oval(c, x, y, 5, 9, dolgu("#3a2430"))


def _balon(c, t, renk="#ff5d8f"):
    p = skia.Path()
    p.moveTo(0, 62)
    p.cubicTo(10, 92, -14, 104, 2, 134)
    c.drawPath(p, cizgi("#ffffff", 5, 220))
    c.drawPath(cokgen((-13, 74), (13, 74), (0, 54)), yuvarlat(koyu(renk, 0.15), 5))
    oval(c, 0, -14, 72, 80, isik(acik(renk, 0.35), renk, -24, -44, 115))
    c.save()
    c.rotate(24)
    oval(c, -44, -36, 11, 22, dolgu("#ffffff", 170))
    c.restore()


def _top(c, t):
    c.save()
    c.rotate(t * 60)
    y = skia.Path()
    y.addOval(skia.Rect.MakeLTRB(-82, -82, 82, 82))
    c.save()
    c.clipPath(y, True)
    for i, r in enumerate(("#ff5d6c", "#ffffff", "#4aa8ff", "#ffffff", "#ffd84a", "#ffffff")):
        c.drawPath(cokgen((0, 0), (200 * math.cos(i * math.pi / 3), 200 * math.sin(i * math.pi / 3)),
                          (200 * math.cos((i + 1) * math.pi / 3), 200 * math.sin((i + 1) * math.pi / 3))), dolgu(r))
    c.restore()
    oval(c, 0, 0, 17, 17, dolgu("#ffffff"))
    c.restore()
    oval(c, -26, -34, 24, 16, dolgu("#ffffff", 110))


def _teker(c, x, y, r, t):
    oval(c, x, y, r, r, dolgu("#3a3350"))
    oval(c, x, y, r * 0.55, r * 0.55, dolgu("#e9ecf7"))
    c.save()
    c.translate(x, y)
    c.rotate(t * 260)
    c.drawLine(-r * 0.4, 0, r * 0.4, 0, cizgi("#a9aecb", 5))
    c.drawLine(0, -r * 0.4, 0, r * 0.4, cizgi("#a9aecb", 5))
    c.restore()


def _araba(c, t, renk="#ff5d6c"):
    p = skia.Path()
    p.moveTo(-58, -14)
    p.cubicTo(-48, -74, -34, -76, 0, -76)
    p.cubicTo(38, -76, 50, -56, 66, -14)
    p.close()
    c.drawPath(p, dolgu(koyu(renk, 0.1)))
    kutu(c, -42, -62, 38, 44, 10, dolgu("#c9f0ff"))
    kutu(c, 6, -62, 40, 44, 10, dolgu("#c9f0ff"))
    kutu(c, -108, -22, 216, 62, 26, gecis(acik(renk, 0.15), renk, -22, 40))
    oval(c, 98, 2, 10, 13, dolgu("#fff3a0"))
    for x in (-58, 58):
        _teker(c, x, 40, 29, t)


def _otobus(c, t):
    kutu(c, -116, -76, 232, 116, 24, gecis("#ffd24a", "#ffb01f", -76, 40))
    for i in range(4):
        kutu(c, -100 + i * 52, -58, 42, 44, 9, dolgu("#c9f0ff"))
    kutu(c, -116, 2, 232, 10, 0, dolgu("#ff7a45"))
    for x in (-66, 66):
        _teker(c, x, 40, 28, t)


def _tren(c, t):
    kutu(c, -100, -20, 150, 58, 18, dolgu("#4aa8ff"))
    kutu(c, 4, -80, 88, 118, 16, dolgu("#ff5d6c"))
    kutu(c, 22, -62, 52, 42, 9, dolgu("#c9f0ff"))
    kutu(c, -80, -66, 28, 50, 6, dolgu("#3a3350"))
    for i in range(3):
        q = (t * 0.7 + i / 3) % 1
        oval(c, -66 - 26 * q, -84 - 70 * q, 12 + 18 * q, 12 + 18 * q, dolgu("#ffffff", int(210 * (1 - q))))
    for x in (-72, -14, 48):
        _teker(c, x, 46, 25, t)


def _ucak(c, t):
    c.save()
    c.rotate(-10 + 3 * math.sin(t * 2))
    c.drawPath(cokgen((-86, -10), (-112, -66), (-74, -62), (-46, -14)), yuvarlat("#ff5d6c", 12))
    c.drawPath(yumru(0, 0, 106, 34), gecis("#ffffff", "#d9e6fb", -30, 34))
    c.drawPath(cokgen((-24, 6), (-62, 72), (-24, 72), (34, 8)), yuvarlat("#4aa8ff", 12))
    for x in (-36, -4, 28):
        oval(c, x, -8, 9, 9, dolgu("#7fd0ff"))
    oval(c, 74, -10, 18, 13, dolgu("#7fd0ff"))
    c.restore()


def _gemi(c, t):
    c.save()
    c.rotate(5 * math.sin(t * 2))
    c.drawLine(0, 10, 0, -100, cizgi("#8a5a34", 10))
    c.drawPath(cokgen((10, -96), (84, -8), (10, -8)), yuvarlat("#ffffff", 10))
    c.drawPath(cokgen((-10, -80), (-66, -8), (-10, -8)), yuvarlat("#ffd84a", 10))
    c.drawPath(cokgen((-104, 8), (104, 8), (66, 66), (-66, 66)), yuvarlat("#ff5d6c", 18))
    c.restore()


def _balik(c, t, renk="#ff8a2b"):
    k = 10 * math.sin(t * 9)
    c.drawPath(cokgen((54, 0), (112, -46 + k), (100, 0), (112, 46 + k)), yuvarlat(koyu(renk, 0.1), 14))
    c.drawPath(yumru(-10, 0, 80, 56), isik(acik(renk, 0.3), renk, -34, -24, 110))
    for x in (6, 34):
        p = skia.Path()
        p.moveTo(x, -44)
        p.quadTo(x + 18, 0, x, 44)
        c.drawPath(p, cizgi("#ffffff", 11, 220))
    oval(c, -48, -12, 14, 16, dolgu("#ffffff"))
    oval(c, -51, -11, 8, 10, dolgu("#35264f"))
    p = skia.Path()
    p.moveTo(-72, 14)
    p.quadTo(-60, 26, -46, 18)
    c.drawPath(p, cizgi("#8a3a10", 5))


def _kus(c, t, renk="#4aa8ff"):
    k = 34 * math.sin(t * 11)
    c.drawPath(cokgen((52, 0), (106, -22), (100, 22)), yuvarlat(koyu(renk, 0.12), 12))
    oval(c, 0, 6, 64, 50, dolgu(renk))
    oval(c, -10, 24, 40, 26, dolgu("#eaf6ff"))
    oval(c, -46, -28, 38, 36, dolgu(renk))
    c.drawPath(cokgen((-78, -32), (-110, -20), (-78, -12)), yuvarlat("#ffb01f", 6))
    oval(c, -56, -34, 7, 9, dolgu("#35264f"))
    oval(c, -58, -37, 2.6, 3, dolgu("#ffffff"))
    c.drawPath(cokgen((-14, -4), (52, -4), (30, -58 - k)), yuvarlat(koyu(renk, 0.2), 18))


def _kelebek(c, t, renk="#c77dff"):
    k = 0.55 + 0.45 * abs(math.sin(t * 6))
    for s in (-1, 1):
        c.save()
        c.scale(s * k, 1)
        oval(c, 48, -32, 46, 44, dolgu(renk))
        oval(c, 40, 36, 34, 32, dolgu(karistir(renk, "#ff8ac0", 0.5)))
        oval(c, 52, -34, 20, 19, dolgu("#ffffff", 170))
        c.restore()
        p = skia.Path()
        p.moveTo(0, -46)
        p.quadTo(s * 12, -80, s * 26, -84)
        c.drawPath(p, cizgi("#4a3350", 5))
    kutu(c, -9, -50, 18, 100, 9, dolgu("#4a3350"))


def _ari(c, t):
    k = 14 * math.sin(t * 30)
    for x in (-8, 26):
        c.save()
        c.translate(x, -40)
        c.rotate(k)
        oval(c, 0, -26, 23, 34, dolgu("#e3f6ff", 220))
        c.restore()
    g = yumru(0, 6, 78, 50)
    c.drawPath(g, dolgu("#ffd23b"))
    c.save()
    c.clipPath(g, True)
    for x in (2, 40):
        kutu(c, x, -60, 19, 130, 0, dolgu("#3a3350"))
    c.restore()
    oval(c, -44, -2, 8, 11, dolgu("#35264f"))
    p = skia.Path()
    p.moveTo(-58, 18)
    p.quadTo(-46, 30, -34, 20)
    c.drawPath(p, cizgi("#35264f", 5))


def _sepet(c, t):
    p = skia.Path()
    p.moveTo(-74, -20)
    p.cubicTo(-70, -116, 70, -116, 74, -20)
    c.drawPath(p, cizgi("#a86a35", 15))
    c.drawPath(cokgen((-100, -22), (100, -22), (74, 78), (-74, 78)), yuvarlat("#d59250", 20))
    for i in range(3):
        c.drawLine(-86 + i * 6, 2 + i * 24, 86 - i * 6, 2 + i * 24, cizgi("#b87436", 7))
    kutu(c, -108, -34, 216, 26, 13, dolgu("#b87436"))


def _fircasi(c, t):
    c.save()
    c.rotate(-30 + 6 * math.sin(t * 9))
    c.scale(1.05, 1.05)
    c.translate(36, 6)
    kutu(c, -118, -10, 180, 22, 11, dolgu("#35b6ff"))
    kutu(c, -122, -34, 54, 28, 7, dolgu("#ffffff"))
    for i in range(4):
        c.drawLine(-113 + i * 12, -31, -113 + i * 12, -12, cizgi("#bfe8ff", 4))
    oval(c, -96, -38, 27, 11, dolgu("#7df0c8"))
    c.restore()


def _macun(c, t):
    c.save()
    c.rotate(-18)
    c.drawPath(cokgen((-50, -86), (50, -86), (34, 52), (-34, 52)), yuvarlat("#ffffff", 14))
    c.drawPath(cokgen((-46, -52), (46, -52), (39, 6), (-39, 6)), dolgu("#35d0b0"))
    kutu(c, -20, 52, 40, 32, 8, dolgu("#ff5d6c"))
    kutu(c, -56, -98, 112, 18, 8, dolgu("#d9e6fb"))
    c.restore()


def _kopuk(c, t):
    for x, y, r in ((-44, 20, 50), (34, 34, 42), (4, -38, 56), (68, -30, 26), (-70, -44, 22)):
        yy = y + 7 * math.sin(t * 2.4 + x)
        oval(c, x, yy, r, r, isik("#ffffff", "#a9e4ff", x - r * 0.3, yy - r * 0.3, r * 1.2, 90, 190))
        oval(c, x, yy, r, r, cizgi("#ffffff", 5, 230))
        oval(c, x - r * 0.35, yy - r * 0.4, r * 0.2, r * 0.14, dolgu("#ffffff"))


def _damla(c, t):
    p = skia.Path()
    p.moveTo(0, -96)
    p.cubicTo(30, -40, 66, -6, 66, 34)
    p.cubicTo(66, 78, 34, 98, 0, 98)
    p.cubicTo(-34, 98, -66, 78, -66, 34)
    p.cubicTo(-66, -6, -30, -40, 0, -96)
    p.close()
    c.drawPath(p, gecis("#8fdcff", "#2fa4f5", -90, 98))
    _yuz(c, 26, 0.85)


def _kitap(c, t):
    for s, r in ((-1, "#4aa8ff"), (1, "#4aa8ff")):
        c.drawPath(cokgen((0, -56), (s * 106, -70), (s * 106, 60), (0, 76)), yuvarlat(r, 8))
        c.drawPath(cokgen((0, -48), (s * 94, -60), (s * 94, 48), (0, 64)), yuvarlat("#fffdf5", 6))
        for i in range(3):
            c.drawLine(s * 20, -22 + i * 25, s * 76, -30 + i * 25, cizgi("#cfd3e6", 6))
    c.drawLine(0, -50, 0, 68, cizgi("#cfd3e6", 5))


def _pasta(c, t):
    kutu(c, -84, 2, 168, 78, 18, dolgu("#f3b06b"))
    kutu(c, -84, -22, 168, 46, 22, dolgu("#ff9ec4"))
    for i in range(5):
        oval(c, -66 + i * 33, 22, 15, 17, dolgu("#ff9ec4"))
    for i, r in enumerate(("#4aa8ff", "#ffd84a", "#3ecf8e")):
        x = -42 + i * 42
        kutu(c, x - 7, -72, 14, 52, 5, dolgu(r))
        oval(c, x, -88, 8, 14 + 2 * math.sin(t * 12 + i), dolgu("#ffa21f"))


def _yastik(c, t):
    c.drawPath(yumru(0, 0, 112, 68, 0.82), gecis("#ffffff", "#d6e3ff", -60, 70))
    c.drawPath(yumru(0, 0, 112, 68, 0.82), cizgi("#a9c2ff", 7))
    c.drawPath(_kay(yildiz_yolu(24), -42, -6), dolgu("#ffd84a"))
    c.drawPath(_kay(yildiz_yolu(18), 38, 16), dolgu("#ffb3c4"))


def _gokkusagi(c, t):
    for i, r in enumerate(("#ff5d6c", "#ff9f1c", "#ffd84a", "#3ecf8e", "#4aa8ff", "#8b6bff")):
        q = 108 - i * 13
        c.drawArc(skia.Rect.MakeLTRB(-q, -q + 40, q, q + 40), 180, 180, False, cizgi(r, 14))
    for x in (-84, 84):
        c.save()
        c.translate(x, 46)
        c.scale(0.42, 0.42)
        _bulut(c, t)
        c.restore()


def _kar(c, t):
    c.save()
    c.rotate(t * 26)
    for i in range(6):
        c.rotate(60)
        c.drawLine(0, 0, 0, -92, cizgi("#ffffff", 12))
        for s in (-1, 1):
            c.drawLine(0, -56, s * 24, -80, cizgi("#ffffff", 9))
    oval(c, 0, 0, 14, 14, dolgu("#9fdcff"))
    c.restore()


def _kardanadam(c, t):
    oval(c, 0, 52, 66, 56, isik("#ffffff", "#dbe8fb", -20, 30, 90))
    oval(c, 0, -34, 48, 46, isik("#ffffff", "#dbe8fb", -16, -50, 70))
    kutu(c, -40, -84, 80, 14, 6, dolgu("#3a3350"))
    kutu(c, -27, -120, 54, 42, 8, dolgu("#3a3350"))
    kutu(c, -42, 0, 84, 18, 9, dolgu("#ff5d6c"))
    c.drawPath(cokgen((0, -36), (38, -28), (0, -24)), yuvarlat("#ff8a2b", 5))
    for s in (-1, 1):
        oval(c, s * 17, -46, 6, 7, dolgu("#35264f"))
    for y in (38, 64):
        oval(c, 0, y, 6, 6, dolgu("#35264f"))


def _semsiye(c, t):
    p = skia.Path()
    p.moveTo(0, -20)
    p.lineTo(0, 74)
    p.cubicTo(0, 102, 34, 102, 34, 76)
    c.drawPath(p, cizgi("#7a4a2a", 10))
    k = skia.Path()
    k.moveTo(-106, 4)
    k.cubicTo(-96, -118, 96, -118, 106, 4)
    k.quadTo(70, -22, 36, 4)
    k.quadTo(0, -22, -36, 4)
    k.quadTo(-70, -22, -106, 4)
    k.close()
    c.drawPath(k, dolgu("#ff5d6c"))
    k2 = skia.Path()
    k2.moveTo(-36, 4)
    k2.cubicTo(-34, -60, -12, -88, 0, -88)
    k2.cubicTo(12, -88, 34, -60, 36, 4)
    k2.quadTo(0, -22, -36, 4)
    k2.close()
    c.drawPath(k2, dolgu("#ffd84a"))


def _agac(c, t):
    kutu(c, -17, 10, 34, 92, 9, dolgu("#a06a3c"))
    for x, y, r in ((-46, -8, 46), (44, -10, 46), (0, -52, 58), (0, 2, 46)):
        oval(c, x, y, r, r, dolgu("#4fbf62"))
    for x, y in ((-40, -18), (24, -60), (46, 0), (-6, -6)):
        oval(c, x, y, 11, 11, dolgu("#ff5d6c"))


def _ev(c, t):
    kutu(c, -72, -22, 144, 112, 8, dolgu("#ffe2a8"))
    c.drawPath(cokgen((-100, -14), (0, -100), (100, -14)), yuvarlat("#ff6b5e", 16))
    kutu(c, -20, 26, 42, 64, 10, dolgu("#a8683a"))
    for x in (-54, 34):
        kutu(c, x, 4, 26, 28, 6, dolgu("#8fdcff"))


def _sut(c, t):
    c.drawPath(cokgen((-50, -70), (50, -70), (40, 86), (-40, 86)), yuvarlat("#e6f5ff", 14))
    c.drawPath(cokgen((-46, -36), (46, -36), (38, 80), (-38, 80)), yuvarlat("#ffffff", 12))
    c.drawLine(18, -30, 48, -108, cizgi("#ff5d6c", 10))


def _davul(c, t):
    k = skia.Rect.MakeLTRB(-80, -26, 80, 78)
    c.drawRoundRect(k, 22, 22, dolgu("#ff5d6c"))
    for i in range(5):
        c.drawLine(-76 + i * 38, -14, -57 + i * 38, 62, cizgi("#ffd84a", 6))
    oval(c, 0, -28, 82, 25, dolgu("#fff6e2"))
    oval(c, 0, -28, 82, 25, cizgi("#ffd84a", 9))
    v = 22 * abs(math.sin(t * 8))
    for s in (-1, 1):
        c.drawLine(s * 100, -104 - v, s * 28, -40 - v, cizgi("#a06a3c", 10))
        oval(c, s * 28, -40 - v, 12, 12, dolgu("#a06a3c"))


def _mum(c, t, yanik=True, renk="#4aa8ff"):
    kutu(c, -19, -30, 38, 112, 12, dolgu(renk))
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-19, -30, 38, 112), 12, 12), True)
    for i in range(5):
        c.drawLine(-28, -8 + i * 28, 28, -32 + i * 28, cizgi("#ffffff", 9, 200))
    c.restore()
    c.drawLine(0, -30, 0, -46, cizgi("#4b3a52", 6))
    if yanik:
        b = 1 + 0.08 * math.sin(t * 13)
        oval(c, 0, -76, 62, 62, isik("#ffe27a", "#ffe27a", 0, -76, 62, 130, 0))
        p = skia.Path()
        p.moveTo(3 * math.sin(t * 9), -76 - 44 * b)
        p.cubicTo(32, -84, 27, -44, 0, -44)
        p.cubicTo(-27, -44, -32, -84, 3 * math.sin(t * 9), -76 - 44 * b)
        c.drawPath(p, dolgu("#ff9a1f"))
        oval(c, 0, -60, 10, 15, dolgu("#fff1a8"))
    else:
        for i in range(3):
            q = (t * 0.7 + i / 3) % 1
            oval(c, 12 * math.sin(t * 2 + i * 2), -56 - 66 * q, 7 + 11 * q, 7 + 11 * q, dolgu("#ffffff", int(170 * (1 - q))))


def _mum_sonuk(c, t):
    _mum(c, t, False, "#a9b7cf")


def _hediye(c, t, renk="#8b6bff"):
    kutu(c, -70, -30, 140, 112, 14, gecis(acik(renk, 0.12), renk, -30, 82))
    kutu(c, -14, -30, 28, 112, 0, dolgu("#ffd84a"))
    kutu(c, -80, -52, 160, 40, 12, dolgu(acik(renk, 0.25)))
    kutu(c, -15, -52, 30, 40, 0, dolgu("#ffe27a"))
    for s in (-1, 1):
        c.save()
        c.scale(s, 1)
        c.rotate(-24)
        c.drawPath(yumru(38, -52, 32, 19), cizgi("#ffd84a", 13))
        c.restore()
    oval(c, 0, -58, 14, 13, dolgu("#ffc21f"))


def _dilim(c, t):
    c.drawPath(cokgen((-80, 0), (84, 0), (84, 66), (-80, 66)), yuvarlat("#f7c27e", 14))
    c.drawLine(-72, 34, 78, 34, cizgi("#fff1d6", 13))
    c.drawPath(cokgen((-82, 4), (66, -46), (86, 4)), yuvarlat("#ffb6d3", 20))
    c.drawLine(-80, 6, 84, 6, cizgi("#ff8fbd", 22))
    for x in (-52, -8, 40):
        c.drawLine(x, 8, x, 22, cizgi("#ff8fbd", 18))
    oval(c, 34, -56, 25, 23, isik("#ff8a97", "#f5404e", 26, -64, 34))
    c.drawPath(cokgen((22, -74), (34, -92), (46, -74)), yuvarlat("#3dbb5b", 6))


def parmak(n):
    """Önden görünen sağ el; n parmak açık, kalanlar kapalı."""
    r, k = "#ffcfa8", "#e79f73"
    acilar = [(-19, 104), (-5, 118), (9, 112), (23, 90)]          # işaret, orta, yüzük, serçe

    def f(c, t):
        c.save()
        c.rotate(5 * math.sin(t * 4))
        c.translate(0, 26)
        for tur in (0, 1):                                         # önce koyu dış çizgi, sonra ten
            en = 12 if tur == 0 else 0
            renk = k if tur == 0 else r
            for i, (a, u) in enumerate(acilar):
                if i < min(n, 4):
                    c.save()
                    c.translate(-36 + i * 24, 0)
                    c.rotate(a * 0.8)
                    c.drawLine(0, 0, 0, -u, cizgi(renk, 28 + en))
                    c.restore()
            if n >= 5:
                c.drawLine(-34, 34, -88, -14, cizgi(renk, 30 + en))
            c.drawPath(yumru(0, 30, 54 + en / 2, 52 + en / 2, 0.75), dolgu(renk))
        for i in range(min(n, 4), 4):                              # kapalı parmak boğumları
            oval(c, -36 + i * 24, 2, 14, 17, dolgu(r))
            oval(c, -36 + i * 24, 2, 14, 17, cizgi(k, 5))
        if n < 5:
            c.drawLine(-34, 44, 12, 34, cizgi(k, 32))
            c.drawLine(-34, 44, 12, 34, cizgi(r, 22))
        c.restore()
    return f


def _nota(c, t):
    c.save()
    c.rotate(7 * math.sin(t * 5))
    c.drawLine(-32, 52, -32, -72, cizgi("#8b6bff", 14))
    c.drawLine(58, 34, 58, -90, cizgi("#8b6bff", 14))
    c.drawLine(-32, -70, 58, -88, cizgi("#8b6bff", 26))
    oval(c, -54, 56, 31, 24, dolgu("#8b6bff"))
    oval(c, 36, 38, 31, 24, dolgu("#8b6bff"))
    c.restore()


def _el(c, t):
    c.save()
    c.rotate(12 * math.sin(t * 6))
    r = "#ffcfa8"
    for a, u in ((-34, 62), (-12, 78), (10, 80), (32, 68)):
        c.save()
        c.rotate(a)
        c.drawLine(0, 0, 0, -u - 12, cizgi(r, 27))
        c.restore()
    c.drawLine(28, 34, 78, -2, cizgi(r, 27))
    c.drawPath(yumru(0, 34, 52, 50), dolgu(r))
    c.restore()


def _bas(ad):
    def f(c, t):
        c.save()
        c.scale(0.62, 0.62)
        c.translate(0, 415)
        bas_ciz(c, KARAKTERLER[ad], Poz(kulak=6 * math.sin(t * 4), agiz="a", acik=0.35 + 0.35 * abs(math.sin(t * 6))))
        c.restore()
    return f


def boya(renk):
    def f(c, t):
        for i in range(8):
            a = math.radians(i * 45 + 12)
            d = 78 + 16 * ((i * 7) % 3)
            c.drawLine(0, 0, d * math.cos(a), d * math.sin(a), cizgi(renk, 40 - (i % 3) * 6))
            oval(c, d * math.cos(a), d * math.sin(a), 23 - (i % 3) * 4, 23 - (i % 3) * 4, dolgu(renk))
        oval(c, 0, 0, 74, 72, dolgu(renk))
        oval(c, -24, -28, 24, 15, dolgu("#ffffff", 120))
        _yuz(c, 0, 0.9)
    return f


NESNELER = {
    "gunes": _gunes, "ay": _ay, "yildiz": _yildiz, "bulut": _bulutlu, "cicek": _cicek, "kalp": _kalp, "elma": _elma,
    "portakal": _portakal, "muz": _muz, "cilek": _cilek, "havuc": _havuc, "karpuz": _karpuz, "balon": _balon, "top": _top,
    "araba": _araba, "otobus": _otobus, "tren": _tren, "ucak": _ucak, "gemi": _gemi, "balik": _balik, "kus": _kus,
    "kelebek": _kelebek, "ari": _ari, "sepet": _sepet, "disfircasi": _fircasi, "macun": _macun, "kopuk": _kopuk,
    "damla": _damla, "kitap": _kitap, "pasta": _pasta, "yastik": _yastik, "gokkusagi": _gokkusagi, "kar": _kar,
    "kardanadam": _kardanadam, "semsiye": _semsiye, "agac": _agac, "ev": _ev, "sut": _sut, "davul": _davul,
    "nota": _nota, "el": _el, "mum": _mum, "mum_sonuk": _mum_sonuk, "hediye": _hediye, "dilim": _dilim, "parmak": parmak(5),
    **{f"parmak_{i}": parmak(i) for i in range(1, 6)},
    "bas_tavsan": _bas("pofi"), "bas_kedi": _bas("boncuk"), "bas_ayi": _bas("tonton"), "bas_ordek": _bas("vakvak"),
    "bas_kopek": _bas("karamel"), "bas_koyun": _bas("bulut"), "bas_inek": _bas("minnos"), "bas_kurbaga": _bas("zipzip"),
    "renk_kirmizi": boya("#f5404e"), "renk_mavi": boya("#3d95f5"), "renk_sari": boya("#ffd22e"), "renk_yesil": boya("#3dbb5b"),
    "renk_turuncu": boya("#ff8a1f"), "renk_mor": boya("#9457eb"), "renk_pembe": boya("#ff7fb8"), "renk_beyaz": boya("#ffffff"),
}

SAYI_RENK = ["#ff5d6c", "#ff9f1c", "#2fb36d", "#3d95f5", "#8b6bff", "#ff5da2", "#19b5c9", "#e0701c", "#5b7cff", "#d64fd0"]


def _emoji_kod(ad):
    """Tek parça emojinin karakteri; değilse None. Birleşik (aile, bayrak, ten rengi) emojiler çizilmez."""
    a = str(ad).replace("\ufe0f", "")
    return a if len(a) == 1 and ord(a) > 0x2000 and _emojitipi.unicharToGlyph(ord(a)) else None


def cizilir(ad):
    return ad in NESNELER or _emoji_kod(ad) is not None


def _emoji(c, ad, t):
    e = _emoji_kod(ad)
    if e not in _emoji_resim:                       # vektör çizim pahalı; bir kez büyük boyda çizilip saklanır
        s = skia.Surface(640, 640)
        f = skia.Font(_emojitipi, 460)
        k = skia.Rect.MakeEmpty()
        f.measureText(e, skia.TextEncoding.kUTF8, k)
        s.getCanvas().drawString(e, 320 - k.centerX(), 320 - k.centerY(), f, skia.Paint(AntiAlias=True))
        _emoji_resim[e] = s.makeImageSnapshot()
    c.translate(0, -5 * abs(math.sin(t * 3)))
    c.scale(1 + 0.02 * math.sin(t * 6), 1 - 0.02 * math.sin(t * 6))
    c.drawImageRect(_emoji_resim[e], skia.Rect.MakeXYWH(-128, -128, 256, 256),
                    skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))


def nesne(c, ad, t):
    if ad.startswith("sayi_"):
        n = int(ad[5:])
        oval(c, 0, 0, 98, 98, dolgu("#ffffff"))
        oval(c, 0, 0, 98, 98, cizgi(SAYI_RENK[(n - 1) % 10], 13))
        yazi(c, str(n), 0, 50, 148 if n < 10 else 112, SAYI_RENK[(n - 1) % 10])
        return
    c.save()
    NESNELER[ad](c, t) if ad in NESNELER else _emoji(c, ad, t)
    c.restore()

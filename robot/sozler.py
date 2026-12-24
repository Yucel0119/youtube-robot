"""Şarkı sözleri: okuma, doğrulama, heceleme ve söz -> görsel/hareket eşlemesi."""
import json
import re
import unicodedata
from pathlib import Path

UNLU = "aeıioöuüâîû"
AGIZ = {"a": "a", "â": "a", "e": "e", "ı": "i", "i": "i", "î": "i", "o": "o", "ö": "o", "u": "u", "ü": "u", "û": "u"}
SAYILAR = {"bir": 1, "iki": 2, "üç": 3, "dört": 4, "beş": 5, "altı": 6, "yedi": 7, "sekiz": 8, "dokuz": 9, "on": 10}

# (nesne, kökler) -- "=" ile başlayan kök yalnızca tam kelimeyle eşleşir ("sarı" var, "sarıldı" yok).
NESNE_KOK = [
    ("bas_ayi", "=ayı =ayıcık =ayılar"), ("ay", "=ay =aydede =ay'a"), ("gunes", "güneş"), ("yildiz", "yıldız"), ("bulut", "bulut"),
    ("cicek", "çiçe"), ("kalp", "kalp kalb sevgi"), ("elma", "elma"), ("portakal", "portakal"), ("muz", "=muz =muzlar =muzu"),
    ("cilek", "çile"), ("havuc", "havu"), ("karpuz", "karpuz"), ("balon", "=balon =balonlar =balonum =balonu"),
    ("top", "=top =topu =topum =toplar"), ("araba", "araba"), ("otobus", "otobüs"), ("tren", "tren"), ("ucak", "uçak uçağ"),
    ("gemi", "gemi"), ("balik", "balı"), ("kus", "=kuş =kuşlar =kuşu =kuşum"), ("kelebek", "kelebe"), ("ari", "=arı =arılar =arıcık"),
    ("sepet", "sepet"), ("disfircasi", "fırça"), ("macun", "macun"), ("kopuk", "köpü baloncu sabun"),
    ("damla", "=su =suyla =suyu =sular damla"), ("kitap", "kitap kitab"), ("pasta", "pasta"), ("yastik", "yastı"),
    ("gokkusagi", "gökkuşa"), ("kardanadam", "kardan"), ("kar", "=kar =karlar kartopu"), ("semsiye", "şemsiye yağmur"),
    ("agac", "ağa"), ("ev", "=ev =evim =evimiz =evde =eve"), ("sut", "=süt =sütü =sütüm =sütler"), ("davul", "davul"),
    ("nota", "şarkı müzi melodi"), ("el", "=el =elini =elleri =ellerini =ellerimi =elim alkış"),
    ("parmak", "parma"), ("mum", "=mum =mumlar =mumu"), ("hediye", "hediye"), ("dilim", "dilim"),
    ("bas_tavsan", "tavşan"), ("bas_kedi", "kedi"), ("bas_kopek", "köpe"), ("bas_ordek", "örde"), ("bas_koyun", "koyun kuzu"),
    ("bas_inek", "=inek ineğ inekle"), ("bas_kurbaga", "kurbağa"),
    ("renk_kirmizi", "kırmızı"), ("renk_mavi", "mavi"), ("renk_sari", "=sarı =sarıdır"), ("renk_yesil", "yeşil"),
    ("renk_turuncu", "turuncu"), ("renk_mor", "=mor =mordur"), ("renk_pembe", "pembe"), ("renk_beyaz", "beyaz"),
]
HAREKET_KOK = [
    ("ufle", "üfle nefes"), ("burun", "burnu"),
    ("fircala", "fırça"), ("zipla", "zıp hop"), ("kaldir", "kaldır yukarı uzan havaya"), ("sallan", "sağa sola salla"),
    ("alkis", "çırp alkış şap"), ("uyu", "uyu uyku yastı ninni rüya =gözünü"), ("yika", "yıka çalkala"), ("don", "=dön döne döner dönü döndü"),
    ("kos", "koş yürü"), ("uc", "uçu uçar uçal"), ("saril", "sarıl kucak paylaş"), ("elsalla", "günaydın merhaba hoşça selam görüş"),
    ("mutlu", "gül mutlu neşe"),
]
YASAK = ("öldür ölüm ölü kan silah bıçak tabanca savaş döv vur kavga aptal salak gerizekalı çirkin şişko nefret intihar sigara "
         "alkol bira şarap kumar seks çıplak lanet cehennem şeytan korkunç canavar yakışıklı reklam satın abone").split()


def kucuk(m):
    return m.replace("I", "ı").replace("İ", "i").lower()


def yalin(m):
    """Karşılaştırma için sadeleştir: harf dışını at, Türkçe harfleri düzleştir."""
    m = kucuk(m).translate(str.maketrans("ığüşöçâîû", "igusocaiu"))
    m = unicodedata.normalize("NFKD", m)
    return re.sub(r"[^a-z0-9]", "", m)


def kelimeler(satir):
    return [k for k in satir.split() if yalin(k)]


def hecele(kelime):
    k = re.sub(r"[^a-zçğıöşüâîû]", "", kucuk(kelime))
    yer = [i for i, h in enumerate(k) if h in UNLU]
    if len(yer) <= 1:
        return [k]
    sinir = [0]
    for a, b in zip(yer, yer[1:]):
        sinir.append(b if b - a == 1 else b - 1)
    sinir.append(len(k))
    return [k[a:b] for a, b in zip(sinir, sinir[1:])]


def hece_agzi(hece):
    for h in hece:
        if h in AGIZ:
            return AGIZ[h]
    return "e"


def _duz(kelime):
    return kucuk(kelime).strip(".,!?;:\"“”")


def _bul(kelime, tablo):
    k = _duz(kelime)
    for ad, kokler in tablo:
        for kok in kokler.split():
            if (kok[0] == "=" and k == kok[1:]) or (kok[0] != "=" and k.startswith(kok)):
                return ad
    return None


# Kısa kökler yalnızca isim ekleriyle eşleşir: "at" -> atlar, atı, atın; "attı", "atla" değil.
_ISIM_EKI = re.compile(r"(l[ae]r.*|[ıiuü](m|n|mız|miz|muz|müz|nın|nin|nun|nün|mı|mi|nı|ni)?|n[ıiuü]n|y[ıiuü]|d[ae]|s[ıiuü]|'.*)?")


def ozel_nesne(kelime, ek):
    """Bölümün kendi "nesneler" tablosu: kelime kökü -> emoji."""
    k = _duz(kelime)
    for kok, em in sorted((ek or {}).items(), key=lambda x: -len(x[0])):
        kok = kucuk(kok).strip("= ")
        if k.startswith(kok) and (len(kok) > 3 or _ISIM_EKI.fullmatch(k[len(kok):])):
            return em
    return None


def sayi_oku(kel, j, ek=None):
    """j. kelime bir sayıysa (n, saydığı nesne ya da None, nesne kelimesinin yeri); değilse None.

    "Üç elma" -> (3, "elma", j+1). "Dört, beş dilim" -> ikisi de dilim sayar.
    """
    oku = lambda k: SAYILAR.get(kucuk(k).strip(".,!?;:"))
    n = oku(kel[j])
    if not n or (n == 7 and not (j and oku(kel[j - 1])) and j == len(kel) - 1):     # "elmayı yedi" sayı değil
        return None
    i = j + 1
    while i < len(kel) and oku(kel[i]):
        i += 1
    ad = kelime_nesnesi(kel[i], ek) if i < len(kel) else None
    return n, ad, i if ad else None


def kelime_nesnesi(kelime, ek=None):
    return ozel_nesne(kelime, ek) or _bul(kelime, NESNE_KOK)


def nesne_adi(bolum, ad):
    """"say" ve "kapak_nesneler" içindeki ad: robotun kendi çizimi, bölüm tablosundaki kök ya da doğrudan emoji."""
    return (bolum.get("nesneler") or {}).get(ad, ad)


def kelime_hareketi(kelime):
    return _bul(kelime, HAREKET_KOK)


def ace_sozu(sarki):
    """ACE-Step'in beklediği köşeli parantezli söz biçimi."""
    ad = {"kita": "Verse", "nakarat": "Chorus", "kopru": "Bridge"}
    n, parca = 0, ["[Intro]"]
    for b in sarki["bolumler"]:
        n += b["tur"] == "kita"
        etiket = f"[Verse {n}]" if b["tur"] == "kita" else f"[{ad[b['tur']]}]"
        parca.append(etiket + "\n" + "\n".join(b["satirlar"]))
    parca.append("[Outro]")
    return "\n\n".join(parca)


def denetle(bolum):
    """Bölüm dosyasındaki sorunların listesi. Boşsa bölüm kullanılabilir."""
    from .cizim import KARAKTERLER, cizilir
    from .sahneler import SAHNELER

    s = []
    for alan in ("kimlik", "baslik", "kapak_yazi", "aciklama", "sarkilar"):
        if not bolum.get(alan):
            s.append(f"'{alan}' eksik")
    if s:
        return s
    if len(bolum["baslik"]) > 55:
        s.append("baslik 55 karakterden uzun")
    if len([k for k in bolum["kapak_yazi"].split() if not k.isdigit()]) > 3:
        s.append("kapak_yazi en fazla 3 kelime olmalı")
    for kok, em in (bolum.get("nesneler") or {}).items():
        if len(kok.strip("= ")) < 2:
            s.append(f"nesneler: '{kok}' kökü çok kısa")
        if not cizilir(em):
            s.append(f"nesneler: '{kok}' için '{em}' çizilemiyor, tek parça ve yaygın bir emoji kullan")
    for ad in bolum.get("kapak_nesneler") or []:
        if not cizilir(nesne_adi(bolum, ad)):
            s.append(f"kapak_nesneler: bilinmeyen nesne {ad}")
    if not 3 <= len(bolum["sarkilar"]) <= 6:
        s.append("3-6 şarkı olmalı")
    if sum(q.get("sure", 0) for q in bolum["sarkilar"]) < 325:
        s.append("şarkıların toplam süresi en az 325 saniye olmalı (video 5 dakikayı geçsin)")
    for i, q in enumerate(bolum["sarkilar"], 1):
        ad = f"{i}. şarkı"
        for alan in ("ad", "bpm", "ton", "sure", "tarz", "bas", "ekip", "bolumler"):
            if alan not in q:
                s.append(f"{ad}: '{alan}' eksik")
        if any(x.startswith(ad) for x in s):
            continue
        if not 60 <= q["bpm"] <= 140:
            s.append(f"{ad}: bpm 60-140 olmalı")
        if not 50 <= q["sure"] <= 150:
            s.append(f"{ad}: sure 50-150 saniye olmalı")
        for k in [q["bas"], *q["ekip"]]:
            if k not in KARAKTERLER:
                s.append(f"{ad}: bilinmeyen karakter {k}")
        if q.get("say") and not cizilir(nesne_adi(bolum, q["say"])):
            s.append(f"{ad}: bilinmeyen sayma nesnesi {q['say']}")
        satirlar = 0
        for b in q["bolumler"]:
            if b.get("tur") not in ("kita", "nakarat", "kopru"):
                s.append(f"{ad}: bilinmeyen bölüm türü {b.get('tur')}")
            if b.get("sahne") not in SAHNELER:
                s.append(f"{ad}: bilinmeyen sahne {b.get('sahne')}")
            for satir in b.get("satirlar", []):
                satirlar += 1
                h = sum(len(hecele(k)) for k in kelimeler(satir))
                if not 3 <= h <= 12:
                    s.append(f"{ad}: '{satir}' {h} hece (3-12 olmalı)")
                for k in kelimeler(satir):
                    d = re.sub(r"[^a-zçğıöşü]", "", kucuk(k))
                    if any(d == y or (len(y) > 4 and d.startswith(y)) for y in YASAK):
                        s.append(f"{ad}: uygunsuz kelime '{k}'")
        if satirlar < 8:
            s.append(f"{ad}: en az 8 satır söz olmalı")
        # Şarkıya sığacak kadar süre var mı? Giriş 12 sn, satır başına kabaca 8 vuruş.
        gerek = 12 + satirlar * 8 * 60 / q["bpm"]
        if q["sure"] < gerek - 0.5:
            s.append(f"{ad}: {satirlar} satır için {q['sure']} sn kısa, en az {round(gerek)} sn olmalı")
    return s


def oku(yol):
    return json.loads(Path(yol).read_text(encoding="utf-8"))

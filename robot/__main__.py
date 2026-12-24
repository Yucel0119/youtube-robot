"""Kullanım:
  python -m robot konu "Dinozorlar" ["not"]   sıradaki iş bu konu olsun
  python -m robot uret [bolum.json]   seçilen konuyu, yoksa sıradaki hazır bölümü (ya da verilen dosyayı) video yapar
  python -m robot yukle               üretilen videoyu YouTube'a yükler
  python -m robot tam                 üret + yükle
  python -m robot denetle             bütün bölüm dosyalarını kontrol eder
  python -m robot kontrol             gizli anahtarları dener, hiçbir şey yüklemez
GitHub'daki çalışmanın adımları:
  python -m robot sec [elle]          sırası gelen konuyu seçer
  python -m robot yazdir              konuyu şarkı sözlerine ve sahnelere çevirir
  python -m robot bozuldu             çalışma yarıda kaldıysa nedenini konunun altına yazar
"""
import datetime
import json
import os
import sys

from . import konu
from .ortam import CALISMA, KOK, ayarlar, durum, durum_yaz, yaz
from .sozler import denetle, kucuk, oku, yalin

BOLUM = KOK / "bolumler"


def _yeni_yaz(tum, konu=None):
    from .yazar import yeni_bolum

    eski = [f"{b['baslik']}: {b['aciklama']}" for _, b in tum]
    satir = {yalin(s) for _, b in tum for q in b["sarkilar"] for x in q["bolumler"] for s in x["satirlar"]}
    b = yeni_bolum(eski, satir, *((konu["konu"], konu.get("not", "")) if konu else ()))
    no = 1 + max((int(y.name.split("-")[0]) for y, _ in tum if y.name.split("-")[0].isdigit()), default=0)
    b["kimlik"] = f"{no:02d}-{b['kimlik']}"
    if konu:
        b["konu"] = konu["konu"]
        if konu.get("no"):
            b["konu_no"] = konu["no"]
    y = BOLUM / f"{b['kimlik']}.json"
    y.write_text(json.dumps(b, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    yaz(f"Yeni bölüm: {b['baslik']}")
    return y


def bolum_hazirla():
    """Seçilen işin bölüm dosyasını bulur ya da yazdırır. Uygunsuz konuyu kapatıp sıradakine geçer."""
    from .yazar import KonuUygunDegil

    while True:
        i = konu.is_oku()
        yapilan = {v["kimlik"] for v in durum()["yuklenen"]}
        tum = [(y, oku(y)) for y in sorted(BOLUM.glob("*.json"))]
        if i["tur"] == "konu":
            y = next((y for y, b in tum if b["kimlik"] not in yapilan and b.get("konu") and
                      ((i.get("no") and b.get("konu_no") == i["no"]) or kucuk(b["konu"]) == kucuk(i["konu"]))), None)
        else:
            y = next((y for y, b in tum if b["kimlik"] not in yapilan and not b.get("konu")), None)
        try:
            y = y or _yeni_yaz(tum, i if i["tur"] == "konu" else None)
        except KonuUygunDegil as e:
            yaz(f"Konu uygun değil: {e}")
            konu.yorum(i.get("no"), f"Bu konuyu çocuk videosuna çeviremedim: {e}\n\nBaşka bir konu ya da daha sade bir anlatımla yeniden açabilirsin.")
            if konu.kapat(i.get("no"), False) and konu.sec():
                continue
            konu.is_yaz(dict(i, bolum=None))
            konu._bildir(None)
            return None
        konu.is_yaz(dict(i, bolum=str(y)))
        konu._bildir(True)
        return y


def uret(yol=None):
    y = yol or konu.is_oku().get("bolum") or bolum_hazirla()
    if not y:
        return None
    b = oku(y)
    s = denetle(b)
    if s:
        sys.exit("Bölüm dosyasında sorun var:\n- " + "\n- ".join(s))
    yaz(f"Bölüm: {b['baslik']}")
    from .montaj import video
    from .sarki import SarkiHatasi

    try:
        bilgi = video(b, CALISMA / b["kimlik"])
    except SarkiHatasi:
        if b.get("konu"):
            os.unlink(y)                    # sonraki denemede sözler yeniden yazılsın
        raise
    bilgi["konu_no"] = konu.is_oku().get("no")
    (CALISMA / "son.json").write_text(json.dumps(bilgi, ensure_ascii=False, indent=2), encoding="utf-8")
    return bilgi


def yukle():
    from . import youtube

    ayar = ayarlar()["youtube"]
    bilgi = json.loads((CALISMA / "son.json").read_text(encoding="utf-8"))
    d = durum()
    if any(v["kimlik"] == bilgi["kimlik"] for v in d["yuklenen"]):
        yaz("Bu bölüm zaten yüklenmiş, atlandı.")
        return
    tok = youtube.anahtar()
    vid = youtube.yukle(bilgi, ayar, tok)
    adres = f"https://youtu.be/{vid}"
    # Kayıt hemen yazılır ki sonraki adım bozulsa bile aynı video iki kez çıkmasın.
    kayit = dict(kimlik=bilgi["kimlik"], baslik=bilgi["title"], video=adres, gun=konu.is_oku().get("gun") or konu.bugun(),
                 tarih=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M"), gizlilik=ayar["gizlilik"])
    if bilgi.get("konu_no"):
        kayit["konu_no"] = bilgi["konu_no"]
        d.get("deneme", {}).pop(str(bilgi["konu_no"]), None)
    d["yuklenen"].append(kayit)
    durum_yaz(d)
    yaz(f"Yüklendi: {adres} ({ayar['gizlilik']})")
    h = youtube.kapak_koy(vid, bilgi["kapak"], tok)
    not_ = f"Kapak konamadı: {h}. Kanalı youtube.com/verify adresinde telefonla doğrulayın." if h else ""
    yaz(not_ or "Kapak kondu.")
    konu.yayinda(bilgi, adres, ayar["gizlilik"], [not_] if not_ else [])
    konu.IS.unlink(missing_ok=True)


def kontrol():
    from . import youtube

    kotu = []
    try:
        youtube.anahtar()
        yaz("YouTube anahtarları: çalışıyor")
    except youtube.YukleHatasi as e:
        kotu.append(f"YouTube anahtarları: {e}")
    if os.environ.get("GEMINI_API_KEY", "").strip():
        from .yazar import _modeller

        try:
            yaz(f"Gemini anahtarı: çalışıyor ({_modeller(os.environ['GEMINI_API_KEY'].strip())[0]})")
        except Exception as e:
            kotu.append(f"Gemini anahtarı: {e}")
    else:
        kotu.append("Gemini anahtarı: GEMINI_API_KEY eklenmemiş, konudan bölüm yazmak için gerekli")
    if kotu:
        konu.hata_yaz("; ".join(kotu), False)
        sys.exit("\n".join(kotu))


def denetle_hepsi():
    kotu = 0
    for y in sorted(BOLUM.glob("*.json")):
        s = denetle(oku(y))
        kotu += bool(s)
        yaz(f"{y.name}: {'tamam' if not s else ''}" + "".join(f"\n  - {x}" for x in s))
    sys.exit(1 if kotu else 0)


def _hatayla(is_, *a):
    """Hata olursa nedeni saklanır; "bozuldu" adımı onu konunun altına yazar."""
    from .yazar import AnahtarHatasi
    from .youtube import YukleHatasi

    try:
        return is_(*a)
    except (AnahtarHatasi, YukleHatasi) as e:
        konu.hata_yaz(str(e), False)
        sys.exit(f"HATA: {e}")
    except OSError as e:                        # bağlantı ve disk sorunları konunun suçu değil
        konu.hata_yaz(f"Bağlantı ya da dosya sorunu ({type(e).__name__}).", False)
        raise
    except Exception as e:
        konu.hata_yaz(str(e) if isinstance(e, RuntimeError) else f"Beklenmeyen hata: {type(e).__name__}: {e}", True)
        raise


def ana(a):
    ne = a[0] if a else ""
    if ne == "konu" and 2 <= len(a) <= 3:
        konu.elle_konu(*a[1:])
    elif ne == "sec":
        konu.sec(a[1:] == ["elle"])
    elif ne == "yazdir":
        _hatayla(bolum_hazirla)
    elif ne == "uret":
        _hatayla(uret, *a[1:2])
    elif a == ["yukle"]:
        _hatayla(yukle)
    elif a == ["tam"]:
        if _hatayla(uret):
            _hatayla(yukle)
    elif a == ["kontrol"]:
        _hatayla(kontrol)
    elif a == ["bozuldu"]:
        konu.bozuldu()
    elif a == ["denetle"]:
        denetle_hepsi()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    ana(sys.argv[1:])

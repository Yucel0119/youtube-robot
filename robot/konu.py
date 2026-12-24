"""Konu sırası: sahibin GitHub'da açtığı her konu (Issue) bir video isteğidir. Açık = bekliyor, kapalı = bitti."""
import datetime
import json
import os
import re
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

from .ortam import CALISMA, ayarlar, durum, durum_yaz, yaz
from .sozler import kucuk

IS = CALISMA / "is.json"
HATA = CALISMA / "hata.json"
SAAT = ZoneInfo("Europe/Istanbul")
YETKILI = ("OWNER", "MEMBER", "COLLABORATOR")


def bugun():
    return datetime.datetime.now(SAAT).strftime("%Y-%m-%d")


# ---------------------------------------------------------------- GitHub
def _gh(yol, govde=None, yontem=None):
    adres = f"{os.environ.get('GITHUB_API_URL', 'https://api.github.com')}/repos/{os.environ['GITHUB_REPOSITORY']}/{yol}"
    r = urllib.request.Request(adres, method=yontem or ("POST" if govde else "GET"), data=json.dumps(govde).encode() if govde else None, headers={
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json", "Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=30) as c:
        return json.loads(c.read() or "null")


def yorum(no, metin):
    """Konunun altına yazar; yazamazsa iş durmaz."""
    if not no:
        return
    try:
        _gh(f"issues/{no}/comments", {"body": metin})
    except (urllib.error.URLError, KeyError, OSError) as e:
        yaz(f"Konu {no} altına yazılamadı: {e}")


def kapat(no, bitti=True):
    if not no:
        return False
    try:
        _gh(f"issues/{no}", {"state": "closed", "state_reason": "completed" if bitti else "not_planned"}, "PATCH")
        return True
    except (urllib.error.URLError, KeyError, OSError) as e:
        yaz(f"Konu {no} kapatılamadı: {e}")
        return False


def bekleyenler():
    """Sahibin açık konuları, eskiden yeniye. Herkese açık depoda yabancıların açtıkları sayılmaz."""
    sahip = os.environ["GITHUB_REPOSITORY"].split("/")[0].lower()
    return [dict(no=i["number"], konu=(i["title"] or "").strip()[:200], **{"not": (i.get("body") or "").strip()[:1500]})
            for i in _gh("issues?state=open&sort=created&direction=asc&per_page=100")
            if "pull_request" not in i and (i["user"]["login"].lower() == sahip or i.get("author_association") in YETKILI)]


# ---------------------------------------------------------------- iş seçimi
def is_oku():
    return json.loads(IS.read_text(encoding="utf-8")) if IS.exists() else {"tur": "hazir"}


def is_yaz(i):
    CALISMA.mkdir(parents=True, exist_ok=True)
    IS.write_text(json.dumps(i, ensure_ascii=False, indent=2), encoding="utf-8")


def _bildir(var):
    """Workflow'un sonraki adımları bu değere bakar."""
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"var={'1' if var else '0'}\n")


def _isle(k):
    hazir = re.sub(r"[^a-zçğıöşü ]", "", kucuk(k["konu"])).strip() in ("hazır", "hazir", "hazır bölüm", "hazir bölüm", "hazir bolum")
    return dict(k, tur="hazir" if hazir else "konu", gun=bugun())


def sec(elle=False):
    """Bugün yapılacak işi seçer. elle=True: sahibi düğmeye bastı; günlük sınır sayılmaz, konu yoksa hazır bölüm yapılır."""
    a, d = ayarlar()["konu"], durum()
    HATA.unlink(missing_ok=True)
    IS.unlink(missing_ok=True)
    sira = bekleyenler()
    for k in list(sira):                                # yüklenmiş ama kapanmamış konu iki kez yapılmaz
        v = next((v for v in d["yuklenen"] if v.get("konu_no") == k["no"]), None)
        if v:
            yorum(k["no"], f"Bu konunun videosu zaten yayında: {v['video']}")
            kapat(k["no"])
            sira.remove(k)
    yeni = int(os.environ.get("YENI_KONU") or 0)        # bu çalışmayı başlatan konu
    dolu = not elle and sum(v.get("gun") == bugun() for v in d["yuklenen"]) >= a["gunde_en_fazla"]
    secilen = None if dolu or not sira else _isle(sira[0])
    if not sira and not dolu and (elle or a["konu_yoksa"] == "hazir"):
        secilen = dict(tur="hazir", gun=bugun())
    if yeni and (not secilen or secilen.get("no") != yeni) and any(k["no"] == yeni for k in sira):
        n = [k["no"] for k in sira].index(yeni) + (1 if dolu else 0)
        yorum(yeni, f"Konuyu sıraya aldım. Günde {a['gunde_en_fazla']} video yayınlandığı için "
                    f"{'yarın' if n <= 1 else f'{n} gün sonra'} başlayacağım.")
    if secilen:
        is_yaz(secilen)
        yaz(f"Seçilen iş: {secilen.get('konu') or 'hazır bölüm'}")
        if secilen.get("no") and os.environ.get("NE") != "uret" and not d.get("deneme", {}).get(str(secilen["no"])):
            yorum(secilen["no"], "Konuyu aldım, videoyu hazırlıyorum. Yükleme bitince bağlantıyı buraya yazacağım.")
    else:
        yaz("Bugünün videosu tamam, sıradaki konu yarın yapılacak." if dolu else "Bekleyen konu yok, bugün yapılacak iş yok.")
    _bildir(secilen)
    return secilen


def elle_konu(konu, not_=""):
    """Komut satırından ya da 'Run workflow' kutusundan verilen konu."""
    HATA.unlink(missing_ok=True)
    i = _isle({"konu": konu.strip()[:200], "not": not_.strip()[:1500]})
    is_yaz(i)
    _bildir(i)


# ---------------------------------------------------------------- sonuç
def hata_yaz(mesaj, say):
    """say=True: konunun hakkından bir deneme düşer. Anahtar/kota gibi sorunlarda düşmez."""
    CALISMA.mkdir(parents=True, exist_ok=True)
    HATA.write_text(json.dumps({"mesaj": mesaj[:1500], "say": say}, ensure_ascii=False), encoding="utf-8")


def yayinda(bilgi, adres, gizlilik, notlar):
    i = is_oku()
    dk = f"{int(bilgi['sure'] // 60)}:{int(bilgi['sure'] % 60):02d}"
    metin = f"**{bilgi['title']}** {'yayında' if gizlilik == 'public' else f'yüklendi ({gizlilik})'}: {adres}\n\nSüre {dk}." + "".join(f"\n\n{n}" for n in notlar)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(metin + "\n")
    yorum(i.get("no"), metin)
    kapat(i.get("no"))


def bozuldu():
    """Çalışma yarıda kaldı: sebebi konunun altına yazar, hakkı bitmişse konuyu kapatır."""
    i = is_oku()
    no = i.get("no")
    h = json.loads(HATA.read_text(encoding="utf-8")) if HATA.exists() else {
        "mesaj": "Çalışma durduruldu ya da süresi doldu." if os.environ.get("SONUC") == "cancelled" else "Kurulum adımında sorun çıktı.", "say": False}
    yaz(f"Sorun: {h['mesaj']}")
    if not no:
        return
    kayit = f"\n\n[Çalışma kaydı]({os.environ['KAYIT']})" if os.environ.get("KAYIT") else ""
    d, hak = durum(), ayarlar()["konu"]["deneme"]
    if h["say"]:
        n = d.setdefault("deneme", {}).get(str(no), 0) + 1
        d["deneme"][str(no)] = n
        if n >= hak:
            d["deneme"].pop(str(no))            # konu yeniden açılırsa hakkı baştan başlar
        durum_yaz(d)
        if n >= hak:
            yorum(no, f"Video çıkmadı: {h['mesaj']}\n\n{hak} kez denedim, bu konuyu bırakıyorum. Konuyu başka sözlerle yeniden açabilirsin.{kayit}")
            kapat(no, False)
            return
    yorum(no, f"Video çıkmadı: {h['mesaj']}\n\nSıradaki günlük çalışmada yeniden deneyeceğim.{kayit}")

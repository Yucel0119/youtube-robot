"""Bölümü tek videoda birleştirir: açılış + şarkılar + kapanış, kapak ve YouTube metinleri."""
import json
import subprocess
from pathlib import Path

import numpy as np
import skia

from .cizim import NESNELER, SAYI_RENK, Poz, isik, karakter_ciz, nesne, oval, yazi, yazi_gen
from .klip import FPS, SOZ_RENK, Klip, acilis
from .ortam import FFMPEG, ayarlar, yaz
from .sahneler import G, Y, sahne
from .sarki import yap
from .sozler import nesne_adi

RENK = ["#ff5d8f", "#2f9bff", "#ff8a1f", "#7b5cff", "#18b38a", "#e0489b"]
HZ = 48000
ACILIS, KAPANIS = 4.6, 6.0


def cingil(sure, kapanis=False):
    """Açılış/kapanış için küçük çan melodisi (tamamen burada sentezlenir)."""
    n = int(sure * HZ)
    y = np.zeros(n + HZ * 2)
    melodi = [72, 76, 79, 84, 81, 79, 76, 79, 84] if not kapanis else [84, 79, 76, 79, 77, 74, 72, 67, 72]
    bas = [48, 53, 55, 48]
    for i, m in enumerate(melodi):
        t = np.arange(int(HZ * 1.3)) / HZ
        f = 440 * 2 ** ((m - 69) / 12)
        s = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 4.5), (2.76, 0.35, 9), (5.4, 0.12, 16)))
        b = int((0.25 + i * 0.36) * HZ)
        y[b : b + len(s)] += 0.32 * s[: len(y) - b]
    for i, m in enumerate(bas):
        t = np.arange(int(HZ * 0.9)) / HZ
        f = 440 * 2 ** ((m - 69) / 12)
        s = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 3.2)
        b = int((0.25 + i * 0.72) * HZ)
        y[b : b + len(s)] += 0.3 * s[: len(y) - b]
    y = y[:n]
    son = int(0.6 * HZ)
    y[-son:] *= np.linspace(1, 0, son)
    return np.repeat((np.tanh(y * 0.75) * 0.6)[:, None], 2, 1).astype(np.float32)


def _wav(yol):
    ham = subprocess.run([FFMPEG, "-v", "error", "-i", str(yol), "-ac", "2", "-ar", str(HZ), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(ham, np.float32).reshape(-1, 2)


def _ekip(bolum):
    ad = []
    for q in bolum["sarkilar"]:
        for k in [q["bas"], *q["ekip"]]:
            if k not in ad:
                ad.append(k)
    return ad[:5]


def kapak(bolum, yol):
    s = skia.Surface(G, Y)
    c = s.getCanvas()
    sn = bolum.get("kapak_sahne") or bolum["sarkilar"][0]["bolumler"][-1]["sahne"]
    sh = sahne(sn)
    c.save()
    c.translate(G / 2, Y / 2)
    c.scale(1.12, 1.12)
    c.translate(-G / 2, -Y / 2)
    sh.ciz(c, 2.0, 0.3)
    c.restore()
    e = _ekip(bolum)
    pz = [Poz(kol=[128, 12, 40, 100], goz="acik", agiz="a", acik=1.0, bas=-4), Poz(kol=[36, 40, 126, 14], goz="mutlu", agiz="a", acik=0.9, bas=6),
          Poz(kol=[40, 100, 40, 100], goz="mutlu", agiz="e", acik=0.9)]
    yer = [(480, 1130, 1.42), (1450, 1130, 1.36), (965, 1070, 1.0)][: max(1, len(e))]
    for i in sorted(range(len(yer[: len(e)])), key=lambda i: yer[i][2]):
        karakter_ciz(c, e[i], *yer[i], pz[i])
    for i, ad in enumerate((bolum.get("kapak_nesneler") or [])[:2]):
        ad = nesne_adi(bolum, ad)
        x = ([150, 1770] if ad in NESNELER else [225, 1695])[i]
        c.save()
        c.translate(x, 620)
        c.rotate([-10, 10][i])
        c.scale(1.7, 1.7)
        if ad in NESNELER:
            oval(c, 0, 0, 170, 170, isik("#ffffff", "#ffffff", 0, 0, 170, 220, 0))
        nesne(c, ad, 0.4)
        c.restore()
    m = bolum["kapak_yazi"].replace("i", "İ").upper()
    rakam = m.replace(" ", "").isdigit()
    enb = 330 if rakam else 250
    boy = min(enb, enb * 1760 / yazi_gen(m, enb))
    kel = m.split()
    bos = yazi_gen(" ", boy) + boy * (0.3 if rakam else 0.1)
    x = G / 2 - (sum(yazi_gen(k, boy) for k in kel) + bos * (len(kel) - 1)) / 2
    for i, k in enumerate(kel):
        g = yazi_gen(k, boy)
        yazi(c, k, x + g / 2, 62 + boy * 0.72, boy, SAYI_RENK[(int(k) - 1) % 10] if rakam else ["#ffd84a", "#ffffff", "#7df0c8"][i % 3],
             "#ffffff" if rakam else "#2b2140", boy * 0.24)
        x += g + bos
    k2 = skia.Surface(1280, 720)
    k2.getCanvas().drawImageRect(s.makeImageSnapshot(), skia.Rect.MakeWH(1280, 720), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    k2.makeImageSnapshot().save(str(yol), skia.kJPEG, 92)


def metinler(bolum, zaman, ayar):
    """YouTube başlık, açıklama ve etiketleri. YouTube sınırlarına uyar (100 / 5000 / 500)."""
    ek = " | " + ayar["baslik_eki"]
    baslik = bolum["baslik"] + (ek if len(bolum["baslik"] + ek) <= 100 else "")
    sat = [bolum["aciklama"], "", "Bu videodaki şarkılar:"]
    for t, ad in zaman:
        sat.append(f"{int(t // 60):02d}:{int(t % 60):02d} {ad}")
    sat += ["", "Şarkı sözleri", ""]
    for q in bolum["sarkilar"]:
        sat.append("♪ " + q["ad"])
        gorulen = set()
        for b in q["bolumler"]:
            blok = "\n".join(b["satirlar"])
            if blok not in gorulen:
                gorulen.add(blok)
                sat += [blok, ""]
    sat += [ayar["aciklama_sonu"]]
    ac = "\n".join(sat).replace("<", "").replace(">", "")[:4900]
    et, top = [], 0
    for e in [*bolum.get("etiketler", []), *ayar["etiketler"]]:
        if e not in et and top + len(e) + 3 < 480:
            et.append(e)
            top += len(e) + 3
    return dict(title=baslik, description=ac, tags=et)


def video(bolum, klasor):
    """Bölümün tamamını üretir, bilgilerini döner."""
    ayar = ayarlar()
    klasor = Path(klasor)
    klasor.mkdir(parents=True, exist_ok=True)
    parca, sesler, zaman, t = [], [], [], 0.0

    def ekle(yol, ses, sure):
        nonlocal t
        n = int(round(sure * FPS)) * HZ // FPS
        ses = ses[:n] if len(ses) >= n else np.vstack([ses, np.zeros((n - len(ses), 2), np.float32)])
        parca.append(yol)
        sesler.append(ses)
        t += n / HZ

    sarkilar = []
    for i, q in enumerate(bolum["sarkilar"]):
        yaz(f"Şarkı {i + 1}/{len(bolum['sarkilar'])}: {q['ad']}")
        sarkilar.append(yap(q, klasor, i + 1, ayar["sarki"]))
    yaz("Açılış çiziliyor")
    acilis(klasor / "k0.mp4", bolum["baslik"], _ekip(bolum), ACILIS)
    ekle(klasor / "k0.mp4", cingil(ACILIS), ACILIS)
    for i, (q, b) in enumerate(zip(bolum["sarkilar"], sarkilar)):
        yol = klasor / f"k{i + 1}.mp4"
        sure = round(b["sure"] * FPS) / FPS
        yaz(f"Animasyon {i + 1}/{len(sarkilar)}: {q['ad']} ({sure:.0f} sn)")
        Klip(q, b["satirlar"], b["vurus"], sure, RENK[i % len(RENK)], bolum.get("nesneler"),
             [nesne_adi(bolum, n) for n in bolum["kapak_nesneler"]] if bolum.get("nesneler") and bolum.get("kapak_nesneler") else ()).yaz(yol, lambda p: yaz(f"  %{p * 100:.0f}"))
        zaman.append((t if i else 0.0, q["ad"]))        # YouTube bölümleri 00:00 ile başlamalı ve 10 sn'den uzun olmalı
        ekle(yol, _wav(b["wav"]), sure)
    son_sahne = "gece" if bolum["sarkilar"][-1]["bolumler"][-1]["sahne"] == "gece" else "disko"
    acilis(klasor / "k9.mp4", ayar["kapanis_yazi"], _ekip(bolum), KAPANIS, son_sahne)
    ekle(klasor / "k9.mp4", cingil(KAPANIS, True), KAPANIS)

    tum = np.concatenate(sesler)
    (klasor / "liste.txt").write_text("".join(f"file '{p.name}'\n" for p in parca))
    cikti = klasor / f"{bolum['kimlik']}.mp4"
    # ffmpeg'in varsayılan AAC yöntemi ara sıra tek bir "çıt" üretiyor; "fast" üretmiyor. Yine de sonuç ölçülür.
    for kazanc in (1.0, 0.85, 0.7):
        subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(klasor / "liste.txt"),
                        "-f", "f32le", "-ar", str(HZ), "-ac", "2", "-i", "-", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-af", f"volume={kazanc},alimiter=limit=0.89:level=false", "-c:a", "aac", "-aac_coder", "fast", "-b:a", "256k",
                        "-movflags", "+faststart", str(cikti)], input=tum.tobytes(), check=True)
        tepe = float(np.abs(_wav(cikti)).max())
        if tepe <= 1.0:
            break
        yaz(f"  ses tepesi {tepe:.2f}, daha düşük düzeyle yeniden yazılıyor")
    kapak(bolum, klasor / "kapak.jpg")
    bilgi = dict(video=str(cikti), kapak=str(klasor / "kapak.jpg"), sure=round(t, 1), kimlik=bolum["kimlik"],
                 puanlar=[b["puan"] for b in sarkilar], **metinler(bolum, zaman, ayar))
    (klasor / "bilgi.json").write_text(json.dumps(bilgi, ensure_ascii=False, indent=2), encoding="utf-8")
    yaz(f"Video hazır: {cikti.name}, {t / 60:.1f} dakika, {cikti.stat().st_size / 1e6:.0f} MB")
    return bilgi

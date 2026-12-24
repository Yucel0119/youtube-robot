"""Sözlerden şarkı üretir (ACE-Step 1.5), dinleyip en anlaşılır denemeyi seçer."""
import json
import os
import random
import subprocess
import time
from pathlib import Path

from .hizala import dinle_hizala, sagir, ses_oku, vuruslar
from .ortam import FFMPEG, KOK, yaz
from .sozler import ace_sozu

ACE = Path(os.environ.get("ACE_KLASOR", KOK / "motor" / "acestep.cpp" / "build"))
MODEL = Path(os.environ.get("ACE_MODEL", KOK / "motor" / "models"))


class SarkiHatasi(RuntimeError):
    """Sözler anlaşılır çıkmadı; bölümün sözleri yeniden yazılmalı."""


def istek(q, tohum, ayar):
    return {
        "lm_model": ayar["lm"], "synth_model": ayar["dit"], "caption": q["tarz"], "lyrics": ace_sozu(q),
        "duration": q["sure"], "bpm": q["bpm"], "keyscale": q["ton"], "timesignature": "4", "vocal_language": "tr",
        "seed": tohum, "inference_steps": 8, "guidance_scale": 1.0, "shift": 3.0, "output_format": "wav16",
    }


def _calistir(komut, klasor):
    ortam = {"ACE_THREADS": str(os.cpu_count() or 2), **os.environ}
    r = subprocess.run([str(x) for x in komut], cwd=klasor, env=ortam, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    if r.returncode:
        raise RuntimeError(f"{Path(komut[0]).name} hata verdi ({r.returncode}):\n" + "\n".join(r.stdout.splitlines()[-12:]))


def uret_ses(q, klasor, ad, tohum, ayar):
    """Bir deneme: LM -> DiT -> VAE. Çıktı wav yolu."""
    klasor.mkdir(parents=True, exist_ok=True)
    for f in klasor.glob(f"{ad}*"):
        f.unlink()
    (klasor / f"{ad}.json").write_text(json.dumps(istek(q, tohum, ayar), ensure_ascii=False), encoding="utf-8")
    _calistir([ACE / "ace-lm", "--models", MODEL, "--request", f"{ad}.json", "--max-seq", "2048"], klasor)
    _calistir([ACE / "ace-synth", "--models", MODEL, "--request", f"{ad}0.json",
               "--vae-chunk", ayar["vae_parca"], "--vae-overlap", ayar["vae_ortusme"]], klasor)
    return next(klasor.glob(f"{ad}0*.wav"))


def _bitir(q, en, son):
    """Boş kuyruğu keser, ses düzeyini eşitler, vuruşları bulur."""
    son_soz = en["satirlar"][-1]["son"]
    kes = min(en["sure"], son_soz + 12.0)
    sonme = min(1.6, max(0.25, kes - son_soz))      # son kelimeyi kısma
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", en["ham"], "-t", f"{kes:.3f}",
                    "-af", f"loudnorm=I=-15:TP=-1.5:LRA=11,afade=t=in:d=0.05,afade=t=out:st={kes - sonme:.3f}:d={sonme:.3f}",
                    "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(son)], check=True)
    en.update(wav=str(son), sure=kes, vurus=vuruslar(son, q["bpm"]))


def yap(q, klasor, no, ayar):
    """Şarkıyı üretir; {wav, satirlar, vurus, puan, sure} döner. Yarım kalırsa kaldığı yerden sürer."""
    klasor = Path(klasor)
    bilgi = klasor / f"sarki{no}.json"
    if bilgi.exists():
        b = json.loads(bilgi.read_text(encoding="utf-8"))
        if b["sozler"] == ace_sozu(q):
            return b
    en = None
    for d in range(ayar["deneme"]):
        t = time.time()
        wav = uret_ses(q, klasor / "ham", f"s{no}d{d}", random.randrange(1, 2**31), ayar)
        sure = len(ses_oku(wav, 8000)) / 8000
        puan, bulunan, satirlar = dinle_hizala(q, wav, sure, ayar["dinleme_modeli"], ayar["iyi_puan"])
        sagir()
        yaz(f"  {q['ad']} | deneme {d + 1}: söz doğruluğu %{puan * 100:.0f}, kelime %{bulunan * 100:.0f}, {time.time() - t:.0f} sn")
        if en is None or puan > en["puan"]:
            en = dict(ham=str(wav), puan=round(puan, 3), bulunan=round(bulunan, 3), satirlar=satirlar, sure=sure, sozler=ace_sozu(q))
        if puan >= ayar["iyi_puan"]:
            break
    if en["puan"] < ayar["en_az_puan"]:
        raise SarkiHatasi(f"'{q['ad']}' şarkısı anlaşılır çıkmadı (en iyi %{en['puan'] * 100:.0f}). Bölüm yayınlanmadı.")
    _bitir(q, en, klasor / f"sarki{no}.wav")
    bilgi.write_text(json.dumps(en, ensure_ascii=False), encoding="utf-8")
    return en

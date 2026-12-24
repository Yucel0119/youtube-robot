"""Yollar, ayarlar ve ortak küçük işler."""
import json
import os
import shutil
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
CALISMA = Path(os.environ.get("ROBOT_CALISMA", KOK / "calisma"))
DURUM = KOK / "durum.json"


def _ffmpeg():
    if os.environ.get("FFMPEG"):
        return os.environ["FFMPEG"]
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def __getattr__(ad):
    # ffmpeg yolu ilk istendiğinde aranır; konu seçimi paketler kurulmadan da çalışsın.
    if ad == "FFMPEG":
        globals()["FFMPEG"] = _ffmpeg()
        return globals()["FFMPEG"]
    raise AttributeError(ad)


def ayarlar():
    return json.loads((KOK / "ayarlar.json").read_text(encoding="utf-8"))


def durum():
    return json.loads(DURUM.read_text(encoding="utf-8")) if DURUM.exists() else {"yuklenen": []}


def durum_yaz(d):
    DURUM.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def yaz(m):
    print(m, flush=True)

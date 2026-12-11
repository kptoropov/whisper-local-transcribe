# -*- coding: utf-8 -*-
"""Локальная расшифровка аудио (голосовые, кружки, видео) через faster-whisper.
Пример: python transcribe.py voice1.ogg voice2.ogg --lang ru
"""
import os, sys, argparse, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "pylib"))
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")  # hf-xet падает на этой машине (os error 998)
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser()
ap.add_argument("files", nargs="+")
ap.add_argument("--model", default="large-v3-turbo")
ap.add_argument("--lang", default="ru", help="код языка или auto")
ap.add_argument("--device", default="cpu")
ap.add_argument("--timestamps", action="store_true")
a = ap.parse_args()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
t0 = time.time()
local = os.path.join(HERE, "models", a.model)
m = WhisperModel(local if os.path.isfile(os.path.join(local, "model.bin")) else a.model, device=a.device, compute_type="int8", download_root=os.path.join(HERE, "models"),
                 cpu_threads=max(1, (os.cpu_count() or 4) - 2))
for f in a.files:
    segs, info = m.transcribe(f, language=None if a.lang == "auto" else a.lang, beam_size=5, vad_filter=True)
    print("=== %s (%.1f с, язык %s)" % (os.path.basename(f), info.duration, info.language))
    for s in segs:
        print(("[%5.1f–%5.1f] " % (s.start, s.end) if a.timestamps else "") + s.text.strip())
print("--- готово за %.1f с" % (time.time() - t0), file=sys.stderr)

# -*- coding: utf-8 -*-
"""Локальная расшифровка аудио (голосовые, кружки, видео) через faster-whisper.
Пример: python transcribe.py voice1.ogg voice2.ogg --lang ru --srt
"""
import os, sys, argparse, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "pylib"))
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")  # hf-xet падает на этой машине (os error 998)
from faster_whisper import WhisperModel


def srt_stamp(seconds):
    ms = int(round(max(0.0, seconds) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def write_srt(path, segments):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for i, seg in enumerate(segments, 1):
            fh.write("%d\n%s --> %s\n%s\n\n" % (i, srt_stamp(seg.start), srt_stamp(seg.end), seg.text.strip()))


ap = argparse.ArgumentParser()
ap.add_argument("files", nargs="+")
ap.add_argument("--model", default="large-v3-turbo")
ap.add_argument("--lang", default="ru", help="код языка или auto")
ap.add_argument("--device", default="cpu")
ap.add_argument("--timestamps", action="store_true")
ap.add_argument("--srt", action="store_true", help="сохранить субтитры рядом с файлом (.srt)")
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
    kept = []
    for s in segs:
        kept.append(s)
        print(("[%5.1f–%5.1f] " % (s.start, s.end) if a.timestamps else "") + s.text.strip())
    if a.srt:
        out = os.path.splitext(f)[0] + ".srt"
        write_srt(out, kept)
        print("--- субтитры: %s (%d реплик)" % (out, len(kept)), file=sys.stderr)
print("--- готово за %.1f с" % (time.time() - t0), file=sys.stderr)

# -*- coding: utf-8 -*-
"""Голосовые и кружки из открытого чата Telegram Web (вкладка браузера Factory) -> файлы -> расшифровка.

  python tg_voice.py --list
  python tg_voice.py --out "D:\\AI Work\\_tmp\\voice\\chat" [--ids message-1 message-2] [--transcribe]

Нужен браузер Factory (переменная AGENT_BROWSER_CDP) с открытым нужным чатом на web.telegram.org/a/.
Звук при скачивании выключается: плеер запускается без звука и сразу ставится на паузу.
"""
import os, sys, json, base64, re, shutil, subprocess, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
AB = shutil.which("agent-browser") or "agent-browser"
CDP = os.environ.get("AGENT_BROWSER_CDP")

def ab(*args, stdin=None, timeout=60):
    r = subprocess.run([AB, "--cdp", CDP, *args], input=stdin, capture_output=True, text=True, encoding="utf-8", timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError("agent-browser %s: %s %s" % (args[0], r.stdout.strip(), r.stderr.strip()))
    return r.stdout

def page_js(name):
    out = ab("eval", "--stdin", stdin=open(os.path.join(HERE, name), encoding="utf-8").read()).strip()
    v = json.loads(out)
    return json.loads(v) if isinstance(v, str) else v

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--ids", nargs="*")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--transcribe", action="store_true")
    a = ap.parse_args()
    if not CDP:
        sys.exit("AGENT_BROWSER_CDP не задан: нужен браузер Factory с открытым Telegram Web")
    info = page_js("tg_voice_list.js")
    print("Чат:", info["chat"])
    items = [it for it in info["items"] if not a.ids or it["id"] in a.ids]
    for it in items:
        print("  %-16s %-6s %-6s %-5s %s" % (it["id"], it["date"], it["time"], it["dur"], "я" if it["own"] else "собеседник"))
    if a.list:
        return
    os.makedirs(a.out, exist_ok=True)
    saved = []
    for it in items:
        ab("eval", "window.__vtLast = null")
        ab("scrollintoview", "#" + it["id"])
        ab("click", "#%s %s" % (it["id"], ".RoundVideo" if it["kind"] == "round" else ".toggle-play"))
        r = page_js("tg_voice_fetch.js")
        if r.get("error"):
            print("  %s: ошибка %s" % (it["id"], r["error"])); continue
        ext = "mp4" if re.search("mp4|video", r["mime"]) else "mp3" if "mpeg" in r["mime"] else "ogg"
        who = "я" if it["own"] else "собеседник"
        name = re.sub(r'[\\/:*?"<>|]', "_", "%s %s %s %s.%s" % (it["date"], it["time"].replace(":", "-"), who, it["id"], ext))
        p = os.path.join(a.out, name)
        open(p, "wb").write(base64.b64decode(r["b64"]))
        print("  сохранено: %s (%d байт)" % (p, r["size"]))
        saved.append(p)
    if a.transcribe and saved:
        subprocess.run([sys.executable, os.path.join(HERE, "transcribe.py"), *saved])

if __name__ == "__main__":
    main()

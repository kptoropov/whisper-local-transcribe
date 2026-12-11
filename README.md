# whisper-local-transcribe

Local, offline transcription of voice messages, video notes and audio or video files.
Everything runs on this machine: faster-whisper on the CPU with int8 weights, no audio ever leaves the computer.

## What is here

| File | Purpose |
| --- | --- |
| `transcribe.py` | Transcribe any file faster-whisper can decode (ogg, mp3, m4a, wav, mp4) and print the text per segment |
| `tg_voice.py` | Pull voice messages and video notes out of an open Telegram Web tab, save them as files, then hand them to `transcribe.py` |
| `tg_voice_list.js` | Page script that lists the voice messages currently loaded in the chat |
| `tg_voice_fetch.js` | Page script that intercepts the player URL and hands the audio back in chunks |

## Requirements

- Windows, Python 3.13
- `pylib/` next to the scripts with faster-whisper and its dependencies (around 1 GB, not in this repository)
- `models/large-v3-turbo/` with `model.bin`, `config.json`, `preprocessor_config.json`, `tokenizer.json`, `vocabulary.json` (1.6 GB)

Both are kept out of version control on purpose: they are big and easy to rebuild.

## Usage

```powershell
python transcribe.py voice1.ogg voice2.ogg --lang ru
```

Flags:

- `--timestamps` prints `[start–end]` in front of every segment
- `--lang auto` detects the language instead of assuming Russian
- `--model small` switches to the small model: faster, less accurate
- `--device` defaults to `cpu`

Telegram Web, with the chat open in a browser that exposes a CDP endpoint:

```powershell
python tg_voice.py --list
python tg_voice.py --out "D:\voice\chat" --transcribe
```

## A note on the repository

This is a snapshot of a tool that has been in daily use since 29 November 2026, published as it is.
The issues track the backlog that used to live in comments inside the scripts and in a text file next to them.

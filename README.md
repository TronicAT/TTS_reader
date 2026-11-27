# TTS_reader

Text-to-speech reader for text files, with a **swappable voice engine**
(local & free now, cloud later). More enhanced than common TTS applications —
the goal is multiple AI-generated speech styles.

Currently at **M1**: a working command-line pipeline that reads a `.txt` file
aloud with a local, offline [Piper](https://github.com/OHF-Voice/piper1-gpl)
voice (Finnish included).

## Quick start

```bash
# 1. Set up an isolated environment and install the TTS engine
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 2. Download a Finnish voice model (~63 MB) into ./voices
.venv/bin/python -m piper.download_voices fi_FI-harri-medium --download-dir voices

# 3. Read a file aloud
PYTHONPATH=src .venv/bin/python -m tts_reader.cli samples/sample_fi.txt
```

### Useful options

```bash
# See how the text was split into sentences — no voice model needed
... -m tts_reader.cli samples/sample_fi.txt --dry-run

# Speak slower (0.9) or faster (>1), and save to a WAV instead of playing
... -m tts_reader.cli book.txt --speed 0.9 --save out/book.wav

# Use a different voice model
... -m tts_reader.cli book.txt --model voices/fi_FI-harri-medium.onnx
```

## How it's built

The code is split into layers that don't know about each other's internals, so
each can be swapped or extended independently:

```
file ─▶ loaders ─▶ segmentation ─▶ tts (engine) ─▶ playback ─▶ speakers
        (.txt)      sentences       Piper           paplay/aplay
```

| Layer | Package | Role | Extend by… |
|-------|---------|------|------------|
| Loaders | `tts_reader.loaders` | File → plain text | adding a `TextLoader` subclass + registering it |
| Segmentation | `tts_reader.segmentation` | Text → sentences | tuning `segmenter.py` |
| TTS engine | `tts_reader.tts` | Text → WAV audio | adding a `TTSEngine` subclass (e.g. a cloud voice) |
| Playback | `tts_reader.playback` | Play WAV audio | the GUI will drive this (M3) |
| Pipeline / CLI | `tts_reader.pipeline`, `.cli` | Wire it together | — |

The two key seams for the future:
- **New input formats** (PDF / Markdown / image-OCR) → new loaders only.
- **New voices** (ElevenLabs / OpenAI / Azure) → new engines only.

## Roadmap

- [x] **M1** — minimal pipeline: `.txt` → sentences → Piper → audio (CLI)
- [ ] **M2** — engine interface hardening, chunk queue, play/pause/speed controls
- [ ] **M3** — desktop GUI (PySide6): open file, controls, highlight current sentence
- [ ] **M4** — extras: save as MP3, PDF/MD/PNG loaders, cloud voice engine

## Requirements

- Python 3.10+
- A Linux audio player for live playback: `paplay`, `aplay`, or `ffplay`
- Voice models are **not** committed (see `.gitignore`); download them as above.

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

## Tutorial: from zero to spoken text

A step-by-step walkthrough for a fresh checkout.

### 1. Get the code and a Python environment

```bash
git clone https://github.com/TronicAT/TTS_reader.git
cd TTS_reader

# A virtual environment keeps these packages isolated from your system Python
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

### 2. Get a voice

Voices are separate model files (not included in the repo). See what's on
offer, then download one by short name:

```bash
PYTHONPATH=src .venv/bin/python -m tts_reader.cli --list-voices
PYTHONPATH=src .venv/bin/python -m tts_reader.cli --download-voice harri
```

See [Voices](#voices) below for all choices, including a more natural-sounding
community voice (`asmo`).

### 3. Check your audio works

Live playback uses a system player. On most Linux desktops one is already
installed — confirm with:

```bash
which paplay aplay ffplay   # at least one should print a path
```

### 4. Read something

Start with the included sample to confirm everything is wired up:

```bash
PYTHONPATH=src .venv/bin/python -m tts_reader.cli samples/sample_fi.txt
```

You should hear the sample read aloud. Now try your own file:

```bash
PYTHONPATH=src .venv/bin/python -m tts_reader.cli /path/to/your.txt
```

### 5. Tune it

```bash
# Preview how the text is split into sentences — no audio, no voice needed.
# Great for checking a new file before committing to a long read.
PYTHONPATH=src .venv/bin/python -m tts_reader.cli your.txt --dry-run

# Slower, calmer pace (0.9). Use >1.0 to speed up.
PYTHONPATH=src .venv/bin/python -m tts_reader.cli your.txt --speed 0.9

# Render to an audio file instead of playing live (good for long texts).
PYTHONPATH=src .venv/bin/python -m tts_reader.cli your.txt --save out/your.wav

# Pick a voice by short name (see --list-voices). --download fetches it if missing.
PYTHONPATH=src .venv/bin/python -m tts_reader.cli your.txt --voice asmo --download
```

> **Tip:** tired of typing `PYTHONPATH=src .venv/bin/python -m tts_reader.cli`?
> Install the project into the venv once with `.venv/bin/pip install -e .`,
> then just run `.venv/bin/tts-reader your.txt`.

### All command-line options

| Option | What it does | Default |
|--------|--------------|---------|
| `file` | The text file to read | — |
| `--voice NAME` | Pick a voice by short name (see `--list-voices`) | `harri` |
| `--download` | Download the chosen `--voice` first if it's missing | off |
| `-m`, `--model` | Explicit path to a `.onnx` voice model (overrides `--voice`) | — |
| `--speed` | Speed multiplier: `1.0` normal, `>1` faster, `<1` slower | `1.0` |
| `--save OUT.wav` | Write audio to a file instead of playing it live | off |
| `--dry-run` | Print the sentence split and exit (no voice model needed) | off |
| `--list-voices` | List known voices and whether they're installed, then exit | — |
| `--download-voice NAME` | Download a voice by short name, then exit | — |

## Voices

Finnish has limited free/offline voices. The app ships a small catalogue so you
can pick a voice by short name and switch freely — handy for comparing, and the
basis for a voice dropdown in the GUI later.

List them and their install status:

```bash
PYTHONPATH=src .venv/bin/python -m tts_reader.cli --list-voices
```

| Short name | Language | How natural | Source |
|------------|----------|-------------|--------|
| `harri` *(default)* | Finnish | Decent | Official Piper voice |
| `harri-low` | Finnish | Rougher, faster/lighter | Official Piper voice |
| `asmo` | Finnish | Often more natural | Community (F5-TTS-derived) |

Download and use any of them by name — `--download` fetches it on first use:

```bash
# Download ahead of time…
PYTHONPATH=src .venv/bin/python -m tts_reader.cli --download-voice asmo

# …or download-on-demand while reading
PYTHONPATH=src .venv/bin/python -m tts_reader.cli your.txt --voice asmo --download
```

Adding another voice is a one-line entry in `src/tts_reader/catalog.py`
(no other code changes). Any Piper `.onnx` model also works directly via
`--model /path/to/voice.onnx`.

**Want ElevenLabs-level naturalness?** No free *offline* Finnish voice reaches
that today. The realistic paths are a heavier local model (e.g. F5-TTS Finnish,
needs more compute) or a cloud voice — both planned as a swappable engine in
**M4**, so switching won't disturb the rest of the app.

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

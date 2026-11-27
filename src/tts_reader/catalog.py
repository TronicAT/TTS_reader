"""A small catalogue of known voices, selectable by short name.

This lets users (and, later, the GUI) pick a voice with `--voice asmo`
instead of a full model path, and download voices on demand. Adding a voice
is one entry here; nothing else needs to change.
"""

from __future__ import annotations

import subprocess
import sys
import urllib.request
from dataclasses import dataclass
from pathlib import Path

DEFAULT_VOICES_DIR = Path("voices")
DEFAULT_VOICE = "harri"


@dataclass(frozen=True)
class Voice:
    """Metadata and download info for one voice model."""

    key: str              # short name used on the CLI, e.g. "asmo"
    model_filename: str   # the .onnx file name on disk
    language: str         # human label, e.g. "Finnish"
    naturalness: str      # rough quality note shown in --list-voices
    description: str
    # Exactly one download source is set:
    piper_name: str | None = None   # downloadable via piper.download_voices
    url_base: str | None = None     # direct download base URL (…/resolve/main)

    def model_path(self, voices_dir: Path = DEFAULT_VOICES_DIR) -> Path:
        return voices_dir / self.model_filename

    def is_installed(self, voices_dir: Path = DEFAULT_VOICES_DIR) -> bool:
        p = self.model_path(voices_dir)
        return p.exists() and p.with_suffix(".onnx.json").exists()


# The catalogue. Order here is the order shown to users.
VOICES: dict[str, Voice] = {
    "harri": Voice(
        key="harri",
        model_filename="fi_FI-harri-medium.onnx",
        language="Finnish",
        naturalness="decent (official Piper voice)",
        description="Default Finnish voice from the Piper project.",
        piper_name="fi_FI-harri-medium",
    ),
    "harri-low": Voice(
        key="harri-low",
        model_filename="fi_FI-harri-low.onnx",
        language="Finnish",
        naturalness="rougher, faster/lighter",
        description="Low-quality Piper voice; useful on slow machines.",
        piper_name="fi_FI-harri-low",
    ),
    "asmo": Voice(
        key="asmo",
        model_filename="fi_FI-asmo-medium.onnx",
        language="Finnish",
        naturalness="often more natural (community, F5-TTS-derived)",
        description="Community Finnish voice by AsmoKoskinen.",
        url_base="https://huggingface.co/AsmoKoskinen/Piper_Finnish_Model/resolve/main",
    ),
}


def get_voice(key: str) -> Voice:
    """Look up a voice by short name, with a helpful error if unknown."""
    voice = VOICES.get(key)
    if voice is None:
        known = ", ".join(VOICES)
        raise KeyError(f"Unknown voice '{key}'. Known voices: {known}.")
    return voice


def download_voice(voice: Voice, voices_dir: Path = DEFAULT_VOICES_DIR) -> Path:
    """Download `voice`'s model files into `voices_dir`. Returns the .onnx path."""
    voices_dir.mkdir(parents=True, exist_ok=True)

    if voice.piper_name:
        # Piper ships a downloader that fetches the .onnx and .onnx.json.
        subprocess.run(
            [
                sys.executable, "-m", "piper.download_voices",
                voice.piper_name, "--download-dir", str(voices_dir),
            ],
            check=True,
        )
    elif voice.url_base:
        for suffix in (".onnx", ".onnx.json"):
            name = voice.model_filename.replace(".onnx", suffix)
            url = f"{voice.url_base}/{name}"
            dest = voices_dir / name
            print(f"Downloading {name} …")
            urllib.request.urlretrieve(url, dest)
    else:  # pragma: no cover - catalogue entries always set a source
        raise ValueError(f"Voice '{voice.key}' has no download source configured.")

    return voice.model_path(voices_dir)

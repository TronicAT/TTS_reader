"""The M1 pipeline: file -> text -> sentences -> speech -> speakers.

This wires the four layers together. It's intentionally small; the GUI (M3)
will drive these same pieces instead of running them straight through.
"""

from __future__ import annotations

import wave
from pathlib import Path
from typing import Callable, Iterable

from .loaders import load_text
from .playback import Player
from .segmentation import segment_text
from .tts import TTSEngine

# Called with (index, total, sentence) as each sentence is about to be spoken.
ProgressCallback = Callable[[int, int, str], None]


def text_to_sentences(path: Path) -> list[str]:
    """Load a file and split it into sentences (no audio)."""
    return segment_text(load_text(path))


def speak_file(
    path: Path,
    engine: TTSEngine,
    player: Player | None = None,
    on_sentence: ProgressCallback | None = None,
) -> None:
    """Read `path` aloud, one sentence at a time."""
    sentences = text_to_sentences(path)
    player = player or Player()
    _speak_sentences(sentences, engine, player, on_sentence)


def _speak_sentences(
    sentences: Iterable[str],
    engine: TTSEngine,
    player: Player,
    on_sentence: ProgressCallback | None,
) -> None:
    sentences = list(sentences)
    total = len(sentences)
    for index, sentence in enumerate(sentences, start=1):
        if on_sentence:
            on_sentence(index, total, sentence)
        wav_bytes = engine.synthesize(sentence)
        player.play_wav(wav_bytes)


def save_file_to_wav(
    path: Path,
    engine: TTSEngine,
    out_path: Path,
    on_sentence: ProgressCallback | None = None,
) -> None:
    """Synthesize the whole file and write one combined WAV to `out_path`."""
    sentences = text_to_sentences(path)
    total = len(sentences)

    if out_path.parent != Path(""):
        out_path.parent.mkdir(parents=True, exist_ok=True)

    out_wav: wave.Wave_write | None = None
    try:
        for index, sentence in enumerate(sentences, start=1):
            if on_sentence:
                on_sentence(index, total, sentence)
            clip = engine.synthesize(sentence)
            with wave.open(_bytes_reader(clip), "rb") as part:
                if out_wav is None:
                    out_wav = wave.open(str(out_path), "wb")
                    out_wav.setnchannels(part.getnchannels())
                    out_wav.setsampwidth(part.getsampwidth())
                    out_wav.setframerate(part.getframerate())
                out_wav.writeframes(part.readframes(part.getnframes()))
    finally:
        if out_wav is not None:
            out_wav.close()


def _bytes_reader(data: bytes):
    import io

    return io.BytesIO(data)

"""Piper TTS engine - local, free, offline neural speech.

Piper runs a small ONNX voice model on the CPU. Voice models (an ``.onnx``
file plus its ``.onnx.json`` config) are downloaded separately, e.g.::

    python -m piper.download_voices fi_FI-harri-medium --download-dir voices

See https://github.com/OHF-Voice/piper1-gpl for available voices.
"""

from __future__ import annotations

import io
import wave
from pathlib import Path

from .base import TTSEngine


class PiperEngine(TTSEngine):
    """Speaks text using a local Piper voice model.

    Args:
        model_path: Path to the voice's ``.onnx`` file. The matching
            ``.onnx.json`` is expected next to it.
        length_scale: Speech pace. 1.0 is the voice's default; >1 is slower,
            <1 is faster.
        volume: Output gain multiplier (1.0 = unchanged).
    """

    def __init__(
        self,
        model_path: str | Path,
        length_scale: float = 1.0,
        volume: float = 1.0,
    ) -> None:
        self._model_path = Path(model_path)
        if not self._model_path.exists():
            raise FileNotFoundError(
                f"Piper voice model not found: {self._model_path}\n"
                "Download one, e.g.:\n"
                "  python -m piper.download_voices fi_FI-harri-medium "
                "--download-dir voices"
            )
        self._length_scale = length_scale
        self._volume = volume
        self._voice = None  # loaded lazily on first use (model load is slow)

    def _ensure_loaded(self) -> None:
        if self._voice is not None:
            return
        # Imported lazily so the rest of the app (loaders, segmenter, tests)
        # works without piper-tts installed.
        from piper import PiperVoice

        self._voice = PiperVoice.load(str(self._model_path))

    @property
    def name(self) -> str:
        return f"Piper ({self._model_path.stem})"

    def synthesize(self, text: str) -> bytes:
        """Synthesize `text` and return it as WAV-format bytes."""
        self._ensure_loaded()

        from piper import SynthesisConfig

        syn_config = SynthesisConfig(
            length_scale=self._length_scale,
            volume=self._volume,
        )

        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as wav_file:
            self._voice.synthesize_wav(text, wav_file, syn_config=syn_config)
        return buffer.getvalue()

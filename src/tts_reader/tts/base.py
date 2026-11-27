"""The engine contract: text in, WAV audio out."""

from __future__ import annotations

from abc import ABC, abstractmethod


class TTSEngine(ABC):
    """Synthesizes speech from text.

    Implementations return a complete WAV file as bytes so the player stays
    engine-agnostic (local or cloud, the audio looks the same downstream).
    """

    @abstractmethod
    def synthesize(self, text: str) -> bytes:
        """Return a WAV-format audio clip (bytes) speaking `text`."""
        raise NotImplementedError

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable engine/voice label, for logging and the UI."""
        raise NotImplementedError

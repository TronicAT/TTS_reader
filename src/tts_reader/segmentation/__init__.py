"""Split cleaned text into sentence-sized chunks for the TTS engine."""

from .segmenter import segment_text

__all__ = ["segment_text"]

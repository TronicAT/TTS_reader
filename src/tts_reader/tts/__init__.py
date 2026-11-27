"""Text-to-speech engines.

`TTSEngine` is the contract the rest of the app depends on. Today the only
implementation is `PiperEngine` (local, free, offline). A cloud engine
(ElevenLabs/OpenAI/Azure) can be added later by implementing the same
interface - no other code needs to change.
"""

from .base import TTSEngine
from .piper_engine import PiperEngine

__all__ = ["TTSEngine", "PiperEngine"]

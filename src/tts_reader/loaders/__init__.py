"""Loaders turn a source file into plain text.

Today only `.txt` is supported. PDF / Markdown / image (OCR) loaders can be
added by implementing `TextLoader` and registering them in `registry.py`.
"""

from .base import TextLoader
from .registry import get_loader, load_text, supported_extensions

__all__ = ["TextLoader", "get_loader", "load_text", "supported_extensions"]

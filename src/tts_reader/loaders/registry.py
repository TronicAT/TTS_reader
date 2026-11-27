"""Maps file extensions to the loader that handles them."""

from __future__ import annotations

from pathlib import Path

from .base import TextLoader
from .txt_loader import TxtLoader

# Register loaders here. Future: PdfLoader, MarkdownLoader, ImageOcrLoader.
_LOADERS: list[TextLoader] = [
    TxtLoader(),
]

# Built once: extension -> loader instance.
_BY_EXTENSION: dict[str, TextLoader] = {
    ext: loader for loader in _LOADERS for ext in loader.extensions
}


def supported_extensions() -> set[str]:
    """All file extensions currently understood (e.g. {'.txt'})."""
    return set(_BY_EXTENSION)


def get_loader(path: Path) -> TextLoader:
    """Return the loader for `path`, or raise a clear error if unsupported."""
    ext = path.suffix.lower()
    loader = _BY_EXTENSION.get(ext)
    if loader is None:
        supported = ", ".join(sorted(supported_extensions())) or "(none)"
        raise ValueError(
            f"No loader for '{ext or path.name}'. Supported: {supported}."
        )
    return loader


def load_text(path: Path) -> str:
    """Convenience: pick the right loader and return the file's text."""
    return get_loader(path).load(path)

"""Plain-text (.txt) loader."""

from __future__ import annotations

from pathlib import Path

from .base import TextLoader


class TxtLoader(TextLoader):
    """Reads a UTF-8 (with fallback) plain-text file."""

    extensions = {".txt"}

    def load(self, path: Path) -> str:
        # UTF-8 is the common case; fall back to latin-1 so odd files still read
        # rather than crashing. errors="replace" keeps us going on bad bytes.
        for encoding in ("utf-8", "utf-8-sig", "latin-1"):
            try:
                return path.read_text(encoding=encoding)
            except UnicodeDecodeError:
                continue
        return path.read_text(encoding="utf-8", errors="replace")

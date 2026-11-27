"""Base interface every loader implements."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path


class TextLoader(ABC):
    """Turns a file of some format into plain text.

    Subclasses declare which file extensions they handle via `extensions`
    and implement `load`. This keeps the rest of the app format-agnostic:
    adding PDF/MD/PNG support later means adding a subclass, nothing else.
    """

    #: Lower-case extensions this loader handles, e.g. {".txt"}.
    extensions: set[str] = set()

    @abstractmethod
    def load(self, path: Path) -> str:
        """Read `path` and return its text content as a single string."""
        raise NotImplementedError

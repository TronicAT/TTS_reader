"""Play WAV audio.

M1 keeps this dependency-free: it pipes WAV bytes to a system player
(`aplay` or `paplay`, both present on typical Linux desktops). When we build
the GUI (M3) this is where pause/resume/seek will live, likely backed by a
library like `sounddevice` instead of a subprocess.
"""

from __future__ import annotations

import shutil
import subprocess


class PlaybackError(RuntimeError):
    """Raised when no usable audio player is available or playback fails."""


# Candidate CLI players, in order of preference. Each entry is the command plus
# the args that make it read a WAV stream from stdin.
_PLAYERS = [
    ("paplay", []),           # PulseAudio / PipeWire
    ("aplay", ["-q", "-"]),   # ALSA; "-" = read from stdin
    ("ffplay", ["-nodisp", "-autoexit", "-loglevel", "quiet", "-"]),
]


class Player:
    """Plays WAV byte-blobs through whichever system player is installed."""

    def __init__(self) -> None:
        self._command = self._detect_player()

    @staticmethod
    def _detect_player() -> list[str]:
        for name, args in _PLAYERS:
            if shutil.which(name):
                # paplay needs an explicit "-" only via stdin, handled below.
                return [name, *args]
        raise PlaybackError(
            "No audio player found. Install one of: paplay, aplay, ffplay."
        )

    @property
    def backend(self) -> str:
        return self._command[0]

    def play_wav(self, wav_bytes: bytes) -> None:
        """Play a WAV clip, blocking until it finishes."""
        cmd = self._command
        # paplay reads stdin when given no file argument.
        try:
            proc = subprocess.run(
                cmd,
                input=wav_bytes,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
        except FileNotFoundError as exc:  # player vanished mid-run
            raise PlaybackError(f"Audio player '{cmd[0]}' not found.") from exc

        if proc.returncode != 0:
            msg = proc.stderr.decode("utf-8", "replace").strip()
            raise PlaybackError(f"{cmd[0]} failed: {msg or proc.returncode}")

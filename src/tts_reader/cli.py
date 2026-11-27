"""Command-line entry point for M1.

Examples:
    # Read a file aloud with the default Finnish voice
    tts-reader samples/sample_fi.txt

    # Just show how the text was split, no audio (works without a voice model)
    tts-reader samples/sample_fi.txt --dry-run

    # Pick a voice and speak a bit slower; save to a WAV instead of playing
    tts-reader book.txt -m voices/fi_FI-harri-medium.onnx --speed 0.9 --save out.wav
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .pipeline import save_file_to_wav, speak_file, text_to_sentences

DEFAULT_VOICE_NAME = "fi_FI-harri-medium"


def _default_model_path() -> Path | None:
    """Look for a voice model in ./voices (project default)."""
    voices_dir = Path("voices")
    preferred = voices_dir / f"{DEFAULT_VOICE_NAME}.onnx"
    if preferred.exists():
        return preferred
    if voices_dir.is_dir():
        found = sorted(voices_dir.glob("*.onnx"))
        if found:
            return found[0]
    return None


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tts-reader",
        description="Read a text file aloud with a local Piper voice.",
    )
    parser.add_argument("file", type=Path, help="Path to the text file to read.")
    parser.add_argument(
        "-m",
        "--model",
        type=Path,
        default=None,
        help="Path to a Piper .onnx voice model "
        "(default: voices/%s.onnx)." % DEFAULT_VOICE_NAME,
    )
    parser.add_argument(
        "--speed",
        type=float,
        default=1.0,
        help="Speech speed multiplier. 1.0 = normal, >1 faster, <1 slower.",
    )
    parser.add_argument(
        "--save",
        type=Path,
        metavar="OUT.wav",
        help="Write combined audio to a WAV file instead of playing it live.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the segmented sentences and exit (no voice model needed).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)

    if not args.file.exists():
        print(f"error: file not found: {args.file}", file=sys.stderr)
        return 2

    # --dry-run: just show segmentation. Handy for testing before a voice is set up.
    if args.dry_run:
        sentences = text_to_sentences(args.file)
        print(f"{len(sentences)} sentence(s):\n")
        for i, sentence in enumerate(sentences, start=1):
            print(f"  [{i:>3}] {sentence}")
        return 0

    model_path = args.model or _default_model_path()
    if model_path is None:
        print(
            "error: no voice model found. Download one, e.g.:\n"
            f"  python -m piper.download_voices {DEFAULT_VOICE_NAME} "
            "--download-dir voices\n"
            "or pass --model /path/to/voice.onnx",
            file=sys.stderr,
        )
        return 2

    # Speed multiplier -> Piper length_scale (inverse: faster speech = shorter).
    length_scale = 1.0 / args.speed if args.speed > 0 else 1.0

    try:
        from .tts import PiperEngine

        engine = PiperEngine(model_path, length_scale=length_scale)
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    def report(index: int, total: int, sentence: str) -> None:
        preview = sentence if len(sentence) <= 70 else sentence[:67] + "..."
        print(f"[{index}/{total}] {preview}")

    print(f"Voice: {engine.name}")
    try:
        if args.save:
            save_file_to_wav(args.file, engine, args.save, on_sentence=report)
            print(f"\nSaved audio to {args.save}")
        else:
            speak_file(args.file, engine, on_sentence=report)
    except KeyboardInterrupt:
        print("\nStopped.")
        return 130
    except Exception as exc:  # surface a clean message, not a traceback
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

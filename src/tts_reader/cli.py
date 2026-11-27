"""Command-line entry point.

Examples:
    # List the available voices and whether they're installed
    tts-reader --list-voices

    # Read a file aloud with the default voice
    tts-reader samples/sample_fi.txt

    # Pick a voice by short name (downloads it first if missing)
    tts-reader samples/sample_fi.txt --voice asmo --download

    # Just show how the text was split, no audio (no voice model needed)
    tts-reader samples/sample_fi.txt --dry-run

    # Speak slower and save to a WAV instead of playing live
    tts-reader book.txt --speed 0.9 --save out/book.wav
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import catalog
from .pipeline import save_file_to_wav, speak_file, text_to_sentences


def _resolve_model_path(args: argparse.Namespace) -> Path | None:
    """Work out which voice model to use, from --model or --voice.

    Returns the .onnx path to use, or None if it can't be resolved (a message
    explaining why has already been printed).
    """
    # Explicit path wins over everything.
    if args.model is not None:
        if not args.model.exists():
            print(f"error: voice model not found: {args.model}", file=sys.stderr)
            return None
        return args.model

    # Otherwise resolve a named voice from the catalogue.
    try:
        voice = catalog.get_voice(args.voice)
    except KeyError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return None

    voices_dir = catalog.DEFAULT_VOICES_DIR
    if not voice.is_installed(voices_dir):
        if args.download:
            print(f"Voice '{voice.key}' not installed — downloading…")
            try:
                return catalog.download_voice(voice, voices_dir)
            except Exception as exc:  # network, etc.
                print(f"error: failed to download voice: {exc}", file=sys.stderr)
                return None
        print(
            f"error: voice '{voice.key}' is not installed.\n"
            f"  Add --download to fetch it automatically, or run:\n"
            f"  tts-reader --download-voice {voice.key}",
            file=sys.stderr,
        )
        return None
    return voice.model_path(voices_dir)


def _print_voice_list() -> None:
    voices_dir = catalog.DEFAULT_VOICES_DIR
    print("Available voices:\n")
    for voice in catalog.VOICES.values():
        mark = "installed" if voice.is_installed(voices_dir) else "not installed"
        default = "  (default)" if voice.key == catalog.DEFAULT_VOICE else ""
        print(f"  {voice.key:<10} [{mark:<13}] {voice.language} — {voice.naturalness}{default}")
    print(
        "\nUse a voice with:  tts-reader FILE --voice <name> [--download]"
    )


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tts-reader",
        description="Read a text file aloud with a local Piper voice.",
    )
    parser.add_argument(
        "file", type=Path, nargs="?",
        help="Path to the text file to read.",
    )
    parser.add_argument(
        "--voice", default=catalog.DEFAULT_VOICE,
        help="Voice short name (see --list-voices). Default: %(default)s.",
    )
    parser.add_argument(
        "-m", "--model", type=Path, default=None,
        help="Path to a Piper .onnx voice model (overrides --voice).",
    )
    parser.add_argument(
        "--download", action="store_true",
        help="Download the selected voice first if it isn't installed.",
    )
    parser.add_argument(
        "--list-voices", action="store_true",
        help="List known voices and whether they're installed, then exit.",
    )
    parser.add_argument(
        "--download-voice", metavar="NAME",
        help="Download a voice by short name and exit.",
    )
    parser.add_argument(
        "--speed", type=float, default=1.0,
        help="Speech speed multiplier. 1.0 = normal, >1 faster, <1 slower.",
    )
    parser.add_argument(
        "--save", type=Path, metavar="OUT.wav",
        help="Write combined audio to a WAV file instead of playing it live.",
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Print the segmented sentences and exit (no voice model needed).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)

    # Informational / setup commands that don't need a file.
    if args.list_voices:
        _print_voice_list()
        return 0

    if args.download_voice:
        try:
            voice = catalog.get_voice(args.download_voice)
            path = catalog.download_voice(voice)
            print(f"Downloaded '{voice.key}' to {path}")
            return 0
        except Exception as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1

    if args.file is None:
        print("error: no input file given (use --list-voices to see voices)", file=sys.stderr)
        return 2
    if not args.file.exists():
        print(f"error: file not found: {args.file}", file=sys.stderr)
        return 2

    # --dry-run: just show segmentation. Handy before setting up a voice.
    if args.dry_run:
        sentences = text_to_sentences(args.file)
        print(f"{len(sentences)} sentence(s):\n")
        for i, sentence in enumerate(sentences, start=1):
            print(f"  [{i:>3}] {sentence}")
        return 0

    model_path = _resolve_model_path(args)
    if model_path is None:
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

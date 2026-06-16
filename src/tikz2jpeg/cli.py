from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .converter import DEFAULT_PREAMBLE, ConversionError, convert_tikz_to_jpeg


def _read_input(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    return Path(path).read_text(encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tikz2jpeg",
        description="Convert TikZ diagrams to high-resolution JPEG images.",
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="-",
        help="TikZ source file (default: stdin)",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="Output JPEG path",
    )
    parser.add_argument(
        "--dpi",
        type=int,
        default=600,
        help="Output resolution in dots per inch (default: 600)",
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=95,
        help="JPEG quality from 1 to 100 (default: 95)",
    )
    parser.add_argument(
        "--preamble",
        help="Extra LaTeX/TikZ preamble (packages, libraries, macros)",
    )
    parser.add_argument(
        "--preamble-file",
        help="File containing extra LaTeX/TikZ preamble",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    preamble = DEFAULT_PREAMBLE
    if args.preamble_file:
        preamble += "\n" + Path(args.preamble_file).read_text(encoding="utf-8")
    if args.preamble:
        preamble += "\n" + args.preamble

    try:
        tikz = _read_input(args.input)
        output = convert_tikz_to_jpeg(
            tikz,
            args.output,
            dpi=args.dpi,
            quality=args.quality,
            preamble=preamble,
        )
    except (ConversionError, ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

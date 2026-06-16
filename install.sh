#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

missing=()

command -v python3 >/dev/null 2>&1 || missing+=("python3")
command -v pdflatex >/dev/null 2>&1 || missing+=("pdflatex (TeX Live)")
if ! command -v gs >/dev/null 2>&1 && ! command -v magick >/dev/null 2>&1 && ! command -v convert >/dev/null 2>&1; then
  missing+=("ghostscript (gs) or imagemagick (magick)")
fi

if ((${#missing[@]} > 0)); then
  echo "Missing required tools:" >&2
  for tool in "${missing[@]}"; do
    echo "  - $tool" >&2
  done
  echo >&2
  echo "Install system dependencies first. See README.md for platform-specific instructions." >&2
  exit 1
fi

echo "Creating virtual environment in .venv ..."
python3 -m venv .venv

echo "Installing tikz2jpeg ..."
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -e .

echo
echo "Setup complete."
echo
echo "Next steps:"
echo "  source .venv/bin/activate"
echo "  tikz2jpeg examples/governance.tikz -o governance.jpg"

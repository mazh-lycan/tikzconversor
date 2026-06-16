# tikz2jpeg

Convert TikZ diagrams to high-resolution, print ready, JPEG images (600 DPI by default) using LaTeX.

This is a **local command-line tool**. Clone the repository, install the system dependencies once, and convert `.tikz` files on your machine. Complex diagrams are compiled with `pdflatex` to maximize image quality.

## Quick start

```bash
git clone https://github.com/mazh-lycan/tikzconversor.git
cd tikzconversor
./install.sh
source .venv/bin/activate
tikz2jpeg examples/example.tikz -o example.jpg
```

The JPEG is written to `example.jpg` in the current directory.

## What you need

| Requirement | Purpose |
|-------------|---------|
| Python 3.9+ | Runs the converter |
| `pdflatex` + TikZ | Compiles your diagram |
| Ghostscript (`gs`) or ImageMagick | Rasterizes PDF to JPEG |

No cloud account, no API keys, no browser. Everything runs locally.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/mazh-lycan/tikzconversor.git
cd tikzconversor
```

### 2. Install system dependencies

Pick your platform:

**Debian / Ubuntu / WSL**

```bash
sudo apt update
sudo apt install -y python3 python3-venv texlive-latex-base texlive-latex-extra texlive-pictures ghostscript
```

**Fedora**

```bash
sudo dnf install python3 texlive-scheme-basic texlive-collection-latexextra texlive-pgf ghostscript
```

**macOS (Homebrew)**

```bash
brew install python texlive ghostscript
```

**Windows**

Install [TeX Live](https://www.tug.org/texlive/), [Python](https://www.python.org/downloads/), and [Ghostscript](https://ghostscript.com/releases/gsdnld.html), then add them to your `PATH`.

### 3. Install the tool

Run the setup script (creates a virtual environment and installs `tikz2jpeg`):

```bash
./install.sh
```

Or install manually:

```bash
python3 -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -e .
```

### 4. Verify it works

```bash
source .venv/bin/activate
tikz2jpeg examples/example.tikz -o example.jpg
```

If that succeeds, you are ready to convert your own diagrams.

## Usage

Activate the virtual environment in each new terminal session:

```bash
source .venv/bin/activate
```

### Convert a file

```bash
tikz2jpeg my-diagram.tikz -o my-diagram.jpg
```

### Options

| Option | Default | Description |
|--------|---------|-------------|
| `-o`, `--output` | *(required)* | Output JPEG path |
| `--dpi` | `600` | Output resolution |
| `--quality` | `95` | JPEG quality (1–100) |
| `--preamble` | | Extra LaTeX/TikZ preamble text |
| `--preamble-file` | | File with extra preamble (packages, libraries, macros) |

### Input format

Paste or save your TikZ as a `.tikz` file. Either format works:

**Full `tikzpicture` block (recommended):**

```latex
\begin{tikzpicture}
  \node[draw] {Hello};
\end{tikzpicture}
```

**Raw TikZ commands** (the tool wraps them automatically):

```latex
\node[draw] {Hello};
```

### Example with custom DPI

```bash
tikz2jpeg examples/example.tikz -o example.jpg --dpi 600 --quality 95
```

### Extra TikZ libraries

If your diagram needs additional libraries, pass a preamble:

```bash
tikz2jpeg diagram.tikz -o diagram.jpg \
  --preamble '\usetikzlibrary{matrix, decorations.pathmorphing}'
```

## Docker (no local TeX install)

If you prefer not to install TeX Live on your host:

```bash
docker build -t tikz2jpeg .
docker run --rm -v "$PWD:/work" -w /work tikz2jpeg examples/example.tikz -o example.jpg
```

On Windows PowerShell, use `${PWD}` instead of `$PWD`.

## How it works

1. Wraps your TikZ in a `standalone` LaTeX document.
2. Compiles to PDF with `pdflatex`.
3. Rasterizes the PDF to JPEG at the requested DPI with Ghostscript or ImageMagick.

## Python API

```python
from tikz2jpeg import convert_tikz_to_jpeg

tikz = open("examples/governance.tikz", encoding="utf-8").read()
convert_tikz_to_jpeg(tikz, "governance.jpg", dpi=600)
```

## Troubleshooting

**`pdflatex` not found**

TeX Live is not installed or not on your `PATH`. Re-run the system dependency step for your platform, then open a new terminal.

**`gs` / Ghostscript not found**

Install Ghostscript (`sudo apt install ghostscript` on Debian/Ubuntu).

**LaTeX compilation errors**

The tool prints the `pdflatex` log on failure. Common causes:

- Missing TikZ library: Add it with `--preamble '\usetikzlibrary{...}'`
- Syntax error in your TikZ source.
- Custom package not available in your TeX installation.

**`externally-managed-environment` (pip)**

Use the provided `./install.sh` script or create a virtual environment as shown above. Do not install with system `pip` directly.

## Project layout

```
tkizconversor/
├── examples/example.tikz   # Sample diagram
├── install.sh                 # One-command setup
├── src/tikz2jpeg/             # Converter source
├── Dockerfile                 # Containerized usage
└── README.md
```

## License

MIT

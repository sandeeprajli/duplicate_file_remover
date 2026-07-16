#!/bin/bash
# -------------------------------------------------------
# Setup script for Duplicate File Remover
# Creates a virtual environment and installs dependencies
# -------------------------------------------------------

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$SCRIPT_DIR/.venv"

# --- Find Python 3.10+ ---
PYTHON=""

if command -v /opt/homebrew/bin/python3.13 &>/dev/null; then
    PYTHON="/opt/homebrew/bin/python3.13"
elif command -v python3.13 &>/dev/null; then
    PYTHON="python3.13"
elif command -v python3.12 &>/dev/null; then
    PYTHON="python3.12"
elif command -v python3.11 &>/dev/null; then
    PYTHON="python3.11"
elif command -v python3.10 &>/dev/null; then
    PYTHON="python3.10"
elif command -v python3 &>/dev/null; then
    PYTHON="python3"
fi

if [ -z "$PYTHON" ]; then
    echo "❌ Python not found. Please install Python 3.10+."
    echo "   macOS:  brew install python@3.13 python-tk@3.13"
    echo "   Linux:  sudo apt install python3 python3-venv python3-tk"
    exit 1
fi

VERSION=$($PYTHON -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
MAJOR=$($PYTHON -c "import sys; print(sys.version_info.major)")
MINOR=$($PYTHON -c "import sys; print(sys.version_info.minor)")

if [ "$MAJOR" -lt 3 ] || { [ "$MAJOR" -eq 3 ] && [ "$MINOR" -lt 10 ]; }; then
    echo "❌ Python $VERSION found, but 3.10+ is required."
    echo "   Install a newer version:"
    echo "     brew install python@3.13 python-tk@3.13"
    exit 1
fi

echo "✔ Using Python $VERSION ($PYTHON)"

if [ -d "$VENV_DIR" ]; then
    echo "✔ Virtual environment already exists at .venv/"
else
    echo "  Creating virtual environment..."
    $PYTHON -m venv "$VENV_DIR"
    echo "✔ Virtual environment created at .venv/"
fi

echo "  Installing dependencies..."
"$VENV_DIR/bin/pip" install --quiet --upgrade pip
"$VENV_DIR/bin/pip" install --quiet -r "$SCRIPT_DIR/requirements.txt"
echo "✔ Dependencies installed"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Setup complete! Run the app with:"
echo ""
echo "    .venv/bin/python main.py"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

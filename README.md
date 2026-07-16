# Duplicate File Remover

A GUI application to find and remove duplicate files based on **file content** (SHA-256 hash), not filenames or metadata. Two identical files with different names will be detected as duplicates.

## Features

- **Content-based detection** — compares actual file bytes using SHA-256, not filenames or dates
- **Select scan folder** via file browser
- **Recursive or top-level** scan (checkbox toggle)
- **Two actions for duplicates:**
  - **Move to folder** — moves duplicates to a separate directory (default: `<scan_folder>_duplicates`), preserving subfolder structure
  - **Delete permanently** — removes duplicate files from disk
- **Custom move-to folder** — optionally pick any destination directory
- Progress bar with per-file status
- Detailed log showing every duplicate found, its original match, and file size
- Space recovered summary at the end
- Threaded processing — UI stays responsive during scan
- Cross-platform (macOS, Linux, Windows)

## How It Works

1. Scans all files in the selected folder
2. Computes a SHA-256 hash of each file's content
3. First occurrence of each hash is kept as the **original**
4. Any subsequent file with the same hash is a **duplicate**
5. Duplicates are either moved or deleted based on your selection

## Quick Start

### 1. Install Python 3.10+

**macOS (Homebrew):**
```bash
brew install python@3.13 python-tk@3.13
```

**Linux:**
```bash
sudo apt install python3 python3-venv python3-tk
```

**Windows:** Download from [python.org](https://www.python.org/downloads/)

### 2. Run the setup script

```bash
chmod +x setup.sh
./setup.sh
```

### 3. Run the app

```bash
.venv/bin/python main.py
```

## Manual Setup

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

# folder-mover

A command-line Python tool that merges one folder into another without overwriting existing files, for example to consolidate an exported archive into a working folder. Program messages are in Indonesian.

## Features

- Moves files, including those in subfolders, only if nothing exists at the same path in the destination
- Recreates the folder structure at the destination
- Then removes source subfolders that are empty or contain only `.DS_Store`
- `--dry-run` shows the plan without changing anything
- Refuses source and destination folders that are the same or nested in one another
- Prints each moved, skipped and removed item, followed by totals

## Requirements

- Python 3.9 or later
- No third-party packages

## Installation

```bash
git clone https://github.com/mardiansyahgunting1314/folder-mover.git
cd folder-mover
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Preview first, then run:

```bash
python folder-mover/main.py <source> <destination> --dry-run
python folder-mover/main.py <source> <destination>
```

| Argument | Description |
| --- | --- |
| `source` | Folder to move files from |
| `destination` | Folder to merge into; created if missing |
| `--dry-run` | Show what would happen |

The exit status is non-zero if the paths are rejected or any operation fails.

## Tests

```bash
python -m unittest discover -s tests
```

## Project structure

```text
folder-mover/main.py   # MoveConfig, FolderMover and the CLI
tests/                 # unit tests
requirements.txt       # no third-party packages
```

## Limitations

- Files that already exist at the destination stay in the source; their contents are not compared.
- `.DS_Store` files are not moved.
- Symbolic links to folders are not followed.
- Files are moved, not copied, and there is no undo.

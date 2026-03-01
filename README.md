# Folder Mover Utility

A simple Python-based tool to safely merge and move files between directories. This utility is designed to help organize or consolidate folders (like Google Takeout or similar) without overwriting existing files in the destination.

## 🚀 Overview

The script performs two main stages:
1.  **Stage 1: Safe Merge & Move** - Iterates through the source directory and moves files to the destination. It **only** moves a file if it doesn't already exist at the destination path, ensuring no data is accidentally overwritten.
2.  **Stage 2: Cleanup** - Automatically removes empty folders (or folders containing only system files like `.DS_Store`) from the source directory after the move is complete.

## 📋 Requirements

- **Python 3.x**
- No external dependencies (uses standard library: `os`, `shutil`)
- Developed/tested on **macOS** (includes specific handling for `.DS_Store` files)

## 🛠️ Setup & Run

### 1. Clone or Download
Ensure you have the script locally.

### 2. Configure Paths
Currently, the source and destination paths are hardcoded in `main.py`. You **must** update these before running the script:

Open `main.py` and modify lines 61 and 64:
```python
# Source Path (e.g., Downloads/Takeout/Drive)
sumber = os.path.join(home_dir, "Downloads", "Takeout", "Drive")

# Destination Path (e.g., Documents/MyWork)
tujuan = os.path.join(home_dir, "Documents", "02 Kantor", "04 TREEO")
```

### 3. Run the Script
Execute the script using Python:
```bash
python3 main.py
```

## 📜 Scripts & Entry Points

- `main.py`: The main entry point that contains the logic for `safe_merge_and_move` and the execution block.

## ⚙️ Environment Variables & Config

- **Hardcoded Paths**: The script uses `os.path.expanduser("~")` to resolve the home directory and then constructs paths relative to it.
- **TODO**: Implement command-line arguments (e.g., using `argparse`) or an `.env` file to set paths without modifying the code.

## 🧪 Tests

- No automated tests currently implemented.
- **Manual Verification**: The script prints status messages (✅ for moved files, ⏭️ for skipped files, 🗑️ for deleted folders) during execution for transparency.

## 📁 Project Structure

```text
folder-mover/
├── main.py        # Core logic and entry point
└── .venv/         # Virtual environment (optional)
```

## 📄 License

- **TODO**: Add license information (e.g., MIT, Apache 2.0).

# Claude Code Prompt — Cigarette Filter Counter App (Project Setup)

## Paste this into Claude Code (VS Code) to set up the project

---

## Context

I am building an **offline desktop application** for counting cigarette filters using computer vision. The app runs entirely on Windows PCs with zero internet required.

**My development environment:**
- OS: Ubuntu (development), Windows 10/11 (target client)
- Editor: VS Code
- Python virtual environment (venv) already activated

**Tech stack decided:**
- UI: PyQt5
- Computer vision: OpenCV (cv2)
- Database: SQLite (built-in Python)
- Image handling: Pillow
- Excel export: openpyxl
- Packaging (later): PyInstaller → .exe

---

## What This App Does

1. User opens a photo (JPG/PNG) of cigarette filters shot end-on (circular face view)
2. OpenCV detects and counts the circular filters using circle detection + watershed segmentation
3. Shows count result with visual overlay (circles drawn on photo)
4. Saves record to SQLite: date, photo copy, count result
5. User can view history and export to CSV/Excel
6. App works 100% offline, no internet, no server

---

## Task: Set Up Project Structure

Please do the following:

### 1. Create the project folder structure exactly like this:

```
cigarette-counter/
│
├── main.py                  ← entry point
│
├── ui/
│   ├── __init__.py
│   ├── main_window.py       ← main window
│   ├── history_window.py    ← history screen
│   └── widgets/
│       ├── __init__.py
│       └── image_viewer.py  ← custom image display widget
│
├── core/
│   ├── __init__.py
│   ├── counter.py           ← OpenCV detection logic
│   ├── database.py          ← SQLite CRUD operations
│   ├── exporter.py          ← CSV + Excel export
│   └── license.py           ← hardware fingerprint license check
│
├── assets/
│   ├── icon.ico             ← placeholder (empty for now)
│   └── logo.png             ← placeholder (empty for now)
│
├── data/
│   ├── photos/              ← saved copies of counted photos
│   └── exports/             ← exported CSV/Excel files
│
├── tests/
│   ├── __init__.py
│   ├── test_counter.py      ← unit test for OpenCV detection
│   └── test_database.py     ← unit test for SQLite operations
│
├── requirements.txt         ← pip dependencies
├── .gitignore               ← ignore venv, __pycache__, dist, build
└── README.md                ← project description
```

### 2. Create `requirements.txt` with these exact packages:

```
PyQt5==5.15.10
opencv-python==4.9.0.80
Pillow==10.2.0
openpyxl==3.1.2
numpy==1.26.4
pyinstaller==6.4.0
```

### 3. Create `main.py` as entry point:

- Import PyQt5 QApplication
- Import MainWindow from ui/main_window.py
- Basic app launch boilerplate
- Set app name: "Filter Counter"
- Set app version: "1.0.0"
- Handle graceful exit

### 4. Create `core/database.py` with SQLite setup:

Single table schema:
```sql
CREATE TABLE IF NOT EXISTS counts (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    photo_path  TEXT NOT NULL,
    result      INTEGER NOT NULL
);
```

Include these methods:
- `init_db()` → creates DB and table if not exists
- `save_count(photo_path, result)` → insert new record
- `get_all_counts()` → return all records ordered by date desc
- `delete_count(id)` → delete single record
- DB file location: `data/counts.db`

### 5. Create `core/counter.py` with OpenCV skeleton:

```python
def count_filters(image_path: str) -> dict:
    """
    Receives image path, returns count and annotated image.
    
    Returns:
        {
            "count": int,
            "annotated_image": numpy array (BGR),
            "success": bool,
            "error": str or None
        }
    """
```

Use this detection pipeline (implement each step):
1. Read image with cv2.imread
2. Convert to grayscale
3. Apply CLAHE for contrast enhancement
4. Gaussian blur (kernel 9x9)
5. Adaptive threshold or Canny edge detection
6. Distance transform
7. Watershed segmentation for touching circles
8. Count resulting regions
9. Draw green circles on original image
10. Return count + annotated image

Parameters to make configurable (not hardcoded):
- `min_radius`: minimum circle radius in pixels (default: 20)
- `max_radius`: maximum circle radius in pixels (default: 80)
- `min_distance`: minimum distance between centers (default: 30)

### 6. Create `core/license.py` with hardware fingerprint:

```python
def get_hardware_id() -> str:
    """Generate unique ID based on MAC address"""

def generate_license_key(hardware_id: str, secret: str) -> str:
    """Generate license key from hardware ID (for your use as developer)"""

def validate_license(license_key: str) -> bool:
    """Check if license key is valid for this machine"""
```

Use: `uuid.getnode()` for MAC address + `hashlib.sha256` for hashing.
Secret salt: use a placeholder string for now `"FILTER_COUNTER_2024"`.
License key format: `XXXX-XXXX-XXXX-XXXX` (16 chars split by dashes).

### 7. Create `core/exporter.py`:

```python
def export_to_csv(records: list, output_path: str) -> bool:
    """Export count history to CSV file"""

def export_to_excel(records: list, output_path: str) -> bool:
    """Export count history to Excel file with basic formatting"""
```

CSV columns: `No, Tanggal, Foto, Jumlah Filter`
Excel: same columns, with header row bold, auto column width.

### 8. Create `ui/main_window.py` skeleton:

Basic PyQt5 QMainWindow with:
- Window title: "Filter Counter v1.0"
- Minimum size: 1024x768
- Central widget with these placeholder buttons (not functional yet):
  - "Buka Foto" (Open Photo)
  - "Hitung" (Count) — disabled until photo loaded
  - "Riwayat" (History)
  - "Export CSV"
- Status bar showing current status
- Placeholder label for image preview area
- Placeholder label for count result display

### 9. Create `.gitignore`:

```
venv/
__pycache__/
*.pyc
*.pyo
dist/
build/
*.spec
data/counts.db
data/photos/
data/exports/
assets/icon.ico
assets/logo.png
.env
```

### 10. Create `README.md` with:

- Project name: Filter Counter
- Description: Offline desktop app for counting cigarette filters using OpenCV
- Tech stack list
- Setup instructions (venv + pip install)
- How to run: `python main.py`
- Folder structure explanation

---

## Rules / Constraints

- **No AI/ML** — pure classical OpenCV only, no YOLO, no TensorFlow
- **No internet** — zero external API calls anywhere in the code
- **Bahasa Indonesia** for all UI text (buttons, labels, messages)
- **English** for all code (variables, functions, comments)
- **Type hints** on all functions
- **Docstrings** on all classes and public methods
- Keep each file **focused on one responsibility** (like Laravel controllers)
- No business logic inside UI files — UI calls core, core does the work
- SQLite database file must be created automatically on first run
- `data/` folder and subfolders must be created automatically if not exist

---

## After Setup

Once structure is created, verify by running:

```bash
python main.py
```

A basic PyQt5 window should open with the placeholder UI. No errors.

Then tell me:
1. All files created successfully
2. `python main.py` result
3. Any dependency issues found
4. What to build next

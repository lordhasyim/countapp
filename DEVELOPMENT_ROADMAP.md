# Filter Counter — Development Roadmap & Technical Reference

> **For Claude Code (VS Code):** This file is the single source of truth for this project.
> Read this before doing anything. Every technical decision is documented here.

---

## Project Overview

**What:** Offline desktop application for counting cigarette filters using computer vision.
**Who:** Small to medium cigarette manufacturers in Indonesia.
**Why:** Replace slow, error-prone manual counting with fast, accurate automated counting.
**Where runs:** Windows 10/11 PC, 100% offline, zero internet required.

---

## Tech Stack (Final, No Changes)

| Layer | Technology | Reason |
|---|---|---|
| UI | PyQt5 | Professional desktop look, rich widgets |
| Computer Vision | OpenCV (cv2) | Industry standard, full algorithm support |
| Database | SQLite | Zero config, single file, built-in Python |
| Image handling | Pillow (PIL) | File I/O, format conversion |
| Excel export | openpyxl | Write .xlsx without Excel installed |
| Packaging | PyInstaller | Compile to .exe for Windows clients |
| Language | Python 3.10+ | Native OpenCV support |

**Rules — never break these:**
- No AI/ML libraries (no YOLO, TensorFlow, PyTorch)
- No internet calls anywhere in codebase
- No external servers or databases
- UI text in Bahasa Indonesia
- Code (variables, functions, comments) in English
- Type hints on all functions
- Docstrings on all classes and public methods

---

## Project Structure

```
cigarette-counter/
│
├── main.py                  ← entry point, run this to start app
│
├── ui/
│   ├── __init__.py
│   ├── main_window.py       ← main application window
│   ├── history_window.py    ← counting history screen
│   ├── calibration_dialog.py← detection parameter tuning
│   ├── license_dialog.py    ← license activation screen
│   └── widgets/
│       ├── __init__.py
│       └── image_viewer.py  ← custom widget for photo display
│
├── core/
│   ├── __init__.py
│   ├── counter.py           ← OpenCV detection logic (no UI here)
│   ├── database.py          ← SQLite CRUD (no UI here)
│   ├── exporter.py          ← CSV + Excel export (no UI here)
│   └── license.py           ← hardware fingerprint + key validation
│
├── assets/
│   ├── icon.ico             ← app icon
│   └── logo.png             ← logo for about screen
│
├── data/
│   ├── counts.db            ← SQLite database (auto-created)
│   ├── photos/              ← saved copies of counted photos
│   └── exports/             ← exported CSV/Excel files
│
├── tests/
│   ├── __init__.py
│   ├── test_counter.py
│   ├── test_database.py
│   └── test_license.py
│
├── tools/
│   └── generate_license.py  ← developer tool: generate license keys for customers
│
├── requirements.txt
├── .gitignore
├── DEVELOPMENT_ROADMAP.md   ← this file
└── README.md
```

**Architecture rule:** UI files call core files. Core files never import UI files. One-way dependency only.

```
ui/ → core/
core/ → (no imports from ui/)
```

---

## Database Schema

```sql
-- counting history
CREATE TABLE IF NOT EXISTS counts (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    photo_original  TEXT NOT NULL,   -- path to original photo copy
    photo_overlay   TEXT NOT NULL,   -- path to annotated photo copy
    result          INTEGER NOT NULL -- count result
);

-- app settings / calibration parameters
CREATE TABLE IF NOT EXISTS settings (
    key     TEXT PRIMARY KEY,
    value   TEXT NOT NULL
);

-- default settings rows
INSERT OR IGNORE INTO settings (key, value) VALUES ('min_radius', '20');
INSERT OR IGNORE INTO settings (key, value) VALUES ('max_radius', '80');
INSERT OR IGNORE INTO settings (key, value) VALUES ('min_distance', '30');
INSERT OR IGNORE INTO settings (key, value) VALUES ('algorithm', 'watershed');
INSERT OR IGNORE INTO settings (key, value) VALUES ('app_version', '1.0.0');

-- license storage
CREATE TABLE IF NOT EXISTS license (
    id              INTEGER PRIMARY KEY,
    hardware_id     TEXT NOT NULL,
    license_key     TEXT NOT NULL,
    activated_at    DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

---

## Photo Storage Strategy

When user counts a photo:
1. Copy original photo → `data/photos/YYYYMMDD_HHMMSS_original.jpg`
2. Save overlay photo → `data/photos/YYYYMMDD_HHMMSS_overlay.jpg`
3. Store both paths in `counts` table

Never store or process the user's original file path directly — always work with copies inside `data/photos/`.

---

## UI Layout Reference

### Main Window (1024×768 minimum)

```
┌────────────────────────────────────────────────────┐
│  TOOLBAR                                           │
│  [Buka Foto]  [Hitung]  [Riwayat]  [Pengaturan]  │
├───────────────────────────┬────────────────────────┤
│                           │                        │
│   IMAGE PREVIEW           │   RESULT PANEL         │
│   (QLabel + QPixmap)      │                        │
│                           │   Jumlah Filter:       │
│   Shows original photo    │   ┌────────────────┐   │
│   before counting.        │   │     4,575      │   │
│                           │   └────────────────┘   │
│   Shows overlay photo     │                        │
│   after counting.         │   Tanggal:             │
│                           │   15 Juni 2026         │
│                           │   09:32:14             │
│                           │                        │
│                           │   [Simpan]             │
│                           │   [Hitung Ulang]       │
│                           │   [Buka Foto Baru]     │
├───────────────────────────┴────────────────────────┤
│  STATUS: Siap                                      │
└────────────────────────────────────────────────────┘
```

### History Window (QDialog)

```
┌──────────────────────────────────────────────────────┐
│  Riwayat Penghitungan                                │
├──────────────────────────────────────────────────────┤
│  [Export CSV]  [Export Excel]  [Hapus]  [Tutup]      │
├──────────────────────────────────────────────────────┤
│  No │ Tanggal           │ Waktu    │ Hasil │ Aksi    │
│─────┼───────────────────┼──────────┼───────┼─────────│
│   1 │ 15 Juni 2026      │ 09:32    │ 4,575 │ [Lihat] │
│   2 │ 15 Juni 2026      │ 08:15    │ 4,521 │ [Lihat] │
│   3 │ 14 Juni 2026      │ 15:44    │ 4,608 │ [Lihat] │
├──────────────────────────────────────────────────────┤
│  Total: 3 data    │    Rata-rata: 4,568              │
└──────────────────────────────────────────────────────┘
```

### Calibration Dialog (QDialog)

```
┌───────────────────────────────────┐
│  Pengaturan Deteksi               │
├───────────────────────────────────┤
│  Algoritma:                       │
│  ● Watershed  ○ HoughCircles      │
│                                   │
│  Radius Minimum (px):             │
│  [──────●──────────────]  20      │
│                                   │
│  Radius Maksimum (px):            │
│  [────────────●────────]  80      │
│                                   │
│  Jarak Antar Filter (px):         │
│  [───────●─────────────]  30      │
│                                   │
│  [Preview Deteksi]                │
│                                   │
│  [Simpan Pengaturan]  [Batal]     │
└───────────────────────────────────┘
```

### License Activation Screen (shown on first run)

```
┌───────────────────────────────────────┐
│  Aktivasi Filter Counter              │
├───────────────────────────────────────┤
│  Hardware ID komputer ini:            │
│  ┌─────────────────────────────────┐  │
│  │  A1B2-C3D4-E5F6-G7H8          │  │
│  └─────────────────────────────────┘  │
│  [Salin ID]                           │
│                                       │
│  Kirim Hardware ID ke developer       │
│  untuk mendapatkan License Key.       │
│                                       │
│  License Key:                         │
│  [________-________-________-_______] │
│                                       │
│  [Aktivasi]                           │
│                                       │
│  Hubungi: wa.me/62xxxx (placeholder)  │
└───────────────────────────────────────┘
```

---

## Development Phases

---

### PHASE 1 — Foundation ✅ COMPLETE

- [x] Project folder structure
- [x] Virtual environment (venv)
- [x] requirements.txt
- [x] main.py entry point
- [x] Skeleton files for all modules
- [x] Basic PyQt5 window opens without errors
- [x] .gitignore
- [x] README.md

---

### PHASE 2 — Core Detection Engine

**Goal:** `core/counter.py` receives image path, returns accurate count and annotated image. No UI involved.

#### Step 2.1 — Image Preprocessing

File: `core/counter.py`

```python
def preprocess_image(image_path: str) -> tuple[np.ndarray, np.ndarray]:
    """
    Load and preprocess image for circle detection.
    Returns: (original_bgr, preprocessed_gray)
    """
```

Pipeline inside this function:
1. `cv2.imread(image_path)` — load image
2. Resize if width > 2000px → `cv2.resize()` — keeps processing fast
3. `cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)` — convert to grayscale
4. `cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))` — adaptive contrast
5. `cv2.GaussianBlur(gray, (9,9), 2)` — noise removal

#### Step 2.2 — Detection: Watershed Algorithm (Primary)

File: `core/counter.py`

```python
def detect_watershed(preprocessed: np.ndarray, params: dict) -> tuple[int, np.ndarray]:
    """
    Count circles using watershed segmentation.
    Best for touching/packed circles (cigarette filter use case).
    Returns: (count, marker_image)
    """
```

Algorithm steps:
```
1. Threshold
   └── cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
   └── Otsu automatically finds best threshold value

2. Noise removal
   └── kernel = np.ones((3,3), np.uint8)
   └── cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=2)

3. Sure background
   └── cv2.dilate(opening, kernel, iterations=3)

4. Distance transform
   └── cv2.distanceTransform(opening, cv2.DIST_L2, 5)
   └── Peaks = center of each filter circle

5. Sure foreground
   └── cv2.threshold(dist_transform, 0.5 * dist_transform.max(), 255, 0)
   └── 0.5 threshold is tunable — higher = more conservative

6. Unknown region
   └── unknown = sure_bg - sure_fg

7. Label markers
   └── cv2.connectedComponents(sure_fg)
   └── markers = markers + 1
   └── markers[unknown == 255] = 0

8. Apply watershed
   └── cv2.watershed(original_bgr, markers)

9. Count
   └── unique_markers = np.unique(markers)
   └── count = len(unique_markers) - 2  (subtract background -1 and border -2)
```

#### Step 2.3 — Detection: HoughCircles (Fallback)

File: `core/counter.py`

```python
def detect_hough(preprocessed: np.ndarray, params: dict) -> tuple[int, list]:
    """
    Count circles using Hough Circle Transform.
    Fallback algorithm, works better when circles are separated.
    Returns: (count, circles_list)
    """
```

Algorithm:
```python
circles = cv2.HoughCircles(
    preprocessed,
    cv2.HOUGH_GRADIENT,
    dp=1,
    minDist=params['min_distance'],
    param1=50,
    param2=30,
    minRadius=params['min_radius'],
    maxRadius=params['max_radius']
)
count = len(circles[0]) if circles is not None else 0
```

#### Step 2.4 — Overlay Drawing

File: `core/counter.py`

```python
def draw_overlay(original: np.ndarray, markers: np.ndarray) -> np.ndarray:
    """
    Draw detection results on original image.
    Returns annotated image as numpy array (BGR).
    """
```

Drawing steps:
```python
# draw circle boundaries from watershed markers
original[markers == -1] = [0, 255, 0]  # green boundary lines

# draw count text top-left
cv2.rectangle(img, (10, 10), (200, 70), (0, 0, 0), -1)  # black bg
cv2.putText(img, f"Jumlah: {count}", (20, 50),
            cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 2)
```

#### Step 2.5 — Public API (what UI calls)

File: `core/counter.py`

```python
def count_filters(image_path: str, params: dict) -> dict:
    """
    Main entry point. UI calls only this function.

    Args:
        image_path: absolute path to image file
        params: {
            'min_radius': int,
            'max_radius': int,
            'min_distance': int,
            'algorithm': 'watershed' | 'hough'
        }

    Returns: {
        'success': bool,
        'count': int,
        'original': np.ndarray,   # BGR image
        'overlay': np.ndarray,    # BGR image with detections drawn
        'error': str | None
    }
    """
```

#### Step 2.6 — Test Detection Without UI

File: `tests/test_counter.py`

Write a simple test script that:
1. Loads a sample image from `tests/samples/`
2. Calls `count_filters()`
3. Prints count result
4. Saves overlay image to `tests/output/`
5. No PyQt5 needed — run with `python tests/test_counter.py`

**This is how we verify detection works before touching UI.**

---

### PHASE 3 — UI/UX

**Goal:** Working UI that calls `core/counter.py` and displays results.

**Do Phase 2 completely first. Never build UI before detection works.**

#### Step 3.1 — Image Viewer Widget

File: `ui/widgets/image_viewer.py`

Custom QLabel subclass:
- Displays image scaled to fit available space
- Maintains aspect ratio
- Updates when new image loaded
- Method: `set_image(numpy_array)` → converts BGR to QPixmap and displays

```python
class ImageViewer(QLabel):
    def set_image(self, img: np.ndarray) -> None:
        """Convert OpenCV BGR numpy array to QPixmap and display."""
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        bytes_per_line = ch * w
        qt_image = QImage(rgb.data, w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qt_image)
        scaled = pixmap.scaled(self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.setPixmap(scaled)
```

#### Step 3.2 — Main Window

File: `ui/main_window.py`

Connect buttons to actions:
```
[Buka Foto]   → open QFileDialog → load image → show in ImageViewer
[Hitung]      → call core/counter.py → show overlay + count result
[Simpan]      → call core/database.py → save record → show success message
[Riwayat]     → open HistoryWindow dialog
[Pengaturan]  → open CalibrationDialog
```

State management:
```python
self.current_image_path: str | None = None
self.current_result: dict | None = None
self.is_counted: bool = False
```

Button enable/disable rules:
```
On startup:          [Buka Foto] enabled,  [Hitung] disabled, [Simpan] disabled
After open photo:    [Buka Foto] enabled,  [Hitung] enabled,  [Simpan] disabled
After count:         [Buka Foto] enabled,  [Hitung] enabled,  [Simpan] enabled
After save:          [Buka Foto] enabled,  [Hitung] enabled,  [Simpan] disabled
```

#### Step 3.3 — History Window

File: `ui/history_window.py`

- QDialog (not a new window)
- QTableWidget with columns: No, Tanggal, Waktu, Jumlah Filter, Aksi
- [Lihat] button per row → opens overlay photo in ImageViewer popup
- [Hapus] button → confirm dialog → delete record + photo files
- [Export CSV] → calls core/exporter.py
- [Export Excel] → calls core/exporter.py
- Footer row: total records, average count

#### Step 3.4 — Calibration Dialog

File: `ui/calibration_dialog.py`

- QDialog
- QSlider for min_radius, max_radius, min_distance
- QRadioButton for algorithm selection (Watershed / HoughCircles)
- [Preview Deteksi] → runs detection on last opened photo with current params
- [Simpan] → saves params to SQLite settings table
- Load current params from DB on dialog open

---

### PHASE 4 — Data Layer

**Goal:** Reliable save, retrieve, and export of counting records.

#### Step 4.1 — Database Module

File: `core/database.py`

```python
class Database:
    def __init__(self, db_path: str = "data/counts.db"):
        ...

    def init_db(self) -> None:
        """Create tables and default settings if not exist."""

    def save_count(self, photo_original: str, photo_overlay: str, result: int) -> int:
        """Insert new count record. Returns new record ID."""

    def get_all_counts(self) -> list[dict]:
        """Return all records ordered by created_at DESC."""

    def get_count_by_id(self, id: int) -> dict | None:
        """Return single record by ID."""

    def delete_count(self, id: int) -> bool:
        """Delete record and associated photo files."""

    def get_setting(self, key: str) -> str | None:
        """Get single setting value."""

    def save_setting(self, key: str, value: str) -> None:
        """Save or update setting value."""

    def get_all_settings(self) -> dict:
        """Return all settings as dict."""
```

#### Step 4.2 — Exporter Module

File: `core/exporter.py`

```python
def export_to_csv(records: list[dict], output_path: str) -> bool:
    """
    Export records to CSV.
    Columns: No, Tanggal, Waktu, Jumlah Filter, File Foto
    Returns True if successful.
    """

def export_to_excel(records: list[dict], output_path: str) -> bool:
    """
    Export records to Excel (.xlsx).
    - Header row: bold, blue background (#1F4E79), white text
    - Data rows: alternating white/light gray
    - Auto column width
    - Total row at bottom: bold
    - Sheet name: 'Riwayat Penghitungan'
    - Footer: 'Diekspor pada: DD MMM YYYY HH:MM'
    Returns True if successful.
    """
```

---

### PHASE 5 — License System

**Goal:** Prevent app from running without valid license tied to specific PC.

#### Step 5.1 — Hardware Fingerprint

File: `core/license.py`

```python
import uuid
import hashlib
import platform

def get_hardware_id() -> str:
    """
    Generate unique hardware ID for this PC.
    Combines MAC address + machine name + platform.
    Format: XXXX-XXXX-XXXX-XXXX
    """
    mac = str(uuid.getnode())
    machine = platform.node()
    system = platform.system()
    combined = f"{mac}-{machine}-{system}"
    hash_val = hashlib.sha256(combined.encode()).hexdigest()
    key = hash_val[:16].upper()
    return f"{key[0:4]}-{key[4:8]}-{key[8:12]}-{key[12:16]}"
```

#### Step 5.2 — License Key Generation (Developer Tool)

File: `tools/generate_license.py`

```python
"""
Developer tool — run this to generate license keys for customers.
NOT included in client .exe build.

Usage:
    python tools/generate_license.py A1B2-C3D4-E5F6-G7H8

Output:
    License Key: X9Y8-Z7W6-V5U4-T3S2
"""

SECRET = "FILTER_COUNTER_SECRET_2024"  # change this before production

def generate_license_key(hardware_id: str) -> str:
    combined = hardware_id.replace("-", "") + SECRET
    hash_val = hashlib.sha256(combined.encode()).hexdigest()
    key = hash_val[:16].upper()
    return f"{key[0:4]}-{key[4:8]}-{key[8:12]}-{key[12:16]}"
```

#### Step 5.3 — License Validation

File: `core/license.py`

```python
def validate_license(license_key: str) -> bool:
    """
    Check if license key is valid for this machine.
    Regenerates expected key from current hardware ID and compares.
    """

def is_activated() -> bool:
    """Check if app has valid stored license in database."""

def activate(license_key: str) -> tuple[bool, str]:
    """
    Attempt activation with given key.
    Returns: (success: bool, message: str)
    """

def save_license(license_key: str) -> None:
    """Store valid license in database."""
```

#### Step 5.4 — App Startup License Check

File: `main.py`

```python
# on app start:
if not license.is_activated():
    show LicenseDialog
    if dialog rejected (closed without activating):
        sys.exit()
else:
    show MainWindow
```

---

### PHASE 6 — Polish & Testing

**Goal:** App is stable, handles all errors gracefully, ready for real users.

#### Step 6.1 — Error Handling

All errors must show `QMessageBox` with Bahasa Indonesia message. Never show Python traceback to user.

| Scenario | Message |
|---|---|
| File bukan gambar | "File yang dipilih bukan file gambar yang valid." |
| Foto terlalu gelap | "Foto terlalu gelap. Pastikan pencahayaan cukup." |
| Tidak ada filter terdeteksi | "Tidak ada filter yang terdeteksi. Coba sesuaikan pengaturan deteksi." |
| Database error | "Gagal menyimpan data. Pastikan disk tidak penuh." |
| Export error | "Gagal mengekspor file. Pastikan folder tujuan dapat ditulis." |
| License invalid | "License key tidak valid untuk komputer ini." |

Add logging to `data/app.log`:
```python
import logging
logging.basicConfig(
    filename='data/app.log',
    level=logging.ERROR,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
```

#### Step 6.2 — Unit Tests

File: `tests/test_counter.py`
```python
# put sample images in tests/samples/
# test_count_normal_image()   → expect count > 0
# test_count_blank_image()    → expect count = 0  
# test_count_invalid_path()   → expect success=False, no crash
```

File: `tests/test_database.py`
```python
# use in-memory SQLite for tests: ":memory:"
# test_save_and_retrieve()
# test_delete_record()
# test_settings_crud()
```

File: `tests/test_license.py`
```python
# test_hardware_id_not_empty()
# test_valid_license_returns_true()
# test_invalid_license_returns_false()
# test_tampered_license_returns_false()
```

Run all tests:
```bash
python -m pytest tests/ -v
```

#### Step 6.3 — Performance Targets

| Operation | Target |
|---|---|
| Image load + preprocess | < 0.5 seconds |
| Watershed detection | < 1.5 seconds |
| Overlay drawing | < 0.3 seconds |
| Database save | < 0.1 seconds |
| **Total end-to-end** | **< 2.5 seconds** |

If slower → resize image to max 1500px width before processing.

---

### PHASE 7 — Packaging

**Goal:** Single installer file that non-technical factory workers can run.

#### Step 7.1 — PyInstaller Build (run on Windows)

```bash
pyinstaller \
  --onefile \
  --windowed \
  --icon=assets/icon.ico \
  --name="FilterCounter" \
  --add-data="assets;assets" \
  main.py
```

Output: `dist/FilterCounter.exe`

#### Step 7.2 — Inno Setup Script

Create `installer.iss`:
```ini
[Setup]
AppName=Filter Counter
AppVersion=1.0.0
DefaultDirName={autopf}\FilterCounter
DefaultGroupName=Filter Counter
OutputBaseFilename=FilterCounter_Setup_v1.0
Compression=lzma
SolidCompression=yes

[Files]
Source: "dist\FilterCounter.exe"; DestDir: "{app}"

[Icons]
Name: "{group}\Filter Counter"; Filename: "{app}\FilterCounter.exe"
Name: "{commondesktop}\Filter Counter"; Filename: "{app}\FilterCounter.exe"

[Run]
Filename: "{app}\FilterCounter.exe"; Description: "Buka Filter Counter"; Flags: nowait postinstall skipifsilent
```

Output: `FilterCounter_Setup_v1.0.exe` — send this to client.

#### Step 7.3 — Build Environment

**Develop on:** Ubuntu (your laptop) — full development and testing
**Build .exe on:** Windows 10/11 PC or VM

Steps on Windows build machine:
```batch
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pyinstaller ...
```

---

## Current Status

| Phase | Status | Notes |
|---|---|---|
| Phase 1 — Foundation | ✅ Complete | Project structure ready |
| Phase 2 — Detection | ✅ Complete | Modular pipeline in `core/counter.py`; calibrated against `tests/samples/`. Real-world tuning still needed via Calibration Dialog (Phase 3) |
| Phase 3 — UI/UX | ⏳ Pending | After Phase 2 |
| Phase 4 — Data Layer | ⏳ Pending | After Phase 3 |
| Phase 5 — License | ⏳ Pending | Near end |
| Phase 6 — Testing | ⏳ Pending | Before packaging |
| Phase 7 — Packaging | ⏳ Pending | Final step |

---

## How to Use This File With Claude Code

When starting a new coding session, tell Claude Code:

> "Read DEVELOPMENT_ROADMAP.md first. We are currently on Phase [X], Step [Y]. Do not change anything outside of the current step scope."

This prevents Claude Code from going off-track or changing decisions already made.

---

## Sample Images for Testing

Put sample cigarette filter photos here:
```
tests/
└── samples/
    ├── sample_01.jpg   ← top-down shot, good lighting
    ├── sample_02.jpg   ← top-down shot, different tray size
    └── sample_03.jpg   ← edge case, partial filters visible
```

These are used in Phase 2 to calibrate OpenCV parameters and in Phase 6 for unit tests.

---

## Calibration Notes

| Parameter | Value | Notes |
|---|---|---|
| min_radius | 20 | Default for Hough fallback; watershed does not use radius bounds |
| max_radius | 80 | Default for Hough fallback |
| min_distance | 30 | Default for Hough fallback |
| algorithm | watershed | Best for touching circles |
| resize_max_width | 2000 | Pixels, for performance — none of the sample images exceed this |
| distance_transform_ratio | 0.3 | Threshold on `distanceTransform` peak (in `_watershed_segments`) for sure-foreground markers |
| threshold_polarity | auto (both tried) | `detect_watershed` runs Otsu with `THRESH_BINARY` and `THRESH_BINARY_INV` and keeps whichever produces more regions — handles both "light filters on dark background" and "dark filters on light background" photos |

**Results on `tests/samples/` (watershed, defaults above):**

| Sample | Size | Count | Notes |
|---|---|---|---|
| `1.jpg` | 1300x1216 | 261 | Densely packed light-colored filters — overlay shows clean per-filter boundaries, closest to the real factory use case |
| `2.jpg` | 1300x954 | 20 | Sparse filters with one tobacco-end filter — undercounts (~23 visible) but right order of magnitude |
| `3.jpg` | 866x1390 | 5 | Large blank background area dominates; watershed mostly splits the background rather than the tobacco-end filters |

These are low-resolution stock photos with inconsistent lighting/zoom, used to
validate the pipeline runs end-to-end. `2.jpg` and `3.jpg` show the limits of a
single global parameter set — real factory photos (consistent lighting, fixed
camera rig) should calibrate much more tightly. Use the Calibration Dialog
(Phase 3) with live preview to tune `distance_transform_ratio` and Hough
parameters per deployment.

---

## Contact & Support (placeholder)

Developer: [Your Name]
WhatsApp: wa.me/62xxxx
Email: your@email.com

# Filter Counter

Offline desktop application for counting cigarette filters using classical OpenCV
computer vision (circle detection + watershed segmentation). Runs entirely on
Windows PCs with zero internet required.

## Tech Stack

- **UI**: PyQt5
- **Computer vision**: OpenCV (cv2)
- **Database**: SQLite (built-in Python)
- **Image handling**: Pillow
- **Excel export**: openpyxl
- **Packaging**: PyInstaller (.exe)

## Setup

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

## Folder Structure

```
countapp/
├── main.py                  # Entry point
├── ui/                       # PyQt5 windows and widgets
│   ├── main_window.py        # Main window
│   ├── history_window.py      # History screen
│   └── widgets/
│       └── image_viewer.py    # Custom image display widget
├── core/                     # Business logic (no UI dependencies)
│   ├── counter.py             # OpenCV detection logic
│   ├── database.py            # SQLite CRUD operations
│   ├── exporter.py             # CSV + Excel export
│   └── license.py              # Hardware fingerprint license check
├── assets/                    # Icons and logos
├── data/
│   ├── photos/                 # Saved copies of counted photos
│   └── exports/                # Exported CSV/Excel files
├── tests/                      # Unit tests
└── requirements.txt
```

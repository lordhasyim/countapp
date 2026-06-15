# Development Guide

How to get the project running and where to pick up development.

## 1. Environment Setup

A virtual environment is already created at `venv/`. If you need to recreate it:

```bash
python3 -m venv venv
venv/bin/pip install -r requirements.txt
```

Activate it for interactive work:

```bash
source venv/bin/activate
```

## 2. Running the App

```bash
venv/bin/python main.py
```

On first run this creates `data/counts.db`, `data/photos/`, and `data/exports/`
automatically (see `core/database.init_db`).

If you're on a headless machine (no display), test that it launches without
crashing using the offscreen Qt platform:

```bash
QT_QPA_PLATFORM=offscreen venv/bin/python main.py
```

## 3. Running Tests

```bash
venv/bin/python -m unittest discover -v tests
```

## 4. Architecture

- `core/` — all business logic, no PyQt imports. UI calls into `core`, never the other way around.
  - `database.py` — SQLite CRUD (`init_db`, `save_count`, `get_all_counts`, `delete_count`)
  - `counter.py` — `count_filters()`, the OpenCV detection pipeline
  - `exporter.py` — `export_to_csv()`, `export_to_excel()`
  - `license.py` — hardware-fingerprint license check
- `ui/` — PyQt5 windows and widgets
  - `main_window.py` — main window, wires buttons to `core` functions
  - `history_window.py` — history table backed by `get_all_counts()`
  - `widgets/image_viewer.py` — displays images from file path or numpy array

## 5. Suggested Build Order

Work through these roughly in order — each step is self-contained and testable:

1. **Wire "Hitung" (Count)** — in `ui/main_window.py`, call `core.counter.count_filters()`
   on the currently loaded photo, show the annotated image via
   `image_viewer.set_image_from_array()`, and update `result_label`.

2. **Save on count** — copy the opened photo into `data/photos/` (e.g. with a
   timestamped filename) and call `core.database.save_count(photo_path, result)`
   after a successful count.

3. **Wire "Export CSV" / add an Export Excel button** — call
   `core.exporter.export_to_csv()` / `export_to_excel()` with
   `get_all_counts()`, prompting for a save location via `QFileDialog`
   into `data/exports/`.

4. **Delete from history** — add a delete button/context menu in
   `ui/history_window.py` calling `core.database.delete_count()`, then
   `load_records()` to refresh.

5. **Detection tuning UI** — expose `min_radius`, `max_radius`, `min_distance`
   as spin boxes in the main window, passed through to `count_filters()`, so
   you can calibrate against real photos.

6. **Licensing screen** — on startup, check `core.license.validate_license()`
   against a stored key; if invalid, show an activation dialog asking the
   user to enter a key generated from `get_hardware_id()`.

7. **Packaging** — once functional, build a Windows `.exe` with PyInstaller:

   ```bash
   pyinstaller --name "FilterCounter" --windowed --icon assets/icon.ico main.py
   ```

   Test the resulting `.exe` on a Windows machine, since file paths
   (`data/`, `assets/`) and SQLite behave the same but bundling needs
   `--add-data` for `assets/` if you reference them by path.

## 6. Conventions

- Bahasa Indonesia for all UI-facing text (labels, buttons, messages).
- English for code (identifiers, comments, docstrings).
- Type hints and docstrings on all functions/classes.
- No OpenCV/SQLite/PyQt logic mixed across layers — keep `core` UI-free.

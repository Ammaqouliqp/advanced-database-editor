# Advanced Database Editor

A safety-focused desktop SQLite editor built with Python and PyQt6. Inspect schemas, edit data, manage tables and columns, and create consistent backups—all locally.

[![Tests](https://github.com/Ammaqouliqp/advanced-database-editor/actions/workflows/tests.yml/badge.svg)](https://github.com/Ammaqouliqp/advanced-database-editor/actions/workflows/tests.yml)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue)
![License MIT](https://img.shields.io/badge/License-MIT-green)

## Features

| Area | Capabilities |
| --- | --- |
| Data explorer | Table navigation, editable grid, sorting, search, clipboard operations |
| Schema | Table and column management, foreign-key inspection, ER diagram |
| SQL | Interactive SQL console, operation log, database vacuum |
| Data integrity | Parameterized cell updates, stable row identity, destructive-action confirmation, inline undo/redo |
| Backup | SQLite online backup API, including committed WAL changes |
| Export | CSV, Excel, JSON, SQL table export and full SQL dump |

## Getting started

Requires Python 3.10+ and SQLite 3.35+ for native DROP COLUMN.

```bash
git clone https://github.com/Ammaqouliqp/advanced-database-editor.git
cd advanced-database-editor
python -m venv .venv
# Activate the virtual environment before installing dependencies.
python -m pip install -r requirements.txt
python examples/create_demo.py demo.db
python Advanced_database_editor.py
```

Open **File → Open DB** and choose demo.db. The generated database contains fictional inventory data only, and the generator refuses to overwrite an existing file.

## Architecture

```mermaid
flowchart TD
    UI[PyQt6 MainWindow] --> Grid[SQLiteTableModel and sort proxy]
    UI --> DB[DatabaseManager]
    Grid --> DB
    Grid --> History[UndoRedoManager]
    DB --> Safety[database_safety helpers]
    Safety --> SQLite[(Local SQLite)]
    DB --> SQLite
    UI --> Export[Backup and export]
```

- Advanced_database_editor.py: interface, models, SQL execution and exports.
- database_safety.py: quoting, stable row identity, SQLite backup, typed value encoding.
- examples/: reproducible fictional demo and UI screenshot capture.
- tests/: automated safety, GUI and demo regression tests.

## Safety and limitations

Back up important databases before editing. The SQL console allows explicit SQL operations and is not a sandbox. Primary-key cells and BLOB cells are not editable inline. Undo/redo is limited to inline edits in the current database; schema changes and row deletion are not undoable. Native DROP COLUMN can be rejected by SQLite when constraints, triggers or indexes reference the column.

The grid previews up to 1,000 rows; sorting and searching apply to that preview. Table exports read the full table. CSV/Excel exports are not lossless backups. CSV may contain formula-like text; import it as text in spreadsheet software. Excel stores formula-like strings as text and BLOBs as hex; JSON encodes BLOBs as hex objects. SQL table export assumes an existing compatible schema. Use Database Copy for a faithful database snapshot.

Large queries and exports run on the GUI thread. This is a local desktop tool, not a production database administration service. No database files or private project history are included in this repository.

## Tests

```bash
python -m unittest discover -s tests -v
```

CI runs on Python 3.10 and 3.12 using the Qt offscreen backend. The preview job artifact contains a screenshot of the real application with generated demo data. See the [Actions page](https://github.com/Ammaqouliqp/advanced-database-editor/actions) for results.

## License

The project's source code is distributed under the existing MIT license. Third-party dependencies retain their own licenses, including PyQt6's GPL/commercial licensing terms; review these before redistributing a bundled application.

Contributions: see [CONTRIBUTING.md](CONTRIBUTING.md).

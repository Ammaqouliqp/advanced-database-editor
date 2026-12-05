"""Capture the actual Qt interface with fictional data, for CI artifacts."""
from pathlib import Path
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PyQt6.QtWidgets import QApplication, QListWidgetItem
from Advanced_database_editor import DatabaseManager, MainWindow
from examples.create_demo import create_demo


def main():
    app=QApplication([])
    with tempfile.TemporaryDirectory() as directory:
        path=create_demo(Path(directory)/"demo.db")
        window=MainWindow()
        window.db=DatabaseManager(str(path))
        window.refresh_tables()
        window.load_table(QListWidgetItem("products"))
        window.resize(1280,800)
        window.show()
        app.processEvents()
        output=Path("screenshots")
        output.mkdir(exist_ok=True)
        if not window.grab().save(str(output/"ade-desktop.png")):
            raise RuntimeError("Unable to save Qt preview")
        window.close()


if __name__=="__main__":
    main()

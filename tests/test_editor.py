import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PyQt6.QtCore import Qt, QItemSelectionModel
from PyQt6.QtWidgets import QApplication, QListWidgetItem
from Advanced_database_editor import DatabaseManager, MainWindow


class EditorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        path = Path(self.directory.name) / "test.db"
        with sqlite3.connect(path) as connection:
            connection.execute('CREATE TABLE "sample table" (id INTEGER PRIMARY KEY, label TEXT)')
            connection.executemany('INSERT INTO "sample table" VALUES (?, ?)', [(1, "z"), (2, "a")])
        self.window = MainWindow()
        self.window.db = DatabaseManager(str(path))
        self.window.load_table(QListWidgetItem("sample table"))

    def tearDown(self):
        self.window.close()
        self.directory.cleanup()

    def test_delete_sorted_row(self):
        proxy = self.window.proxy_model
        proxy.sort(2, Qt.SortOrder.AscendingOrder)
        index = proxy.index(0, 2)
        self.assertEqual(index.data(), "a")
        self.window.table_view.selectionModel().select(index, QItemSelectionModel.SelectionFlag.Select)
        with patch.object(self.window, "confirm", return_value=True):
            self.window.delete_rows()
        result = self.window.db.conn.execute('SELECT id FROM "sample table"').fetchall()
        self.assertEqual([row[0] for row in result], [1])

    def test_undo_redo(self):
        model = self.window.model
        index = model.index(0, 2)
        self.assertTrue(model.setData(index, "edited", Qt.ItemDataRole.EditRole))
        self.window.safe_undo()
        self.assertEqual(model.index(0, 2).data(), "z")
        self.window.safe_redo()
        self.assertEqual(model.index(0, 2).data(), "edited")

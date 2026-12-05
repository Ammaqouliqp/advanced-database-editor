import sqlite3
import tempfile
import unittest
from pathlib import Path
from examples.create_demo import create_demo


class DemoTests(unittest.TestCase):
    def test_create_and_preserve_existing(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"demo.db"
            create_demo(path)
            with sqlite3.connect(path) as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM products").fetchone()[0],6)
                self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(),[])
            before=path.read_bytes()
            with self.assertRaises(FileExistsError):
                create_demo(path)
            self.assertEqual(path.read_bytes(),before)

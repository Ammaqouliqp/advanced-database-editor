import sqlite3
import tempfile
import unittest
from pathlib import Path

from database_safety import backup_database, quote_identifier, row_identity, sql_literal


class SafetyTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")

    def tearDown(self):
        self.db.close()

    def test_identifiers(self):
        name = 'a "quoted" table'
        self.db.execute(f"CREATE TABLE {quote_identifier(name)} (x)")
        self.assertEqual(self.db.execute("SELECT name FROM sqlite_master").fetchone()[0], name)

    def test_shadowed_rowid(self):
        self.db.execute("CREATE TABLE t (rowid TEXT, __ade_rowid__ TEXT)")
        expression, alias = row_identity(self.db, "t")
        self.assertEqual(expression, "_rowid_")
        self.assertNotEqual(alias, "__ade_rowid__")

    def test_without_rowid(self):
        self.db.execute("CREATE TABLE t (id TEXT PRIMARY KEY) WITHOUT ROWID")
        self.assertEqual(row_identity(self.db, "t"), (None, None))

    def test_sql_literals(self):
        for value in (None, 42, 3.5, "O'Brien", "a\x00b", b"\x00\xff", float("inf")):
            with self.subTest(value=value):
                self.assertEqual(self.db.execute("SELECT " + sql_literal(value)).fetchone()[0], value)

    def test_backup_wal(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.db"
            dest = Path(directory) / "backup.db"
            db = sqlite3.connect(source)
            try:
                db.execute("PRAGMA journal_mode=WAL")
                db.execute("CREATE TABLE t (x)")
                db.execute("INSERT INTO t VALUES (123)")
                db.commit()
                backup_database(db, dest)
                with self.assertRaises(FileExistsError):
                    backup_database(db, dest)
                copy = sqlite3.connect(dest)
                try:
                    self.assertEqual(copy.execute("SELECT x FROM t").fetchone()[0], 123)
                finally:
                    copy.close()
            finally:
                db.close()

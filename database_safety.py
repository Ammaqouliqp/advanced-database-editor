"""SQLite safety helpers independent of the GUI."""
import math
import sqlite3
import tempfile
from pathlib import Path


def quote_identifier(name):
    if not isinstance(name, str) or not name or "\x00" in name:
        raise ValueError("Invalid SQLite identifier")
    return '"' + name.replace('"', '""') + '"'


def row_identity(connection, table):
    """Return an unshadowed internal rowid and a collision-free display alias."""
    quoted = quote_identifier(table)
    columns = {row[1].casefold() for row in connection.execute(f"PRAGMA table_xinfo({quoted})")}
    alias = "__ade_rowid__"
    while alias.casefold() in columns:
        alias += "_"
    for expression in ("rowid", "_rowid_", "oid"):
        if expression in columns:
            continue
        try:
            connection.execute(f"SELECT {expression} FROM {quoted} LIMIT 0")
        except sqlite3.OperationalError:
            continue
        return expression, alias
    return None, None


def backup_database(connection, destination):
    """Create a consistent snapshot, including committed WAL data."""
    destination = Path(destination)
    if destination.exists():
        raise FileExistsError("Choose a new backup filename.")
    with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as handle:
        temporary = Path(handle.name)
    try:
        target = sqlite3.connect(temporary)
        try:
            connection.backup(target)
        finally:
            target.close()
        # Exclusive destination creation avoids replacing an existing backup.
        with destination.open("xb") as output:
            try:
                with temporary.open("rb") as source:
                    import shutil
                    shutil.copyfileobj(source, output)
            except BaseException:
                output.close()
                destination.unlink(missing_ok=True)
                raise
    finally:
        temporary.unlink(missing_ok=True)


def sql_literal(value):
    if value is None:
        return "NULL"
    if isinstance(value, bytes):
        return "X'" + value.hex() + "'"
    if isinstance(value, str):
        if "\x00" in value:
            return "CAST(X'" + value.encode("utf-8").hex() + "' AS TEXT)"
        return "'" + value.replace("'", "''") + "'"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        if math.isinf(value):
            return "-9e999" if value < 0 else "9e999"
        return repr(value) if math.isfinite(value) else "NULL"
    raise TypeError("Unsupported SQLite value")


def json_value(value):
    if isinstance(value, bytes):
        return {"encoding": "hex", "data": value.hex()}
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    return value

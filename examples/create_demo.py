"""Create a fictional inventory database without overwriting existing files."""
import argparse
from pathlib import Path
import sqlite3


def create_demo(path):
    path = Path(path)
    # Exclusive creation; never replace the user's database.
    with path.open("xb"):
        pass
    try:
        db = sqlite3.connect(path)
        try:
            db.executescript("""
                PRAGMA foreign_keys=ON;
                CREATE TABLE categories(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL);
                CREATE TABLE products(
                    id INTEGER PRIMARY KEY, name TEXT NOT NULL,
                    category_id INTEGER NOT NULL REFERENCES categories(id),
                    stock INTEGER NOT NULL CHECK(stock>=0),
                    price_cents INTEGER NOT NULL CHECK(price_cents>=0)
                );
                CREATE TABLE stock_events(
                    id INTEGER PRIMARY KEY, product_id INTEGER REFERENCES products(id),
                    delta INTEGER NOT NULL, note TEXT
                );
                INSERT INTO categories VALUES (1,'Stationery'),(2,'Electronics'),(3,'Accessories');
                INSERT INTO products VALUES
                  (1,'Notebook',1,42,650),(2,'Mechanical pencil',1,18,420),
                  (3,'USB cable',2,27,890),(4,'Desk lamp',2,12,2490),
                  (5,'Canvas pouch',3,35,1250),(6,'Laptop stand',3,8,3290);
                INSERT INTO stock_events VALUES (1,1,42,'Opening stock'),(2,2,18,'Opening stock');
            """)
            db.commit()
        finally:
            db.close()
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    return path


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",nargs="?",default="demo.db")
    args=parser.parse_args()
    try:
        print("Created:",create_demo(args.output))
    except (OSError, sqlite3.Error) as error:
        parser.exit(1,f"Error: {error}\n")

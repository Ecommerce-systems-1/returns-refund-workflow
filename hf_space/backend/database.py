import sqlite3, os
from datetime import date, timedelta
from contextlib import contextmanager

DB_PATH = os.environ.get("DB_PATH", "returns.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn

@contextmanager
def db_session():
    conn = get_conn()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db():
    with db_session() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS orders (
            id TEXT PRIMARY KEY, customer_id TEXT NOT NULL,
            order_date TEXT NOT NULL, total_amount REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS order_items (
            id TEXT PRIMARY KEY, order_id TEXT NOT NULL,
            product_name TEXT NOT NULL, quantity INTEGER NOT NULL, unit_price REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS returns (
            id TEXT PRIMARY KEY, order_id TEXT NOT NULL, order_item_id TEXT NOT NULL,
            reason TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'REQUESTED',
            refund_amount REAL NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
            UNIQUE(order_item_id)
        );
        CREATE TABLE IF NOT EXISTS return_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT, return_id TEXT NOT NULL,
            from_status TEXT, to_status TEXT NOT NULL, occurred_at TEXT NOT NULL
        );
        """)
        seed_data(conn)

def seed_data(conn):
    if conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] > 0:
        return
    today = date.today()
    for i in range(1, 11):
        order_date = (today - timedelta(days=i * 2)).isoformat()
        conn.execute("INSERT INTO orders VALUES (?,?,?,?)",
                     (f"ORD-{i:03d}", f"CUST-{i:02d}", order_date, round(i * 49.99, 2)))
    products = ["T-Shirt","Sneakers","Backpack","Watch","Headphones",
                "Jacket","Jeans","Sunglasses","Belt","Wallet",
                "Laptop Bag","Running Shoes","Hoodie","Cap","Socks",
                "Gloves","Scarf","Boots","Dress","Shorts"]
    for i in range(1, 21):
        order_id = f"ORD-{((i-1)//2)+1:03d}"
        conn.execute("INSERT INTO order_items VALUES (?,?,?,?,?)",
                     (f"ITEM-{i:03d}", order_id, products[i-1], 1, round(i * 12.99, 2)))
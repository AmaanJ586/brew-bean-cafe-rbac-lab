import os
import sqlite3
import sys
from werkzeug.security import generate_password_hash

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT_DIR, "app"))

from app import DB_PATH, init_db  # noqa: E402


def seed():
    init_db()
    db = sqlite3.connect(DB_PATH)

    branches = [
        ("Downtown Roastery", "SampleCity"),
        ("Campus Kiosk", "SampleCity"),
        ("Riverside Café", "SampleCity"),
    ]
    for name, city in branches:
        db.execute("INSERT OR IGNORE INTO branches (name, city) VALUES (?, ?)", (name, city))

    branch_ids = {
        row[0]: row[1]
        for row in db.execute("SELECT name, id FROM branches").fetchall()
    }

    users = [
        ("owner_demo", "OwnerPass123!", "owner", branch_ids["Downtown Roastery"]),
        ("mgr_downtown", "ManagerPass123!", "branch_manager", branch_ids["Downtown Roastery"]),
        ("barista_campus", "BaristaPass123!", "barista", branch_ids["Campus Kiosk"]),
        ("cust_alice", "CustomerPass123!", "customer", branch_ids["Riverside Café"]),
        ("cust_bob", "CustomerPass123!", "customer", branch_ids["Downtown Roastery"]),
    ]
    for username, password, role, branch_id in users:
        db.execute(
            "INSERT OR IGNORE INTO users (username, password_hash, role, branch_id) VALUES (?, ?, ?, ?)",
            (username, generate_password_hash(password), role, branch_id),
        )

    if db.execute("SELECT COUNT(*) FROM menu_items").fetchone()[0] == 0:
        menu = [
            ("Espresso", 350, 1),
            ("Oat Cortado", 475, 1),
            ("Cold Brew", 500, 1),
            ("Cardamom Bun", 425, 1),
        ]
        db.executemany("INSERT INTO menu_items (name, price_cents, available) VALUES (?, ?, ?)", menu)

    if db.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 0:
        user_ids = dict(db.execute("SELECT username, id FROM users").fetchall())
        item_ids = [r[0] for r in db.execute("SELECT id FROM menu_items ORDER BY id").fetchall()]
        orders = [
            (branch_ids["Downtown Roastery"], user_ids["cust_bob"], item_ids[0], "queued"),
            (branch_ids["Campus Kiosk"], user_ids["cust_alice"], item_ids[1], "preparing"),
            (branch_ids["Riverside Café"], user_ids["cust_alice"], item_ids[2], "completed"),
        ]
        db.executemany(
            "INSERT INTO orders (branch_id, customer_id, menu_item_id, status) VALUES (?, ?, ?, ?)",
            orders,
        )

    db.commit()
    db.close()
    print("Seeded Brew & Bean Cafe synthetic lab database.")


if __name__ == "__main__":
    seed()
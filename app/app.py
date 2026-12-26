import os
import sqlite3
from functools import wraps
from flask import Flask, g, redirect, render_template_string, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "cafe_lab.db")

app = Flask(__name__)
app.secret_key = os.environ.get("CAFE_SECRET_KEY", "dev-only-change-before-prod")

VALID_ROLES = ("owner", "branch_manager", "barista", "customer")

LAYOUT = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{{ title }} | Brew & Bean Cafe Lab</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 900px; margin: 2rem auto; padding: 0 1rem; line-height: 1.5; }
    nav { display: flex; gap: 1rem; padding-bottom: 0.75rem; border-bottom: 1px solid #ccc; margin-bottom: 1.25rem; flex-wrap: wrap; }
    .notice { background: #fff8e6; border: 1px solid #d4a017; padding: 0.6rem 0.9rem; margin-bottom: 1rem; font-size: 0.9rem; }
    table { width: 100%; border-collapse: collapse; margin-top: 0.75rem; }
    th, td { border: 1px solid #ddd; padding: 0.45rem 0.6rem; text-align: left; }
    form { display: flex; flex-direction: column; gap: 0.6rem; max-width: 380px; }
    input, select, button { padding: 0.45rem; font-size: 1rem; }
    .err { color: #a61b1b; font-weight: bold; }
  </style>
</head>
<body>
  <div class="notice">
    <strong>Isolated Lab Notice:</strong> Localhost-only staging portal (<code>127.0.0.1:5000</code>) with synthetic sample data only. No real customers or production systems.
  </div>
  <nav>
    <a href="{{ url_for('menu_view') }}">Menu</a>
    <a href="{{ url_for('orders_view') }}">Orders</a>
    <a href="{{ url_for('staff_view') }}">Staff Portal</a>
    {% if session.get('user_id') %}
      <span>{{ session.get('username') }} ({{ session.get('role') }}, Branch #{{ session.get('branch_id') }})</span>
      <a href="{{ url_for('logout') }}">Logout</a>
    {% else %}
      <a href="{{ url_for('login') }}">Login</a>
    {% endif %}
  </nav>
  {% if error %}<p class="err">{{ error }}</p>{% endif %}
  {{ body | safe }}
</body>
</html>
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_PATH)
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS branches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            city TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK (role IN ('owner', 'branch_manager', 'barista', 'customer')),
            branch_id INTEGER NOT NULL,
            FOREIGN KEY (branch_id) REFERENCES branches(id)
        );

        CREATE TABLE IF NOT EXISTS menu_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price_cents INTEGER NOT NULL,
            available INTEGER NOT NULL DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            branch_id INTEGER NOT NULL,
            customer_id INTEGER NOT NULL,
            menu_item_id INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'queued',
            FOREIGN KEY (branch_id) REFERENCES branches(id),
            FOREIGN KEY (customer_id) REFERENCES users(id),
            FOREIGN KEY (menu_item_id) REFERENCES menu_items(id)
        );
        """
    )
    db.commit()
    db.close()


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper


def roles_required(*allowed_roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if not session.get("user_id"):
                return redirect(url_for("login"))
            if session.get("role") not in allowed_roles:
                return render_template_string(
                    LAYOUT,
                    title="Forbidden",
                    error="Your role does not have permission for this page.",
                    body="<h1>403 Forbidden</h1>",
                ), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator


@app.route("/")
def index():
    return redirect(url_for("menu_view"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = get_db().execute(
            "SELECT id, username, password_hash, role, branch_id FROM users WHERE username = ?",
            (username,),
        ).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            session["branch_id"] = user["branch_id"]
            return redirect(url_for("orders_view"))
        error = "Invalid sample credentials."
    form_html = """
    <h1>Login</h1>
    <form method="post">
      <label>Username <input name="username" required></label>
      <label>Password <input type="password" name="password" required></label>
      <button type="submit">Sign In</button>
    </form>
    """
    return render_template_string(LAYOUT, title="Login", error=error, body=form_html)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/menu")
def menu_view():
    items = get_db().execute("SELECT id, name, price_cents, available FROM menu_items ORDER BY id").fetchall()
    rows = "".join(
        f"<tr><td>{i['id']}</td><td>{i['name']}</td><td>${i['price_cents']/100:.2f}</td>"
        f"<td>{'Available' if i['available'] else 'Sold Out'}</td></tr>"
        for i in items
    )
    body = f"<h1>Menu</h1><table><tr><th>ID</th><th>Item</th><th>Price</th><th>Status</th></tr>{rows}</table>"
    return render_template_string(LAYOUT, title="Menu", error=None, body=body)


@app.route("/orders", methods=["GET", "POST"])
@login_required
def orders_view():
    db = get_db()
    role = session.get("role")
    user_id = session.get("user_id")
    branch_id = session.get("branch_id")

    if request.method == "POST":
        menu_item_id = int(request.form.get("menu_item_id", "1"))
        target_branch = int(request.form.get("branch_id", branch_id))
        if role == "customer":
            target_branch = branch_id
        db.execute(
            "INSERT INTO orders (branch_id, customer_id, menu_item_id, status) VALUES (?, ?, ?, 'queued')",
            (target_branch, user_id, menu_item_id),
        )
        db.commit()
        return redirect(url_for("orders_view"))

    if role == "owner":
        orders = db.execute("SELECT id, branch_id, customer_id, menu_item_id, status FROM orders ORDER BY id").fetchall()
    elif role in ("branch_manager", "barista"):
        orders = db.execute(
            "SELECT id, branch_id, customer_id, menu_item_id, status FROM orders WHERE branch_id = ? ORDER BY id",
            (branch_id,),
        ).fetchall()
    else:
        orders = db.execute(
            "SELECT id, branch_id, customer_id, menu_item_id, status FROM orders WHERE customer_id = ? ORDER BY id",
            (user_id,),
        ).fetchall()

    menu_items = db.execute("SELECT id, name FROM menu_items ORDER BY id").fetchall()
    options = "".join(f"<option value='{m['id']}'>{m['name']}</option>" for m in menu_items)
    rows = "".join(
        f"<tr><td><a href='{url_for('order_detail', order_id=o['id'])}'>#{o['id']}</a></td>"
        f"<td>Branch {o['branch_id']}</td><td>User {o['customer_id']}</td>"
        f"<td>Item {o['menu_item_id']}</td><td>{o['status']}</td></tr>"
        for o in orders
    )
    body = f"""
    <h1>Orders</h1>
    <form method="post">
      <label>Menu Item <select name="menu_item_id">{options}</select></label>
      <label>Branch ID <input type="number" name="branch_id" value="{branch_id}" min="1" max="3"></label>
      <button type="submit">Place Sample Order</button>
    </form>
    <table><tr><th>Order</th><th>Branch</th><th>Customer</th><th>Item</th><th>Status</th></tr>{rows}</table>
    """
    return render_template_string(LAYOUT, title="Orders", error=None, body=body)


@app.route("/orders/<int:order_id>")
@login_required
def order_detail(order_id):
    # Intentional Task 1 baseline: checks login only; Task 2 will document object-level IDOR checks.
    order = get_db().execute(
        "SELECT id, branch_id, customer_id, menu_item_id, status FROM orders WHERE id = ?",
        (order_id,),
    ).fetchone()
    if not order:
        return render_template_string(LAYOUT, title="Not Found", error="Order not found.", body=""), 404
    body = (
        f"<h1>Order #{order['id']}</h1>"
        f"<p>Branch: {order['branch_id']} | Customer ID: {order['customer_id']} | "
        f"Menu Item: {order['menu_item_id']} | Status: {order['status']}</p>"
    )
    return render_template_string(LAYOUT, title=f"Order #{order['id']}", error=None, body=body)

@app.route("/orders/<int:order_id>/status", methods=["POST"])
@login_required
def update_order_status(order_id):
    # Intentional Task 2 baseline: checks login only (no role or branch check).
    new_status = request.form.get("status", "preparing").strip()
    db = get_db()
    order = db.execute("SELECT id, branch_id, status FROM orders WHERE id = ?", (order_id,)).fetchone()
    if not order:
        return "Not found", 404
    db.execute("UPDATE orders SET status = ? WHERE id = ?", (new_status, order_id))
    db.commit()
    return f"Updated order #{order_id} (branch {order['branch_id']}) to {new_status}\n", 200

@app.route("/staff")
@roles_required("owner", "branch_manager", "barista")
def staff_view():
    users = get_db().execute("SELECT id, username, role, branch_id FROM users ORDER BY id").fetchall()
    rows = "".join(
        f"<tr><td>{u['id']}</td><td>{u['username']}</td><td>{u['role']}</td><td>Branch {u['branch_id']}</td></tr>"
        for u in users
    )
    body = f"<h1>Staff Directory (Sample)</h1><table><tr><th>ID</th><th>User</th><th>Role</th><th>Branch</th></tr>{rows}</table>"
    return render_template_string(LAYOUT, title="Staff", error=None, body=body)


if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=False)
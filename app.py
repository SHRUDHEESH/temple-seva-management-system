
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path
from datetime import datetime
import os
import webbrowser
import threading

app = Flask(__name__)
app.secret_key = "change-this-secret-before-real-use"

BASE_DIR = Path(__file__).resolve().parent
APP_DATA_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "TempleSeva"
APP_DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = APP_DATA_DIR / "temple_seva.db"


# Seva code, English name, Kannada name, price
SEVAS = [
    ("01", "Maha Pooja", "ಮಹಾಪೂಜೆ", 350),
    ("02", "Shesha Seve", "ಶೇಷ ಸೇವೆ", 400),
    ("03", "Rudrabhisheka", "ರುದ್ರಾಭಿಷೇಕ", 100),
    ("04", "Ksheerabhisheka", "ಕ್ಷೀರಾಭಿಷೇಕ", 50),
    ("05", "Karpoora Aarathi", "ಕರ್ಪೂರ ಆರತಿ", 10),
    ("06", "Panchamrutha Abhisheka", "ಪಂಚಾಮೃತ ಅಭಿಷೇಕ", 70),
    ("07", "Haalu Paayasa", "ಹಾಲು ಪಾಯಸ", 100),
    ("08", "Guda Paayasa", "ಬೆಲ್ಲದ ಪಾಯಸ", 100),
    ("09", "Panchakajjaya", "ಪಂಚಕಜ್ಜಾಯ", 50),
    ("10", "Karthika Pooja (Small)", "ಕಾರ್ತಿಕ ಪೂಜೆ (ಸಣ್ಣದು)", 200),
    ("11", "Karthika Pooja (Big)", "ಕಾರ್ತಿಕ ಪೂಜೆ (ದೊಡ್ಡದು)", 400),
    ("12", "Ashtothara Archane", "ಅಷ್ಟೋತ್ತರ ಅರ್ಚನೆ", 50),
    ("13", "Sahasra Namarchane", "ಸಹಸ್ರ ನಾಮಾರ್ಚನೆ", 150),
    ("14", "Nandaadeepa", "ನಂದಾದೀಪ", 250),
    ("15", "Sarva Seve", "ಸರ್ವ ಸೇವೆ", 600),
    ("16", "Ondu Dinada Seve", "ಒಂದು ದಿನದ ಸೇವೆ", 1000),
    ("17", "Appakajjaya", "ಅಪ್ಪಕಜ್ಜಾಯ", 300),
    ("18", "Ashtothara", "ಅಷ್ಟೋತ್ತರ", 50),
    ("19", "Ganapathi Havana", "ಗಣಪತಿ ಹವನ", 750),
    ("20", "Stambha Deepa Seve", "ಸ್ತಂಭ ದೀಪ ಸೇವೆ", 1000),
    ("21", "Ashtothara Archane (2)", "ಅಷ್ಟೋತ್ತರ ಅರ್ಚನೆ (2)", 50),
    ("22", "Sahasra Namarchane (2)", "ಸಹಸ್ರ ನಾಮಾರ್ಚನೆ (2)", 150),
    ("23", "Kunkumarchane", "ಕುಂಕುಮಾರ್ಚನೆ", 30),
    ("24", "Durga Pooja", "ದುರ್ಗಾ ಪೂಜೆ", 500),
    ("25", "Trishati", "ತ್ರಿಶತಿ", 100),
    ("26", "Trimadhura", "ತ್ರಿಮಧುರ", 100),
    ("27", "Hoovina Pooja", "ಹೂವಿನ ಪೂಜೆ", 200),
    ("28", "Kalasha Snana", "ಕಲಶ ಸ್ನಾನ", 20),
    ("29", "Shani Pooja", "ಶನಿ ಪೂಜೆ", 350),
    ("30", "Ashlesha Bali", "ಆಶ್ಲೇಷ ಬಲಿ", 1000),
    ("31", "Satyanarayana Pooja", "ಸತ್ಯನಾರಾಯಣ ಪೂಜೆ", 1500),
    ("32", "Naga Tambila", "ನಾಗ ತಂಬಿಲ", 200),
    ("33", "Raktheshwari Tambila", "ರಕ್ತೇಶ್ವರಿ ತಂಬಿಲ", 200),
    ("34", "Doomavathi Tambila", "ಧೂಮಾವತಿ ತಂಬಿಲ", 200),
    ("35", "Ashwatha Pooja", "ಅಶ್ವತ್ಥ ಪೂಜೆ", 200),
    ("36", "Garike Homa", "ಗರಿಕೆ ಹೋಮ", 1000),
    ("37", "Sthala Kaanike (Homa)", "ಸ್ಥಳ ಕಾಣಿಕೆ (ಹೋಮ)", 1000),
    ("38", "Dwichakra", "ದ್ವಿಚಕ್ರ", 50),
    ("39", "Trichakra", "ತ್ರಿಚಕ್ರ", 70),
    ("40", "Chatushchakra", "ಚತುಷ್ಚಕ್ರ", 100),
    ("41", "Ghana Vaahana", "ಘನ ವಾಹನ", 200),
    ("42", "Sthala Kaanike", "ಸ್ಥಳ ಕಾಣಿಕೆ", 2000),
    ("43", "HannuKaayi", "ಹಣ್ಣು ಕಾಯಿ", 2),
    ("44", "Mangalaarathi", "ಮಂಗಳಾರತಿ", 10),
]


def connect_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def add_column_if_missing(db, table, column, definition):
    columns = [
        row["name"]
        for row in db.execute(f"PRAGMA table_info({table})").fetchall()
    ]

    if column not in columns:
        db.execute(
            f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
        )


def init_db():
    with connect_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS sevas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT NOT NULL,
            name TEXT NOT NULL,
            price INTEGER NOT NULL,
            active INTEGER NOT NULL DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS receipts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            receipt_number TEXT UNIQUE,
            created_at TEXT NOT NULL,
            payment_mode TEXT NOT NULL,
            total_amount INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS receipt_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            receipt_id INTEGER NOT NULL,
            seva_code TEXT NOT NULL,
            seva_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            rate INTEGER NOT NULL,
            amount INTEGER NOT NULL,
            FOREIGN KEY(receipt_id) REFERENCES receipts(id)
        );
        """)

        # Add Kannada columns to existing database safely.
        add_column_if_missing(
            db, "sevas", "kannada_name", "TEXT"
        )

        add_column_if_missing(
            db, "receipt_items", "seva_kannada_name", "TEXT"
        )

        # Insert sevas if the seva table is empty.
        count = db.execute(
            "SELECT COUNT(*) FROM sevas"
        ).fetchone()[0]

        if count == 0:
            db.executemany("""
                INSERT INTO sevas
                (code, name, kannada_name, price)
                VALUES (?, ?, ?, ?)
            """, SEVAS)

        # Ensure Seva 43 and 44 exist in older databases.
        for code, name, kannada, price in SEVAS[-2:]:
            db.execute("""
                INSERT INTO sevas
                (code, name, kannada_name, price, active)
                SELECT ?, ?, ?, ?, 1
                WHERE NOT EXISTS (
                    SELECT 1 FROM sevas
                    WHERE code = ? AND name = ?
                )
            """, (code, name, kannada, price, code, name))

        # Update Kannada names for all existing seva records.
        for code, name, kannada, price in SEVAS:
            db.execute("""
                UPDATE sevas
                SET kannada_name = ?
                WHERE code = ?
            """, (kannada, code))

        # Correct Seva 17 English spelling.
        db.execute("""
            UPDATE sevas
            SET name = 'Appakajjaya'
            WHERE code = '17'
        """)

        # Add Kannada names to old receipt items.
        for code, name, kannada, price in SEVAS:
            db.execute("""
                UPDATE receipt_items
                SET seva_kannada_name = ?
                WHERE seva_code = ?
                  AND (seva_kannada_name IS NULL
                       OR seva_kannada_name = '')
            """, (kannada, code))

        db.commit()


@app.template_filter("money")
def money(value):
    return f"₹{int(value):,.2f}"


@app.route("/")
def index():
    with connect_db() as db:
        sevas = db.execute("""
            SELECT * FROM sevas
            WHERE active = 1
            ORDER BY CAST(code AS INTEGER), id
        """).fetchall()

        today = datetime.now().strftime("%Y-%m-%d")

        stats = db.execute("""
            SELECT COUNT(*) AS count,
                   COALESCE(SUM(total_amount), 0) AS total
            FROM receipts
            WHERE substr(created_at, 1, 10) = ?
        """, (today,)).fetchone()

        recent = db.execute("""
            SELECT * FROM receipts
            ORDER BY id DESC LIMIT 5
        """).fetchall()

    return render_template(
        "index.html",
        sevas=sevas,
        stats=stats,
        recent=recent
    )


@app.post("/create")
def create_receipt():
    seva_ids = request.form.getlist("seva_id")
    quantities = request.form.getlist("quantity")

    payment_mode = request.form.get("payment_mode", "Cash")

    if payment_mode not in ("Cash", "UPI", "Card"):
        payment_mode = "Cash"

    selected = []

    with connect_db() as db:
        for raw_id, raw_qty in zip(seva_ids, quantities):
            try:
                seva_id = int(raw_id)
                qty = int(raw_qty)
            except (ValueError, TypeError):
                continue

            if qty < 1 or qty > 999:
                continue

            seva = db.execute("""
                SELECT code, name, kannada_name, price
                FROM sevas
                WHERE id = ? AND active = 1
            """, (seva_id,)).fetchone()

            if seva:
                selected.append({
                    "code": seva["code"],
                    "name": seva["name"],
                    "kannada_name": seva["kannada_name"] or "",
                    "qty": qty,
                    "rate": seva["price"],
                    "amount": qty * seva["price"]
                })

        if not selected:
            flash(
                "Please add at least one seva with quantity 1 or more.",
                "error"
            )
            return redirect(url_for("index"))

        total = sum(item["amount"] for item in selected)
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor = db.execute("""
            INSERT INTO receipts
            (receipt_number, created_at, payment_mode, total_amount)
            VALUES (?, ?, ?, ?)
        """, ("PENDING", created_at, payment_mode, total))

        receipt_id = cursor.lastrowid
        receipt_number = f"C {receipt_id:06d}"

        db.execute(
            "UPDATE receipts SET receipt_number = ? WHERE id = ?",
            (receipt_number, receipt_id)
        )

        for item in selected:
            db.execute("""
                INSERT INTO receipt_items
                (receipt_id, seva_code, seva_name, seva_kannada_name,
                 quantity, rate, amount)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                receipt_id,
                item["code"],
                item["name"],
                item["kannada_name"],
                item["qty"],
                item["rate"],
                item["amount"]
            ))

        db.commit()

    return redirect(url_for("receipt", receipt_id=receipt_id))


@app.route("/receipt/<int:receipt_id>")
def receipt(receipt_id):
    with connect_db() as db:
        receipt_row = db.execute(
            "SELECT * FROM receipts WHERE id = ?",
            (receipt_id,)
        ).fetchone()

        if not receipt_row:
            return "Receipt not found", 404

        items = db.execute("""
            SELECT * FROM receipt_items
            WHERE receipt_id = ?
            ORDER BY id
        """, (receipt_id,)).fetchall()

    created = datetime.strptime(
        receipt_row["created_at"],
        "%Y-%m-%d %H:%M:%S"
    )

    return render_template(
        "receipt.html",
        receipt=receipt_row,
        items=items,
        created=created
    )


@app.route("/history")
def history():
    mode = request.args.get("mode", "daily")

    if mode not in ("daily", "monthly", "all"):
        mode = "daily"

    today = datetime.now().strftime("%Y-%m-%d")
    current_month = datetime.now().strftime("%Y-%m")

    day = request.args.get("day", today)
    month = request.args.get("month", current_month)
    q = request.args.get("q", "").strip()

    try:
        datetime.strptime(day, "%Y-%m-%d")
    except ValueError:
        day = today

    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        month = current_month

    conditions, params = [], []

    if mode == "daily":
        conditions.append("substr(created_at, 1, 10) = ?")
        params.append(day)
    elif mode == "monthly":
        conditions.append("substr(created_at, 1, 7) = ?")
        params.append(month)

    if q:
        conditions.append(
            "(receipt_number LIKE ? OR created_at LIKE ?)"
        )
        params.extend([f"%{q}%", f"%{q}%"])

    where_sql = (
        "WHERE " + " AND ".join(conditions)
        if conditions else ""
    )

    item_conditions, item_params = [], []

    if mode == "daily":
        item_conditions.append("substr(r.created_at, 1, 10) = ?")
        item_params.append(day)
    elif mode == "monthly":
        item_conditions.append("substr(r.created_at, 1, 7) = ?")
        item_params.append(month)

    if q:
        item_conditions.append(
            "(r.receipt_number LIKE ? OR r.created_at LIKE ?)"
        )
        item_params.extend([f"%{q}%", f"%{q}%"])

    item_where_sql = (
        "WHERE " + " AND ".join(item_conditions)
        if item_conditions else ""
    )

    with connect_db() as db:
        receipts = db.execute(f"""
            SELECT * FROM receipts
            {where_sql}
            ORDER BY id DESC
        """, params).fetchall()

        summary = db.execute(f"""
            SELECT COUNT(*) AS receipt_count,
                   COALESCE(SUM(total_amount), 0) AS total_amount,
                   COALESCE(SUM(CASE WHEN payment_mode = 'Cash'
                       THEN total_amount ELSE 0 END), 0) AS cash_total,
                   COALESCE(SUM(CASE WHEN payment_mode = 'UPI'
                       THEN total_amount ELSE 0 END), 0) AS upi_total,
                   COALESCE(SUM(CASE WHEN payment_mode = 'Card'
                       THEN total_amount ELSE 0 END), 0) AS card_total
            FROM receipts
            {where_sql}
        """, params).fetchone()

        seva_summary = db.execute(f"""
            SELECT ri.seva_code, ri.seva_name,
                   COUNT(DISTINCT ri.receipt_id) AS receipt_count,
                   COALESCE(SUM(ri.quantity), 0) AS total_quantity,
                   COALESCE(SUM(ri.amount), 0) AS total_amount
            FROM receipt_items ri
            JOIN receipts r ON r.id = ri.receipt_id
            {item_where_sql}
            GROUP BY ri.seva_code, ri.seva_name
            ORDER BY CAST(ri.seva_code AS INTEGER), ri.seva_code
        """, item_params).fetchall()

    return render_template(
        "history.html",
        receipts=receipts,
        summary=summary,
        seva_summary=seva_summary,
        mode=mode,
        day=day,
        month=month,
        q=q
    )


@app.route("/sevas")
def sevas_page():
    with connect_db() as db:
        sevas = db.execute("""
            SELECT * FROM sevas
            ORDER BY CAST(code AS INTEGER), id
        """).fetchall()

    return render_template("sevas.html", sevas=sevas)


@app.post("/sevas/<int:seva_id>/toggle")
def toggle_seva(seva_id):
    with connect_db() as db:
        db.execute("""
            UPDATE sevas
            SET active = CASE active WHEN 1 THEN 0 ELSE 1 END
            WHERE id = ?
        """, (seva_id,))

        db.commit()

    return redirect(url_for("sevas_page"))


if __name__ == "__main__":
    init_db()

    threading.Timer(
        1.5,
        lambda: webbrowser.open("http://127.0.0.1:5000")
    ).start()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )


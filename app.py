import sqlite3
from pathlib import Path
from datetime import date

from flask import Flask, jsonify, redirect, render_template, request, url_for

app = Flask(__name__)

DB_FILE = Path(__file__).parent / "data" / "transactions.db"


def get_connection():
    DB_FILE.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount INTEGER NOT NULL,
            type TEXT NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL
        )
        """
    )
    return conn


def load_transactions():
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT id, title, amount, type, category, date
            FROM transactions
            ORDER BY date DESC, id DESC
            """
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def execute_write(query, params=()):
    conn = get_connection()
    try:
        with conn:
            conn.execute(query, params)
    finally:
        conn.close()


def parse_transaction_form(form):
    title = form.get("title", "").strip()
    amount_text = form.get("amount", "").strip()
    transaction_type = form.get("type", "")
    category = form.get("category", "").strip()
    transaction_date = form.get("date", "").strip()

    try:
        amount = int(amount_text)
    except ValueError:
        return None

    if (
        not title
        or len(title) > 80
        or amount <= 0
        or transaction_type not in ("income", "expense")
        or not category
        or not transaction_date
    ):
        return None

    return (title, amount, transaction_type, category, transaction_date)


def get_summary():
    conn = get_connection()
    try:
        row = conn.execute(
            """
            SELECT
                COALESCE(SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END), 0) AS income,
                COALESCE(SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END), 0) AS expenses
            FROM transactions
            """
        ).fetchone()
        income = row["income"]
        expenses = row["expenses"]
        return {
            "income": income,
            "expenses": expenses,
            "balance": income - expenses,
        }
    finally:
        conn.close()


@app.route("/")
def index():
    transactions = load_transactions()
    summary = get_summary()

    return render_template(
        "index.html",
        transactions=transactions,
        summary=summary,
        today=date.today().isoformat(),
    )


@app.route("/transactions", methods=["POST"])
def add_transaction():
    parsed = parse_transaction_form(request.form)
    if parsed is None:
        return redirect(url_for("index"))

    execute_write(
        """
        INSERT INTO transactions (title, amount, type, category, date)
        VALUES (?, ?, ?, ?, ?)
        """,
        parsed,
    )
    return redirect(url_for("index"))


@app.route("/transactions/<int:transaction_id>/delete", methods=["POST"])
def delete_transaction(transaction_id):
    execute_write("DELETE FROM transactions WHERE id = ?", (transaction_id,))
    return redirect(url_for("index"))


@app.route("/transactions/<int:transaction_id>/edit", methods=["POST"])
def edit_transaction(transaction_id):
    parsed = parse_transaction_form(request.form)
    if parsed is None:
        return redirect(url_for("index"))

    execute_write(
        """
        UPDATE transactions
        SET title = ?, amount = ?, type = ?, category = ?, date = ?
        WHERE id = ?
        """,
        (*parsed, transaction_id),
    )
    return redirect(url_for("index"))


@app.route("/transactions/clear", methods=["POST"])
def clear_transactions():
    execute_write("DELETE FROM transactions")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)

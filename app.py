import sqlite3
from pathlib import Path
from datetime import date

from flask import Flask, jsonify, redirect, render_template, request, url_for

app = Flask(__name__)

DB_FILE = Path(__file__).parent / "data" / "transactions.db"


def get_connection():
    """Open a SQLite connection and ensure the transactions table exists."""
    DB_FILE.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY,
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
    """Read transactions from the SQLite database."""
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT id, title, amount, type, category, date FROM transactions"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def save_transactions(transactions):
    """Write transactions to the SQLite database."""
    conn = get_connection()
    try:
        with conn:
            conn.execute("DELETE FROM transactions")
            conn.executemany(
                """
                INSERT INTO transactions (id, title, amount, type, category, date)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        item["id"],
                        item["title"],
                        item["amount"],
                        item["type"],
                        item["category"],
                        item["date"],
                    )
                    for item in transactions
                ],
            )
    finally:
        conn.close()


def get_summary(transactions):
    """Calculate income, expenses, and balance."""
    income = sum(item["amount"] for item in transactions if item["type"] == "income")
    expenses = sum(item["amount"] for item in transactions if item["type"] == "expense")

    return {
        "income": income,
        "expenses": expenses,
        "balance": income - expenses,
    }


@app.route("/")
def index():
    transactions = load_transactions()
    summary = get_summary(transactions)

    return render_template(
        "index.html",
        transactions=sorted(
            transactions,
            key=lambda item: (item["date"], item["id"]),
            reverse=True,
        ),
        summary=summary,
        today=date.today().isoformat(),
    )


@app.route("/transactions", methods=["POST"])
def add_transaction():
    title = request.form.get("title", "").strip()
    amount_text = request.form.get("amount", "").strip()
    transaction_type = request.form.get("type", "")
    category = request.form.get("category", "").strip()
    transaction_date = request.form.get("date", "").strip()

    if not title or len(title) > 80:
        return redirect(url_for("index"))

    try:
        amount = int(amount_text)
    except ValueError:
        return redirect(url_for("index"))

    if amount <= 0:
        return redirect(url_for("index"))

    if transaction_type not in ("income", "expense"):
        return redirect(url_for("index"))

    if not category or not transaction_date:
        return redirect(url_for("index"))

    transactions = load_transactions()

    new_transaction = {
        "id": max(
            (item["id"] for item in transactions),
            default=0,
        )
        + 1,
        "title": title,
        "amount": amount,
        "type": transaction_type,
        "category": category,
        "date": transaction_date,
    }

    transactions.append(new_transaction)
    save_transactions(transactions)

    return redirect(url_for("index"))


@app.route("/transactions/<int:transaction_id>/delete", methods=["POST"])
def delete_transaction(transaction_id):
    transactions = load_transactions()

    transactions = [item for item in transactions if item["id"] != transaction_id]

    save_transactions(transactions)
    return redirect(url_for("index"))


@app.route("/transactions/<int:transaction_id>/edit", methods=["POST"])
def edit_transaction(transaction_id):
    transactions = load_transactions()

    title = request.form.get("title", "").strip()
    amount_text = request.form.get("amount", "").strip()
    transaction_type = request.form.get("type", "")
    category = request.form.get("category", "").strip()
    transaction_date = request.form.get("date", "").strip()

    try:
        amount = int(amount_text)
    except ValueError:
        return redirect(url_for("index"))

    if (
        not title
        or len(title) > 80
        or amount <= 0
        or transaction_type not in ("income", "expense")
        or not category
        or not transaction_date
    ):
        return redirect(url_for("index"))

    for item in transactions:
        if item["id"] == transaction_id:
            item["title"] = title
            item["amount"] = amount
            item["type"] = transaction_type
            item["category"] = category
            item["date"] = transaction_date
            break

    save_transactions(transactions)
    return redirect(url_for("index"))


@app.route("/transactions/clear", methods=["POST"])
def clear_transactions():
    save_transactions([])
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)

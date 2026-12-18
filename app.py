import json
from pathlib import Path
from datetime import date

from flask import Flask, jsonify, redirect, render_template, request, url_for

app = Flask(__name__)

DATA_FILE = Path(__file__).parent / "data" / "transactions.json"


def load_transactions():
    """Read transactions from the JSON file."""
    if not DATA_FILE.exists():
        return []

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return []


def save_transactions(transactions):
    """Write transactions to the JSON file."""
    DATA_FILE.parent.mkdir(exist_ok=True)

    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(transactions, file, indent=4, ensure_ascii=False)


def get_summary(transactions):
    """Calculate income, expenses, and balance."""
    income = sum(
        item["amount"] for item in transactions
        if item["type"] == "income"
    )
    expenses = sum(
        item["amount"] for item in transactions
        if item["type"] == "expense"
    )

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
        ) + 1,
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

    transactions = [
        item for item in transactions
        if item["id"] != transaction_id
    ]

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

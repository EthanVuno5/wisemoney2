# WiseMoney2

A beginner-friendly money tracker built with Flask, HTML, CSS, and a small amount of JavaScript.

Python handles:
- Adding transactions
- Editing and deleting transactions
- Reading and writing SQLite database records (`data/transactions.db`)
- Calculating income, expenses, and balance
- Validating submitted form data

JavaScript is only used to show and populate the edit form.

## Requirements

- Python 3.9+
- pip

## Run with `uv` (recommended)

```bash
uv venv
uv pip install -r requirements.txt
uv run python app.py
```

## Run on macOS or Linux (with `pip`)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

On Windows:

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

## Where is the data?

Transactions are saved in:

```text
data/transactions.db
```

You can inspect it with a SQLite viewer (such as DB Browser for SQLite or VS Code's SQLite extension). Back it up if the data matters.

## Project structure

```text
wisemoney-python/
├── app.py
├── requirements.txt
├── data/
│   └── transactions.db
├── templates/
│   └── index.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── app.js
```

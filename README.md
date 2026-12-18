# WiseMoney — Python Edition

A beginner-friendly money tracker built with Flask, HTML, CSS, and a small amount of JavaScript.

Python handles:
- Adding transactions
- Editing and deleting transactions
- Reading and writing JSON data
- Calculating income, expenses, and balance
- Validating submitted form data

JavaScript is only used to show and populate the edit form.

## Requirements

- Python 3.9+
- pip

## Run on macOS or Linux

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
data/transactions.json
```

You can open this file in a text editor to inspect the stored records. Back it up if the data matters.

## Project structure

```text
wisemoney-python/
├── app.py
├── requirements.txt
├── data/
│   └── transactions.json
├── templates/
│   └── index.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── app.js
```

This is a local learning project. It is not designed for multiple users or simultaneous writes.

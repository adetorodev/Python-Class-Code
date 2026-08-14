# Receipt Generator (FastAPI) — How to Use

A web-based receipt generator with businesses, customers, receipts, PDF export
and analytics.

## Requirements

- Python 3.10+
- Internet not required (SQLite + local server)

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

> ⚠️ **Note:** `requirements.txt` in this project is saved in **UTF-16** encoding.
> If pip fails to read it, convert it first:
>
> ```bash
> # Linux/macOS
> iconv -f UTF-16 -t UTF-8 requirements.txt > requirements_utf8.txt
> pip install -r requirements_utf8.txt
> ```

Key libraries: `fastapi`, `uvicorn`, `jinja2`, `fpdf2`, `pydantic`

## 2. Run the Server

```bash
python run.py
```

or directly:

```bash
uvicorn app.main:app --reload --port 8000
```

Open your browser at:

```
http://127.0.0.1:8000
```

## 3. How to Use

1. **Register / Login** — create a user account
2. **Businesses** — add your business details (name, address, logo, etc.)
3. **Customers** — add the customers you bill
4. **Receipts** — create a receipt with line items (description, qty, price)
5. **Receipt PDF** — view / download each receipt as a PDF
6. **Analytics** — see totals and statistics over time

## 4. Tests

```bash
pytest tests/
```

## 5. Troubleshooting

| Problem                     | Fix                                                          |
| --------------------------- | ------------------------------------------------------------ |
| `pip install` fails on deps | Re-encode requirements.txt (see note above)                  |
| Port 8000 in use            | Change port: `python run.py` or use a different `--port`     |
| Logged out / can't login    | Check the SQLite DB created next to the app; re-register     |
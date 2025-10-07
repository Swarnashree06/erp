Simple ERP demo (Flask + SQLite)

Overview
- Login (default admin/admin)
- Dashboard with charts (sales vs expenses)
- Inventory (CRUD)
- Customers (CRUD)
- Expenses (CRUD)
- Billing / Invoices (create & view)

Quick start (PowerShell)

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 and login with username `admin` and password `admin`.

Notes
- Database is sqlite file `erp.db` created automatically.
- Change `app.config['SECRET_KEY']` in `app.py` for production.

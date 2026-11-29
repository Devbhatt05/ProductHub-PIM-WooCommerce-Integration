# ProductHub PIM — WooCommerce Integration

ProductHub is a small Product Information Management (PIM) application built with **FastAPI**, **SQLite**, **SQLAlchemy**, and a browser-based dashboard. It centralizes product details and inventory, then creates or updates products in WooCommerce through the WooCommerce REST API (`wc/v3`).

## Features

- Product catalogue with create, view, edit, and delete operations.
- Product search by name or SKU and filtering by category.
- Inventory quantity and low-stock overview.
- Dashboard summary cards for total, active, low-stock, and synchronized products.
- WooCommerce connection test using REST API credentials.
- Individual product synchronization and bulk synchronization.
- WooCommerce category matching/creation and product attribute transfer.
- Local demo mode when WooCommerce credentials are not configured.
- SQLite persistence for the local ProductHub catalogue.

## Technology stack

| Layer | Technology |
|---|---|
| Front end | HTML, CSS, JavaScript |
| Back end / REST API | Python, FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| Validation | Pydantic |
| Store integration | WooCommerce REST API (`wc/v3`) via HTTPX |

## Requirements

- Windows 10/11 (the included scripts are for Windows).
- Python 3.11–3.13 recommended.
- A WooCommerce store for live synchronization. The app can also run in demo mode without one.

## Run on Windows

1. Extract the ZIP to a folder you can easily find, for example `C:\ProductHub_PIM`.
2. Install Python 3.11, 3.12, or 3.13 if it is not already installed. During installation, enable **Add Python to PATH**.
3. Double-click `start_windows.bat`. The script creates a virtual environment, installs dependencies, creates `.env` from `.env.example` if needed, and starts the server.
4. Open the dashboard at <http://127.0.0.1:8000>.
5. Open the API documentation at <http://127.0.0.1:8000/docs>.

You can also run it manually in PowerShell from the project folder:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

If `.env` already exists, do not overwrite it with the `Copy-Item` command.

## Configure WooCommerce

1. In WordPress, open **WooCommerce → Settings → Advanced → REST API**.
2. Create a key with **Read/Write** permissions and assign it to an Administrator or Shop Manager account.
3. Open the project `.env` file in a text editor.
4. Set the store URL and add the Consumer Key and Consumer Secret. Keep those values private.

Example for the LocalWP store used during development:

```env
WOOCOMMERCE_STORE_URL=https://producthub-store.local
WOOCOMMERCE_CONSUMER_KEY=ck_put_your_key_here
WOOCOMMERCE_CONSUMER_SECRET=cs_put_your_secret_here
WOOCOMMERCE_API_VERSION=wc/v3
WOOCOMMERCE_SSL_VERIFY=false
```

**LocalWP SSL note:** LocalWP may use a self-signed local certificate. Python/HTTPX may reject it even when the LocalWP app says the certificate is trusted by Windows. For a local-only test store, `WOOCOMMERCE_SSL_VERIFY=false` allows the connection to proceed. This disables certificate verification and is **not safe for production**. For a real hosted store with a valid trusted HTTPS certificate, set `WOOCOMMERCE_SSL_VERIFY=true`.

After editing `.env`, stop the server with `Ctrl+C` and start it again so the settings reload.

## Seed demonstration products (optional)

A fresh database starts empty. To add two sample records, stop the server and run:

```powershell
.\.venv\Scripts\python.exe seed_demo.py
```

The seed script will not add duplicates if those SKUs already exist. You can also create products directly from the dashboard using **Add product**.

## How to demonstrate the project

1. Start the application and open the dashboard.
2. Add a product with a unique SKU, category, price, stock, and attributes.
3. Show that the product appears in the catalogue and dashboard counts update.
4. Click **Test WooCommerce** to check the REST API connection.
5. Click **Sync** on a product. ProductHub creates the matching WooCommerce category if needed, then creates the product or updates the already-linked WooCommerce product.
6. Open the WooCommerce WordPress admin product list to verify the synchronized product.
7. Edit the product in ProductHub and sync it again to demonstrate updating the WooCommerce record.

If you do not have valid WooCommerce credentials, the application still works locally in demo mode. A demo-mode save is not a live WooCommerce synchronization.

## Main API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Check that the API is running |
| GET | `/api/config` | Check whether WooCommerce is configured (secrets are never returned) |
| GET | `/api/products` | List/search/filter products |
| POST | `/api/products` | Create a product |
| GET | `/api/products/{id}` | Get one product |
| PUT | `/api/products/{id}` | Update a product |
| DELETE | `/api/products/{id}` | Delete a local product |
| GET | `/api/categories` | List local product categories |
| GET | `/api/summary` | Dashboard summary counts |
| POST | `/api/woocommerce/test-connection` | Test WooCommerce API authentication |
| POST | `/api/products/{id}/sync` | Synchronize one product |
| POST | `/api/sync-all` | Synchronize all local products |

Interactive API documentation is available at `/docs` while the server is running.

## Project structure

```text
ProductHub_PIM/
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── woocommerce.py
│   └── static/
│       └── index.html
├── docs/
│   ├── architecture.md
│   └── demo-script.md
├── tests/
│   ├── test_schemas.py
│   └── test_woocommerce.py
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
├── seed_demo.py
├── start_windows.bat
└── start_windows.ps1
```

## Security and submission notes

- The real `.env` file and API credentials are deliberately excluded from this submission package.
- Do not upload or send Consumer Keys or Consumer Secrets in screenshots, source code, or chat messages.
- The application is intended as a local hackathon/demo project. Do not expose the development server publicly without adding authentication, authorization, HTTPS, and production configuration.
- Local product records are stored in `producthub.db`, which is generated when the application first runs and is excluded from the source ZIP.
## Hack-AI-thon Video Presentations

### 1. Planning Presentation
[Watch Planning Video](https://drive.google.com/file/d/1sOIeDeREar6dorwJePEQrITmO-HEaydJ/view?usp=drivesdk)

### 2. Final Result Presentation
[Watch Result Video](https://drive.google.com/file/d/1KL0qO9e2Y5lKiLXvpLmvun-7jDZEXkvq/view?usp=drivesdk)

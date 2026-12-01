# Qoyma ERP

**Lecture** Tuesday, 17:00–20:00 · **Group 5** — ERP Module for grocery store · **Team 5**

**Project** ERP Module for grocery store (Qoyma ERP)

| Student ID | GitHub username | My contribution |
| --- | --- | --- |
| 24B031644 | [AizadaAmanova](https://github.com/AizadaAmanova) | Requirements, daily sales reports, Excel export, user guide and acceptance testing |
| 24B032134 | [KKanich](https://github.com/KKanich) | Database schema, backup and recovery, product catalog, stock adjustments and movement history |
| 24B031887 | [safarinn](https://github.com/safarinn) | POS interface, atomic receipt posting and barcode scanning |
| 24B031964 | [kalashov](https://github.com/kalashov) | Roles and permissions, staff accounts, environment configuration and Docker setup |
| 24B032017 | [Ad1let1](https://github.com/Ad1let1) | QA scenarios, browser and stress tests, backup recovery checks and defect tracking |

Qoyma helps a grocery store record sales, receive deliveries and reconcile stock on a local computer. Cashiers sell by barcode. Managers record what arrived or expired and review each day's sales. Admins manage staff access.

## How to run on a new computer

Install Git and Python 3.11 or newer. From a terminal:

```sh
git clone https://github.com/KKanich/qoyma-erp.git
cd qoyma-erp
```

| Step | Windows PowerShell | macOS or Linux |
| --- | --- | --- |
| Create a virtual environment | `py -3 -m venv .venv` | `python3 -m venv .venv` |
| Activate it | `.\.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` |
| Install packages | `python -m pip install -r requirements.txt` | `python -m pip install -r requirements.txt` |
| Create local settings (first install) | `Copy-Item .env.example .env` | `cp .env.example .env` |

Generate a key with `python -c "import secrets; print(secrets.token_urlsafe(50))"`. Paste it after `SECRET_KEY=` in your local `.env`. From the repository root:

```sh
python manage.py migrate
python manage.py seed_demo
python manage.py changepassword admin
python manage.py runserver
```

Open [the local app](http://127.0.0.1:8000/) and sign in as `admin` with the password you chose at the prompt. To demo the manager or cashier role, run `python manage.py changepassword manager` or `python manage.py changepassword cashier` first. On older installations, use these commands to replace all three previously published demo passwords. Reseeding preserves existing passwords, roles and stock balances.

## How to run with Docker

Clone the repository and create `.env` as above. If you only have Docker installed, generate the key with `docker run --rm python:3.11-slim python -c "import secrets; print(secrets.token_urlsafe(50))"`. Then run:

```sh
docker compose up --build -d
docker compose exec web python manage.py changepassword admin
```

Open [the local app](http://127.0.0.1:8000/) as `admin`. Compose runs migrations and loads the seed data at startup. It mounts the repository into the container, so the database and backups persist on the host. To stop it, run `docker compose down`.

## Demo components

| Component | Status | Where to see it |
| --- | --- | --- |
| Five or more functions | Works | Checkout, supplier receiving, catalog editing, expiry write-offs, inventory audit and daily sales export |
| Multi-language | Missing | The app has English screens and some Russian scanner labels. A language selector and translated workflows are pending. |
| Search | Works | Search Products by name or barcode. Admins can also search Staff by name or username. |
| Admin panel | Works | Open [Django Admin](http://127.0.0.1:8000/admin/) or the [Staff page](http://127.0.0.1:8000/users/) as an admin. |

## Repository layout

| Path | Contents |
| --- | --- |
| [src/store/](src/store/) | Django application, models, views, management commands, migrations and tests |
| [src/qoyma/](src/qoyma/) | Django settings, root routes and WSGI entry point |
| [seed/](seed/) | UTF-8 supplier and product data for the demo: 33 products, 8 categories and 2 suppliers |
| [docs/](docs/) and [qa/](qa/) | Design, acceptance criteria, user guides and browser tests |
| [.env.example](.env.example) | Local configuration template |
| [AI_USAGE.md](AI_USAGE.md) | AI-assisted tasks and how the team checked the results |

Run Django commands through `python manage.py` from the project root. For an external WSGI runner, add `src/` to the Python path and use `qoyma.wsgi:application`.

## Product catalog (ORM)

Managers and Admins can open `/products/` from the POS **Products** link to search,
create, edit and safely delete products through Django ORM views. Stock stays
under receipt, sale and physical-count workflows. See [the ORM demo guide](docs/orm_catalog.md) for
presentation steps, implementation details and tests.

## Staff accounts (Admin)

Admins open `/users/` from the POS **Staff** link to run the team without
touching Django permission checkboxes:

- create an account and give it a role;
- change someone's role, name or login;
- set a new password when a person forgets theirs;
- disable and re-enable an account.

The **role is the only thing an admin sets**. `src/store/services/roles.py` turns it
into Django permissions and the admin-panel flag, so a new Manager can use the
admin panel and the phone scanner right away. The same rule runs when a role is
changed in the Django admin, which is why **Staff status** and **User
permissions** are read-only there.

| Role | Can do |
|------|--------|
| Cashier | Sell at the POS, read the help page |
| Manager | Also catalog, stock receipts, adjustments, audit, reports, phone scanner, admin panel |
| Admin | Also staff accounts at `/users/` |

Accounts are never deleted: sales, receipts and adjustments keep the name of the
person who made them (`on_delete=RESTRICT`). Disable the account instead. An
admin cannot change their own role or disable their own account, so the store
cannot be left without an administrator.

## Inventory adjustments and audit

Managers and Admins can open **Products → Adjust stock** and choose how to enter a correction.

- **Physical count** sets the balance to the total counted on the shelf and in storage.
- **Expired stock** and **Damaged stock** open a write-off with the reason filled in. With 20 cartons on hand and two damaged, choose **Damaged stock** and enter 2 to leave 18.
- **Remove stock** lets you enter a different reason for a write-off.
- **Add stock** records extra units found during a count. Use **Receive stock** for supplier deliveries.

Review the change and resulting balance, select or type a reason, then post.
Posting saves the balance and audit entry together. If stock moved while the
form was open, open a fresh count and check it again. Corrections use a new
entry so the original reason and balance remain visible.

Open **Products → Inventory audit → Download Excel** to review all recorded
sales, receipts and adjustments, including the user, time, product, source or
reason, and before/change/after quantities. The ledger starts with the first
posting after migration `0004_stock_movement`. Existing stock is the opening
balance. The ledger covers application posting workflows. Direct database
maintenance is outside its scope.

The [presentation workbook](outputs/01a20d0a-1c8c-7583-9cab-dcba88182c4a/inventory-audit-demo.xlsx)
reconciles a separate demo database. Five cartons received, three sold and one
damaged take an opening count of 20 to a closing count of 21.

## Configuration (.env)

`SECRET_KEY` and `DEBUG` are read from environment variables, so they are not
stored in the repository. `python-dotenv` loads them from the `.env` file in the
project root; `.env` is listed in `.gitignore` and never committed, `.env.example`
is the template.

| Variable | Required | Meaning |
|----------|----------|---------|
| `SECRET_KEY` | yes | Django cryptographic key, unique per installation. The server refuses to start without it. |
| `DEBUG` | no (default `False`) | `True` (or `1`) only for local development. Keep `False` anywhere else. |

Variables can also be exported in the shell instead of `.env` — a real environment
variable takes priority over the file.

## Database backup and recovery

The database developer/steward maintains verified, full SQLite snapshots. Run:

```bash
python manage.py backup_db
python manage.py restore_db backup/<backup-filename>.sqlite3 --target backup/recovery-drill.sqlite3
python manage.py test store -v 2
```

Backups default to `backup/`; use `--output-dir` for another local directory.
Each backup has a unique UTC filename and passes SQLite integrity and foreign-key
checks. Recovery writes a new file and refuses to overwrite the live database.
Database files are ignored by Git.

See [backup operations and recovery runbook](backup/README.md) for scheduling,
retention, off-device storage, and the offline recovery procedure. Scheduling and
off-device copying are proposed operational steps, not automatically enabled.

## Automated tests

See the [QA guide](qa/README.md) for user stories, isolated unit tests, real
Chromium end-to-end tests, backup test provenance, execution results and open
defects. Browser tests require `requirements-test.txt` and the Chromium install
documented there; `python manage.py test store -v 2` runs the non-browser suite.

The testing lead owns the backup test suite and formal verification report.
The seven automated backup tests are in `src/store/tests/test_backup.py`; run them with
`python manage.py test store.tests.test_backup -v 2`. They use temporary databases.
See the backup runbook for the recovery drill and covered acceptance scenarios.

| ID | What is checked | Source |
|----|-----------------|--------|
| V-01 | Valid product is saved | Task 7 Data Dictionary |
| V-02 | Empty quantity is rejected | Task 7, Record 1 (Completeness) |
| V-03 | Negative price is rejected | Task 7, Record 2 (Validity) |
| V-04 | Duplicate barcode is rejected | Task 7, Records 3–4 (Uniqueness) |
| V-05 | Negative stock / non-13-digit barcode rejected | Task 7, Record 5 |
| AC-01 | Sale deducts stock, saves cashier, payment method and price snapshot | Main process |
| AC-02 | Selling more than in stock is refused, whole sale rolled back | Atomic transaction |
| AC-03 | Cashier gets 403 on alerts; Manager sees low-stock alert | RBAC |
| AC-04 | Anonymous user is redirected to login | Security |

## Stock receipt demo

Open `/admin/store/stockreceipt/add/`, select a supplier and receiving user,
then enter products, positive quantities and purchase prices. Click **Save**.
The admin saves the header and all lines and calls `StockReceipt.post()` inside
one database transaction. Stock increments use database `F()` expressions;
the calculated total and `posted` marker commit with the stock updates.
An error rolls back the entire receipt. Repeating `post()` does not add stock again.
Posted receipts are read-only in the admin and cannot be deleted there.

For scripts/imports, create the header and lines inside `transaction.atomic()`,
then call `receipt.post()` before leaving the transaction. A plain header `save()`
does not post anything because its inline items do not exist yet. Bulk ORM writes
and direct SQL bypass the admin workflow and must not edit posted documents.
The merge migration joins both receipt migration histories. It marks existing
receipts as posted without changing stock, preventing previously applied API
receipts from being applied twice. Historical receipts have no reliable posting
marker: reconcile any older, unprocessed admin receipts manually instead of
reposting them. New API/form receipts also set the marker in their stock-update
transaction. Back up the database before running `python manage.py migrate`.

Demo verified on 2026-11-10: receipt #1, Milk 2.5% 1L, 5 units at 400.00;
stock changed from 18.00 to 23.00, receipt total 2000.00.

Receipt tests cover admin saving, fractional quantities, totals, repeat posting,
read-only posted documents, invalid/empty receipts, cumulative receipts and rollback
after a stock update. Both API/form and admin receipt suites are preserved.
Run `python manage.py test store`; the separate browser suite is documented in
the QA guide.

### Barcode scanner for receipts

The admin receipt form includes a barcode field. Use a keyboard-mode USB/Bluetooth
scanner configured to send Enter after an EAN-13 barcode, or type a barcode and
press Enter. A known product is added with quantity 1; scanning it again adds 1.
Additional rows are created automatically. Enter purchase prices manually, then
click Save to post the complete receipt atomically. Scanning never updates stock.
Unknown codes and invalid input show a message without adding a line. The product
catalog is loaded when the form opens; newly created products become scannable
on a newly opened receipt form. The scanner field is hidden on posted receipts.


## Daily Sales Report

Owner: Aizada Amanova (Systems Analysis & Requirements Lead)

The manager sees how the store performed today and can download the sales as CSV.

| URL | What it shows | Who can open |
|-----|---------------|--------------|
| `/report/` | Total sales, receipts, average receipt, split by payment method, top 5 products, low stock | Manager, Admin |
| `/report/csv/` | Today's sales as `sales_YYYY-MM-DD.csv` (one row per sold item) | Manager, Admin |
| Admin panel → **Reports** | Links to the report and CSV | Admin, staff |

Cashier gets **403 Forbidden** on both pages.

**Acceptance criteria:** `docs/daily_sales_report_criteria.md` (AC-D1…AC-D12)

**Code:**
- `src/store/reporting/sales.py` — `daily_sales_summary()` calculations
- `src/store/views/reports.py` — `report_page`, `report_csv`
- `src/store/templates/store/report.html`, `src/store/templates/store/admin_index.html`

**Tests:**
```bash
python manage.py test store.tests.test_daily_report store.tests.test_report_page store.tests.test_report_csv store.tests.test_admin_report_link -v 2
```


## Documentation

- [User guide](docs/user_guide.md) — how cashier and manager use the system
- [UAT scenario and results](docs/uat_scenario.md) — 17-step acceptance test
- [UAT defects](docs/uat_defects.md) — defects found and their status

## Phone camera → receipt form on Mac

This feature is on the **admin StockReceipt form**, not the single-item `/receive/` page.
Install dependencies (`venv/bin/pip install -r requirements.txt`) and run
`venv/bin/python manage.py migrate` before starting the server.

For existing demo catalogs, migration `0006_correct_demo_barcodes` updates the
EAN-13 check digits in place. Product IDs, quantities and historical audit
entries are preserved. If both barcode versions already exist, reconcile those
two product records using their stock counts and histories.

1. Open `/admin/store/stockreceipt/add/` on Mac and click **Подключить телефон**.
2. Scan the pairing QR with the phone's normal camera. Open the link in Safari/Chrome
   and sign in as the **same staff user** with receipt and receipt-item add permissions.
3. Tap **Включить камеру** once and grant camera access (later visits start the camera
   automatically). Point at EAN-13 barcodes one after another — no buttons, no Enter.
4. On **Добавлено на Mac** the phone plays a "done" sound (a low tone on rejection) and the
   line appears in the Mac form (or its quantity increases by one). Scanning continues
   automatically. A barcode kept in view is counted once; to add another unit of the same
   product, move the camera away for ~1.5 s and back. A different product counts at once.
5. Enter purchase prices on Mac and save the receipt as usual. Scans only change
   the unsaved form. Existing atomic posting still handles inventory updates.

### HTTPS is required on the phone

`http://127.0.0.1:8002` works only on Mac. A phone camera requires a trusted HTTPS
origin; plain LAN HTTP and untrusted self-signed certificates are not sufficient.
Use an existing HTTPS reverse proxy / deployed site, or configure a locally trusted
certificate on both devices. For an existing HTTPS endpoint set in `.env`:

```dotenv
ALLOWED_HOSTS=127.0.0.1,localhost,erp.example.com
SCANNER_PUBLIC_BASE_URL=https://erp.example.com
CSRF_TRUSTED_ORIGINS=https://erp.example.com
```

Replace the example hostname with the real endpoint, proxy it to the Django server,
serve `/static/` normally, and restart Django. The public base URL must point to
**this same application and database**, without a path prefix. Keep Mac and phone
on the same HTTPS origin where possible. Configure forwarded-protocol trust only
for a trusted reverse proxy that strips client-supplied forwarded headers.
No tunnel or public exposure is enabled automatically by this change.

### Reliability and access

Each open form gets a random session UUID valid for 30 minutes. All endpoints require
login, ownership and receipt permissions; write requests require CSRF. The phone
link alone does not grant access. Mac polls the queue once per second and acknowledges
whether the scan was added or rejected. Retries retain the same request UUID; a unique
DB constraint prevents duplicate events, and Mac caches already handled events until
the pairing closes. Repeated deliberate scans get new UUIDs and add one each.

Keep the Mac tab open and active. After 20 seconds without its heartbeat, new scans
are refused until Mac reconnects. Navigating away, saving the form, or clicking
**Отключить телефон** closes the pairing; expired sessions are rejected server-side.
Reloading the page does not restore unsaved receipt rows: reconnect the phone and
check the form before continuing. Unknown codes do not create products automatically.
The catalog is loaded when the Mac form opens; newly created products require a new form.
Camera frames stay on the phone; only the barcode and request UUID go to the server.

ZXing Browser 0.1.5 is vendored under `src/store/static/store/vendor/` with its license,
so camera decoding does not depend on a runtime CDN request. QR generation uses
`qrcode==8.2`. The manual code field on the phone page is a fallback and permits
relay testing without camera hardware. It does not substitute for a real-device
camera test on iOS/Android over HTTPS.

Tests: `venv/bin/python manage.py test store.tests.test_phone_scanner`.

### Local Wi-Fi camera demo (no public hosting)

The repository includes `setup_scanner_tls` and `runscanner_tls` for local development.
They generate certificates under the ignored `.scanner-tls/` folder. They do **not**
install a CA into system trust. Only distribute `.scanner-tls/public/qoyma-local-ca.cer`;
never distribute `ca.key` or `server.key`.

1. Find the Mac Wi-Fi IPv4 address (`ifconfig en0`) and replace `<LAN-IP>` below.
2. Generate a 30-day server certificate: `venv/bin/python manage.py setup_scanner_tls --host <LAN-IP>`.
3. Set `.env`: `ALLOWED_HOSTS=127.0.0.1,localhost,<LAN-IP>`,
   `SCANNER_PUBLIC_BASE_URL=https://<LAN-IP>:8443`,
   `CSRF_TRUSTED_ORIGINS=https://<LAN-IP>:8443`.
4. Start HTTPS: `venv/bin/python manage.py runscanner_tls <LAN-IP>:8443 --noreload`.
5. In another terminal start the Mac-only UI:
   `venv/bin/python manage.py runserver 127.0.0.1:8004 --noreload`.
6. Transfer the **public** CA to your phone (AirDrop is fine), or temporarily serve
   only that folder: `venv/bin/python -m http.server 8765 --bind <LAN-IP> --directory .scanner-tls/public`.
   Download `http://<LAN-IP>:8765/qoyma-local-ca.cer` on the phone.
7. Install and trust the CA on your own phone. On iPhone install the downloaded
   profile in Settings → General → VPN & Device Management, then enable it under
   General → About → Certificate Trust Settings. On Android use Security →
   Encryption & credentials → Install a certificate → CA certificate (labels vary).
   This explicitly trusts certificates signed by this local CA; remove the profile
   after the demo if no longer needed. Do not bypass browser certificate warnings.
8. Both devices must share a Wi-Fi network allowing peer-to-peer connections. Open
   `http://127.0.0.1:8004/admin/store/stockreceipt/add/` on Mac, click Connect Phone,
   scan its QR on the phone, sign in with the same user and allow the camera.

If the Mac IP changes, regenerate the server certificate with the new IP, update
`.env`, and restart both servers. The CA remains the same. Stop the certificate
HTTP server after transferring the CA. The development HTTPS command is not a
production deployment server. Camera permission and certificate trust on the physical
phone must be completed by its owner.

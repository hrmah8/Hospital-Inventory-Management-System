# Architecture - Hospital Inventory Management System

> **Living document.** Reflects the current `main` branch implementation.  
> **Last updated:** 12/10/2026
> **Team:** 3 
> **Members:** HDung Rmah, Paul Spatafore, Omar El Korchi and Jacqueline Gitari

---

## System Overview

The application is a Django monolith for hospital inventory management. It uses server-rendered HTML templates, Django ORM, SQLite, Django authentication, permission groups, and django-allauth MFA.

```text
Browser
  | HTTP
  v
Django URL Configuration
  |
  v
Authentication / MFA Middleware
  |
  v
App URLs -> Django Views
  |
  v
Forms / Query Helpers / Services
  |
  v
Django ORM
  |
  v
SQLite
```

## Django Application Layout

| Application | Responsibility |
|-------------|----------------|
| `myproject` | Django settings, root URL routing, WSGI/ASGI configuration |
| `accounts` | Authentication, user profiles, role setup, MFA enforcement |
| `inventory` | Categories, inventory items, quantity updates, audit logs |
| `alerts` | Low-stock and out-of-stock alert records and synchronization |
| `reports` | Inventory reports, low-stock reports, and CSV exports |
| `templates` | Shared base template |

## Request Flow

```text
HTTP Request
  |
  v
myproject/urls.py
  |
  v
Application urlpatterns
  |
  v
@login_required / permission_required
  |
  v
Django view
  |
  v
Django form and query validation
  |
  v
Inventory/report service or Django ORM
  |
  v
SQLite database
  |
  v
Django template response or redirect
```

### Route Groups

| URL | Application | Purpose |
|-----|-------------|---------|
| `/accounts/login/` | `accounts` | Login |
| `/accounts/logout/` | `accounts` | Logout |
| `/admin/` | Django admin | Administrative management |
| `/inventory/` | `inventory` | Inventory dashboard |
| `/inventory/list/` | `inventory` | Filtered, paginated inventory list |
| `/inventory/add/` | `inventory` | Add inventory item |
| `/inventory/edit/<pk>/` | `inventory` | Edit inventory item |
| `/inventory/delete/<pk>/` | `inventory` | Delete inventory item |
| `/inventory/<pk>/quantity/` | `inventory` | Restock or remove quantity |
| `/inventory/alerts/` | `inventory` | Stock alerts |
| `/reports/current-inventory/` | `reports` | Current inventory report |
| `/reports/current-inventory/export/` | `reports` | CSV export |
| `/reports/low-stock/` | `reports` | Low-stock report |
| `/reports/low-stock/export/` | `reports` | Low-stock CSV export |

---

## Data Model

```text
User
  |-- one-to-one --> UserProfile
  |-- one-to-many -> InventoryLog
  `-- one-to-many -> InventoryReports

Category
  `-- one-to-many -> InventoryItem

InventoryItem
  |-- many-to-one -> Category
  |-- one-to-many -> InventoryLog
  `-- one-to-many -> Alert
```

### Core Models

| Model | Purpose |
|-------|---------|
| `UserProfile` | Adds an application role and phone number to Django's `User` |
| `Category` | Named inventory grouping |
| `InventoryItem` | Item name, category, quantity, threshold, location, and update time |
| `InventoryLog` | Audit record for quantity changes |
| `Alert` | Low-stock or out-of-stock alert tied to an inventory item |
| `InventoryReports` | Saved report metadata and JSON summary data |

`InventoryItem` exposes derived stock properties:

- `quantity == 0` -> Out of Stock
- `0 < quantity <= threshold` -> Low Stock
- `quantity > threshold` -> In Stock

---

## Quantity and Alert Architecture

Quantity changes are implemented through `inventory.services.apply_quantity_change()`.

```text
QuantityUpdateForm
  |
  v
signed change
  |
  v
apply_quantity_change()
  |
  v
transaction.atomic()
  |
  v
select_for_update()
  |
  v
guarded quantity update
  |
  v
InventoryLog creation
  |
  v
stock-status comparison
  |
  v
conditional Alert creation
```

The operation is atomic and rejects:

- Zero quantity changes
- Usage that would make quantity negative
- Invalid form values
- Unsafe redirect targets

For each update, the service:

1. Locks the item row.
2. Calculates the previous stock status.
3. Applies a guarded database update.
4. Writes an `InventoryLog` record.
5. Creates an alert only when the status worsens and is no longer in stock.

The `alerts` application also provides `sync_low_stock_alerts()` and a `detect_low_stock` management command as a repeatable repair mechanism.

---

## Query and Report Architecture

Stock classification rules are centralized in `inventory/queries.py`:

| Query | Rule |
|-------|------|
| `out_of_stock_items()` | `quantity == 0` |
| `low_stock_items()` | `0 < quantity <= low_stock_threshold` |
| `items_needing_restock()` | `quantity <= low_stock_threshold` |

`reports/services.py` builds report data independently of template and CSV concerns:

| Service | Output |
|---------|--------|
| `stock_summary()` | Total items, units, low-stock count, and out-of-stock count |
| `current_inventory_report()` | Item rows, category totals, and report summary |
| `low_stock_report()` | Shortage rows ordered by largest shortage |
| `recent_movements()` | Recent inventory audit records |

Views apply filters, render HTML, or export CSV.

---

## Authentication and Authorization

### Authentication

Django's built-in authentication model is used together with django-allauth.

```text
Browser
  |
  v
LoginView or allauth
  |
  v
django.contrib.auth AuthenticationMiddleware
  |
  v
Login / permission decorators
  |
  v
Protected inventory or report view
```

### Roles

`setup_rbac` creates three Django groups:

| Role | Permissions |
|------|-------------|
| Administrator | View, add, change, delete, and configure inventory thresholds |
| Technician | View and change inventory |
| Nurse | View inventory |

The inventory permission set is attached to `InventoryItem`:

- `view_inventoryitem`
- `add_inventoryitem`
- `change_inventoryitem`
- `delete_inventoryitem`
- `configure_inventory_threshold`

### MFA Enforcement

`AdminMFAMiddleware` requires users in the `Admin` group to:

1. Enroll in MFA.
2. Complete an MFA authentication record.
3. Re-authenticate before accessing protected routes.

MFA setup and logout paths are explicitly allowed while setup is pending.

---

## Presentation Architecture

- Django templates are discovered through app template directories.
- `inventory` and `reports` render server-side HTML.
- `templates/base.html` provides a shared project template.
- Inventory templates contain inline CSS.
- Current report and low-stock report views support CSV downloads.
- CSV exports sanitize formula-like values beginning with `=`, `+`, `-`, or `@`.

---

## Persistence Configuration

`myproject/settings.py` configures SQLite:

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}
```

Django migrations are maintained independently by `accounts`, `inventory`, `alerts`, and `reports`.

---

## Test Architecture

Tests use Django's `TestCase` and test database facilities.

| Test Area | Coverage |
|-----------|----------|
| `inventory/tests.py` | Filtering, quantity updates, audit logs, alerts, and view permissions |
| `reports/tests.py` | Low-stock accuracy and report synchronization |
| `reports/test_current_inventory.py` | Current inventory totals, filters, updates, and CSV export |
| `reports/test_low_stock_report.py` | Low-stock boundaries, filters, exports, and login requirements |
| `accounts/tests.py` | Authentication and account behavior |
| `alerts/tests.py` | Alert behavior |

No dedicated CI workflow is currently stored in `.github/workflows/`.

---

## Configuration and Operations

### Development Entry Point

```bash
python manage.py migrate
python manage.py setup_rbac
python manage.py detect_low_stock
python manage.py runserver
```

### Database Commands

```bash
python manage.py makemigrations
python manage.py migrate
```

### Django Admin

Admin is enabled at `/admin/`.

---

## Known Architectural Gaps

| Area | Current State |
|------|---------------|
| Dependency declaration | `django-allauth` and MFA packages are configured but are not declared in `requirements.txt` |
| Stock alert helper | `inventory/alerts.py` references `threshold` instead of `low_stock_threshold` and calls `select_related` incorrectly |
| Duplicate RBAC code | `accounts/setup_brac.py` contains malformed permissions code; `setup_rbac.py` is the usable command |
| Secret handling | Django's development `SECRET_KEY` is committed in settings |
| Host policy | `ALLOWED_HOSTS` is empty for its development configuration |
| Database fixture | Only `db.sqlite3.before_mfa_test` is present, while settings expect `db.sqlite3` |
| API layer | The system exposes HTML and CSV only; no REST API is implemented |
| CI/CD | No repository workflow is currently present |
| Test isolation | Some tests contain minimal setup or print debug output |
| Template consistency | Login templates and route names use mixed naming and direct template paths |
| Static assets | Bootstrap/CDN references are present but static asset structure is incomplete |

---

## Architectural Boundaries

The implemented boundaries are:

- **Routing:** `myproject/urls.py` and app URL modules
- **Authorization:** Django decorators and custom MFA middleware
- **Presentation:** Django templates and CSV `HttpResponse`
- **Business logic:** Inventory and report service modules
- **Data access:** Django ORM query helpers and services
- **Persistence:** SQLite through Django migrations and models
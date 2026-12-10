# Requirements - Hospital Inventory Management System

> **Living document.** Reflects the current `main` branch implementation.  
> **Last updated:** 12/10/2026
> **Team:** 3 
> **Members:** HDung Rmah, Paul Spatafore, Omar El Korchi and Jacqueline Gitari

----

# Requirements

## Purpose
The Hospital Inventory Management System helps hospital staff track medical supplies, record stock changes, receive low-stock warnings, and produce reports.

## Functional Requirements
- FR-1: Users must sign in with a username and password.
- FR-2: Users may enroll an authenticator app; once enrolled, login requires a 6-digit code (recovery codes are the backup).
- FR-3: The system will display a dashboard with total, low-stock, and out-of-stock counts and a search box.
- FR-4: The system will list inventory with search, category, location, status filters, paging, and sorting.
- FR-5: Authorized users will add, edit and delete inventory items.
- FR-6: Authorized users shall record restocks and usage; every change is logged with user, amount, and time.
- FR-7: The system will prevent quantities from going below zero.
- FR-8: The system will create an alert when an item's status downgrades to Low Stock or Out of Stock.
- FR-9: The system will provide Low-Stock and Current Inventory reports with a CSV export.
- FR-10: Access to features will depend on user permissions (view, add, change, delete).

## Non-Functional Requiements
- NFR-1 Security: MFA available; permission checks on all pages; CSRF protection on forms.
- NFR-2 Usability: Simple, uncluttered interface with minimal clicks (based on clinician feedback).
- NFR-3 Auditability: All quantity changes are recorded in an inventory log.
- NFR-4 Portability: runs locally with Python and SQLite.

## User Roles
- Staff (view): See inventory alerts, reports.
- Staff (change): Update quantities.
- Manager (add/delete): Manage items.
- Administrator: Manage users and permissions via the admin site.
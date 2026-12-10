# Test Cases - Hospital Inventory Management System

> **Living document.** Reflects the current `main` branch implementation.  
> **Last updated:** 12/10/2026
> **Team:** 3 
> **Members:** HDung Rmah, Paul Spatafore, Omar El Korchi and Jacqueline Gitari
# Test Cases

## 1. Test Approach
- **Automated:** Django 'TestCase' suite, 42 tests, run with 'python manage.py test'
-**Manual:** end-to-end checks in teh browser (login, MFA, quantity updates, alerts, reports).
- **Result:** All 42 automated tests pass (See screenshot in docs/images)

## 2. Automated Test Cases

### 2.1 Inventory List Filters ('inventory/tests.py', InventoryFilterTests)
| ID | Test | Verifies | Expected Result |
|----|------|----------|-----------------|
| AT-01 | test_search | Search "glove" | Only gloves returned |
| AT-02 | test_status_low | Status filter = low | Only Gloves(Qty 3,threshold 5) |
| AT-03 | test_status_out | Status filter = out | Only IV bags (qty 0) |
| AT-04 | test_location | Location filter "Storage A" | Gloves and IV bags |

### 2.2 Quantity Updates ('inventory/tests.py', QuantityUpdateTests)
| ID | Test | Verifies | Expected Result |
|----|------|----------|-----------------|
| AT-05 | test_restock_updates_quantity_and_writes_log | Restock +5 on qty 10 | Quantity 15; one log entry (change 5) | 
| AT-06 | test_cannot_go_below_zero | Usage of 11 on qty 10 | Validation error; qty stays 10; no log entry |
| AT-07 | test_zero_change_is_Rejected | Change of 0 | Validation error | 
| AT-08 | test_low_stock_alert_is_created_only_once | Two updates while low | Exactly one alert |
| AT-09 | test_report_reflects_update | Usage to zero | Out-of-stock +1; total units - 10 |
| AT-10 | test_view_updates_quantity | POST usage of 3 | Quantity becomes 3 |
| AT-11 | test_view_rejects_invalid_amount | POST amount 0 | Quantity unchanged | 
| AT-12 | test_view_rejects_get | GET on update URL | HTTP 405 |

### 2.3 Low-Stock Accuracy and alert sync ('reports/tests.py', LowStockAccuracyTests)
| ID | Test | Verifies | Expected Result |
|----|------|----------|-----------------|
| AT-13 | test_low_stock_boundaries | items at and above threshold | Correctly classified as low or not | 
| AT-14 | test_out_of_stock | Quantity 0 items | Listed as out of stock | 
| AT-15 | test_needing_restock_is_low_plus_out | Restock list | Low items plus out-of-stock items |  
| AT-16 | test_orm_rule_matches_python_rule_for_every_item | Database query vs. Python status rule | Both agree for every item | 
| AT-17 | test_report_rows_are_ordered_and_labelled | Report rows | Correct order and status labels | 
| AT-18 | test_summary_counts | Summary totals | Counts match the data | 
| AT-19 | test_sync_creates_alerts_once | Alert sync runs repeatedly | One alert per item, no duplicates | 
| AT-20 | test_sync_ignores_healthy_items | Alert sync | No alerts for in-stock items |  
| AT-21 | test_report_page_requires_login | Anonymous visit to report | Redirected to login | 
| AT-22 | test_report_page_lists_only_items_needing_restock | Low-stock report page | Only low and out-of-stock items shown | 

### 2.4 Current Inventory Report ('reports/test_current_inventory.py')
| ID | Test | Verifies | Expected Result |
|----|------|----------|-----------------|
| AT-23 | test_lists_all_items_sorted_by_category_then_name | Report ordering | All items, sorted by category then name |
| AT-24 | test_summary_totals | Summary totals | Totals match the data |
| AT-25 | test_totals_per_category | Per-category totals | Correct subtotal for each category |
| AT-26 | test_filter_by_category | Category filter | Only that category's Items |
| AT-27 | test_filter_by_location | Location filter | Only that location's items |
| AT-28 | test_report_updates_after_a_quantity_change | Report after an update | New quantity appears |
| AT-29 | test_page_requires_login | Anonymous visit | Redirected to login |
| AT-30 | test_page_shows_items | Report page | Items displayed | 
| AT-31 | test_csv_export_respects_filter | CSV export with filter | CSV contains only filtered items |

### 2.5 Low-Stock Report ('reports/test_low_stock_report.py')
| ID | Test | Verifies | Expected Result |
|----|------|----------|-----------------|
| AT-32 | test_default_lists_low_and_out_of_stock | Default view | Out-of-stock and low items listed |
| AT-33 | test_status_low_only | Status = low  | Only low items |
| AT-34 | test_status_out_only | Status = out  | Only out-of-stock items | 
| AT-35 | test_category_filter | Category filter | Only that category |
| AT-36 | test_location_filter | Location filter | Only that location | 
| AT-37 | test_combined_filters |Category + location + status | Only items matching all three | 
| AT-38 | test_report_updates_after_a_restock | Report after restock | Restocked item drops off the list |
| AT-39 | test_page_applies_filters | Report page with filters | Page shows filtered results |
| AT-40 | test_invalid_filter_shows_notice | Invalid status value | Notice shown instead of a crash | 
| AT-41 | test_csv_export_matches_filter | CSV export with filter | CSV matches the on-screen filter | 
| AT-42 | test_export_requires_login | Anonymous export request | Redirected to login | 


## Manual Test Cases
| ID | Feature | Steps | Expected Result | Status|
|----|---------|-------|-----------------|-------|
| MT-01 | Login | Enter username and password | Autnenticator promopt (if enrolled), then dashboard | Pass |
| MT-02 | MFA enrollment | Open /accounts/2fa/, scan QR, enter code | Authenticator activated; recovery codes shown | Pass |
| MT-03 | MFA login | Log out, log in with password and code | Access granted | Pass |
| MT-04 | Admin MFA | Log out, open /admin/ | Password, then code prompt, then admin | Pass |
| MT-05 | Dashboard | Open dashboard | Total, low, and out-of-stock counts shown | Pass |
| MT-06 | Restock | Restock 10 on bandages (quantity 3) | "quantity is now 13"; status In STock | Pass |
| MT-07 | Usage creates alert | Use 47 on Gauze (qty 50) | Qty 3, Low Stock, row highlighted | Pass | 
| MT-08 | Stock alerts page | Open /inventory/alerts/ | Low and out-of-stock items listed | Pass | 
| MT-09 | Over-removal | Use more than stock | Red error; quantity unchanged | Pass | 
| MT-10 | Reports and CSV| Open both reports, export CSV | Pages load; CSV matches filters | Pass | 
| MT-11 | Permissions | Log in without change permission, try update | 403 Forbidden | Pass | 

## 4. Known Issues
- Alerts cannot yet be marked resolved from the UI.
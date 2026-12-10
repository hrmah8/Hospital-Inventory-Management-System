# Entity Relationship Diagram
```mermaid

erDiagram
    CATEGORY ||--o{ INVENTORY_ITEM : "groups"
    INVENTORY_ITEM ||--o{ INVENTORY_LOG : "has history"
    INVENTORY_ITEM ||--o{ ALERT : "triggers"
    USER ||--o{ INVENTORY_LOG : "performs"

    CATEGORY {
        int id PK
        string name UK
    }
    INVENTORY_ITEM {
        int id PK
        string name
        int category_id FK "nullable"
        int quantity
        int low_stock_threshold
        string location
        datetime updated_at
    }
    INVENTORY_LOG {
        int id PK
        int item_id FK
        int user_id FK
        string action
        int quantity_changed
        datetime timestamp
    }
    ALERT {
        int id PK
        int item_id FK
        string alert_type
        text message
        string status
        datetime created_at
        datetime resolved_at "nullable"
    }
    USER {
        int id PK
        string username
    }
```
## Relationships
- One category has many items. An item has at most one category (set to null if the category is deleted).
- One item has many log entries and many alerts. Deleting an item deletes both.
- One user performs many log entries.

## Notes
- Location is a text field on the item, not a separate table
- Stock status (In stock, low stock, out of stock) is calculated from `quantity` and `low_stock_threshold`, not stored.
- Alert type values: "Low Stock" and "Out of Stock". Alert status values: "active and "resolved".
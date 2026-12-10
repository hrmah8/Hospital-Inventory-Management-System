from django.db.models import F
from .models import InventoryItem

def get_stock_alerts():
    return (
        InventoryItem.objects
        .select_related("category")
        .filter(quantity__lte=F("low_stock_threshold"))
        .order_by("quantity","name")
    )
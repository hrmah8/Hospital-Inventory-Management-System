from django.db import models
from django.conf import settings


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    
    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name

class InventoryItem(models.Model):
    name = models.CharField(max_length=150)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="items",
    )
    quantity = models.PositiveIntegerField(default=0)
    low_stock_threshold = models.PositiveIntegerField(default=5)
    location = models.CharField(max_length=150, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def is_out_of_stock(self):
        return self.quantity == 0
    
    @property
    def is_low_stock(self):
        return self.quantity <= self.low_stock_threshold
      
    @property
    def stock_status(self):
        if self.quantity == 0:
            return "Out of Stock"
        elif self.quantity <= self.low_stock_threshold:
            return "Low Stock"
        return "In Stock"
    
    class Meta: permissions = [
        (
            "configure_inventory_threshold",
            "Can configure inventory low-stock thresholds",
        ),
    ]

    def __str__(self):
        return self.name
      
class InventoryLog(models.Model):
    ACTION_CHOICES = [
        ('add', 'Add'),
        ('remove', 'Remove'),
        ('adjust', 'Adjust'),
        ('transfer', 'Transfer'),
        ('other', 'Other')
    ]

    item = models.ForeignKey(InventoryItem, on_delete=models.CASCADE, related_name='logs')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='inventory_logs')
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    quantity_changed = models.IntegerField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.timestamp}: {self.user} {self.action} {self.quantity_changed} {self.item}"      

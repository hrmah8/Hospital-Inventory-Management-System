from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .alerts import get_stock_alerts
from .forms import InventoryFilterForm, InventoryItemForm, QuantityUpdateForm
from .models import Category, InventoryItem
from .services import apply_quantity_change

# Create your views here.
@login_required
@permission_required("inventory.add_inventoryitem", raise_exception=True)
def inventory_add(request):
    if request.method == "POST":
        form = InventoryItemForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Inventory item added successfully.")
            return redirect("inventory:list")
    else:
        form = InventoryItemForm()

    return render(request, "inventory/inventory_form.html", {
        "form": form,
        "title": "Add Inventory Item"
    })
    
@login_required
@permission_required("inventory.change_inventoryitem", raise_exception=True)
def inventory_edit(request, pk):
    item = get_object_or_404(InventoryItem, pk=pk)

    if request.method == "POST":
        form = InventoryItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, "Inventory item updated successfully.")
            return redirect("inventory:list")
    else:
        form = InventoryItemForm(instance=item)

    return render(request, "inventory/inventory_form.html", {
        "form": form,
        "title": "Edit Inventory Item"
    })

@login_required
@permission_required("inventory.delete_inventoryitem", raise_exception=True)
@require_POST
def inventory_delete(request, pk):
    item = get_object_or_404(InventoryItem, pk=pk)

    item.delete()
    messages.success(request, "Inventory item removed successfully.")
    return redirect("inventory:list")


@login_required
def dashboard(request):
    search_query = request.GET.get("q", "").strip()

    items = InventoryItem.objects.select_related("category").all()

    if search_query:
        items = items.filter(
            Q(name__icontains=search_query)
            | Q(category__name__icontains=search_query)
            | Q(location__icontains=search_query)
        )

    low_stock_count = items.filter(
        quantity__gt=0,
        quantity__lte=F("low_stock_threshold"),
    ).count()
    
    out_of_stock_count = items.filter(quantity=0).count()

    context = {
        "items": items,
        "search_query": search_query,
        "low_stock_count": low_stock_count,
        "out_of_stock_count": out_of_stock_count,
        "total_items": items.count(),
    }

    return render(request, "inventory/dashboard.html", context)
  
 
@login_required
@permission_required("inventory.view_inventoryitem", raise_exception=True)
def stock_alerts(request):
    alerts = get_stock_alerts()
    
    return render(
        request,
        "inventory/stock_alerts.html",
        {"alerts": alerts},
    )

@login_required
@permission_required("inventory.view_inventoryitem", raise_exception=True)
def inventory_list(request):
    form = InventoryFilterForm(request.GET or None)
    items = InventoryItem.objects.select_related("category")
    sort = "name"

    if form.is_valid():
        data = form.cleaned_data

        q = data["q"].strip()
        if q:
            items = items.filter(
                Q(name__icontains=q)
                | Q(category__name__icontains=q)
                | Q(location__icontains=q)
            )

        if data["category"]:
            items = items.filter(category=data["category"])

        if data["location"]:
            items = items.filter(location=data["location"])

        status = data["status"]
        if status == "out":
            items = items.filter(quantity=0)
        elif status == "low":
            items = items.filter(quantity__gt=0, quantity__lte=F("low_stock_threshold"))
        elif status == "in":
            items = items.filter(quantity__gt=F("low_stock_threshold"))

        sort = data["sort"] or "name"

    items = items.order_by(sort, "pk")

    page_obj = Paginator(items, 20).get_page(request.GET.get("page"))

    params = request.GET.copy()
    params.pop("page", None)

    return render(request, "inventory/inventory_list.html", {
        "form": form,
        "page_obj": page_obj,
        "query_string": params.urlencode(),
    })
 
@login_required
@permission_required("inventory.change_inventoryitem", raise_exception=True)
@require_POST
def update_quantity(request, pk):
    item = get_object_or_404(InventoryItem, pk=pk)
    form = QuantityUpdateForm(request.POST)
        

    if form.is_valid():
        try:
            updated = apply_quantity_change(
                item_id=item.pk,
                user=request.user,
                change=form.signed_change(),
                action_type=form.cleaned_data["action_type"],
            )
        except ValidationError as exc:
            messages.error(request, " ".join(exc.messages))
        else:
            messages.success(
                request, f"{updated.name}: quantity is now {updated.quantity}."
            )
    else:
        for field_errors in form.errors.values():
            for error in field_errors:
                messages.error(request, error)

    # Return to the same filtered/paginated list, but only to our own site
    next_url = request.POST.get("next", "")
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        next_url = reverse("inventory:list")
    return redirect(next_url)






    





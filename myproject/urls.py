from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('inventory/', include('inventory.urls')),
    path('reports/', include('reports.urls')),
  
    # This automatically routes anyone who goes to http://127.0.0 straight to your login page
    path('', RedirectView.as_view(url='accounts/login/', permanent=False)),
]


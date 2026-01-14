from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin-secret/', admin.site.urls),
    path('api/v1/users/', include("accounts.api.v1.urls")),
    path('api/v1/asset/', include("knowledge.api.v1.urls")),
]

from django.contrib import admin

from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Region
from .forms import CustomUserCreationForm, CustomUserChangeForm
from knowledge.models import KnowledgeItem

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = CustomUser

    list_display = ("email", "first_name", "last_name", "region", "points")
    ordering = ("email",)
    search_fields = ("email",)

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal info", {"fields": ("first_name", "last_name", "region")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "first_name", "last_name", "region", "password1", "password2"),
        }),
    )
    
    def points(self, obj):
        approved_count = KnowledgeItem.objects.filter(
            uploaded_by=obj,
            status=KnowledgeItem.StatusOption.APPROVED
        ).count()
        return approved_count * 10

    
admin.site.register(Region)

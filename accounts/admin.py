from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'phone', 'balance', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('اطلاعات اضافه', {'fields': ('phone', 'balance')}),
    )

admin.site.register(CustomUser, CustomUserAdmin)
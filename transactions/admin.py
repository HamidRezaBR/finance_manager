from django.contrib import admin
from .models import Category, Transaction

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_income', 'description')
    list_filter = ('is_income',)
    search_fields = ('name', 'description')

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'transaction_type', 'category', 'date')
    list_filter = ('transaction_type', 'date', 'category')
    search_fields = ('description', 'user__username')
    date_hierarchy = 'date'
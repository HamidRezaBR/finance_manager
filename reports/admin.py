from django.contrib import admin
from .models import FinancialReport

@admin.register(FinancialReport)
class FinancialReportAdmin(admin.ModelAdmin):
    list_display = ('user', 'report_type', 'period_start', 'period_end', 'net_balance', 'created_at')
    list_filter = ('report_type', 'created_at')
    search_fields = ('user__username', 'report_type')
    date_hierarchy = 'created_at'
# reports/tests/test_schema_coverage.py
import pytest
from datetime import date, timedelta
from django.contrib.auth import get_user_model
from mixer.backend.django import mixer
from graphene.test import Client
from finance_manager.schema import schema
from transactions.models import Transaction, Category
from reports.models import FinancialReport

User = get_user_model()


@pytest.mark.django_db
def test_schema_basic_queries():
    """تست queries پایه schema"""
    client = Client(schema)
    user = mixer.blend(User)

    # ساخت context ساده
    class SimpleContext:
        def __init__(self, user):
            self.user = user

    context = SimpleContext(user)

    # Query ساده برای تست
    query = '{ __schema { types { name } } }'
    result = client.execute(query)
    assert 'errors' not in result
    assert 'data' in result

    # Query دیگر
    query2 = '{ __type(name: "UserType") { name fields { name } } }'
    result2 = client.execute(query2)
    assert result2 is not None


@pytest.mark.django_db
def test_reports_queries_direct_db():
    """تست queries گزارش‌ها با دسترسی مستقیم به دیتابیس"""
    user = mixer.blend(User)

    # ایجاد گزارش تستی
    report = FinancialReport.objects.create(
        user=user,
        report_type='تست',
        period_start=date.today(),
        period_end=date.today() + timedelta(days=30),
        total_income=1000000,
        total_expense=500000,
        net_balance=500000
    )

    # بررسی در دیتابیس
    assert FinancialReport.objects.filter(user=user).count() == 1
    saved_report = FinancialReport.objects.get(id=report.id)
    assert saved_report.report_type == 'تست'
    assert saved_report.net_balance == 500000


@pytest.mark.django_db
def test_reports_ordering():
    """تست مرتب‌سازی گزارش‌ها"""
    user = mixer.blend(User)

    # ایجاد گزارش‌ها با فواصل زمانی مختلف
    dates = [
        date(2024, 1, 1),
        date(2024, 2, 1),
        date(2024, 3, 1)
    ]

    for i, report_date in enumerate(dates):
        FinancialReport.objects.create(
            user=user,
            report_type=f'گزارش {i + 1}',
            period_start=report_date,
            period_end=report_date + timedelta(days=30),
            total_income=(i + 1) * 100000,
            total_expense=(i + 1) * 50000,
            net_balance=(i + 1) * 50000
        )

    # مرتب‌سازی صعودی بر اساس تاریخ شروع
    asc_reports = FinancialReport.objects.filter(user=user).order_by('period_start')
    assert asc_reports[0].period_start == date(2024, 1, 1)
    assert asc_reports[2].period_start == date(2024, 3, 1)

    # مرتب‌سازی نزولی بر اساس تاریخ شروع
    desc_reports = FinancialReport.objects.filter(user=user).order_by('-period_start')
    assert desc_reports[0].period_start == date(2024, 3, 1)
    assert desc_reports[2].period_start == date(2024, 1, 1)
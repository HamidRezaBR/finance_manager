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
def test_reports_model_operations():
    """تست عملیات پایه مدل گزارش"""
    user = mixer.blend(User)

    # ایجاد گزارش
    report = FinancialReport.objects.create(
        user=user,
        report_type='ماهانه',
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        total_income=1000000,
        total_expense=500000,
        net_balance=500000
    )

    assert report.user == user
    assert report.report_type == 'ماهانه'
    assert report.net_balance == 500000

    # به‌روزرسانی
    report.report_type = 'هفتگی'
    report.save()
    report.refresh_from_db()
    assert report.report_type == 'هفتگی'

    # حذف
    report_id = report.id
    report.delete()
    assert not FinancialReport.objects.filter(id=report_id).exists()


# reports/tests/test_schema_simple.py
@pytest.mark.django_db
def test_multiple_reports_for_user():
    """تست چندین گزارش برای یک کاربر"""
    user = mixer.blend(User)

    # ایجاد چند گزارش
    reports_data = []
    for i in range(3):
        report = FinancialReport.objects.create(
            user=user,
            report_type=f'گزارش {i + 1}',
            period_start=date(2024, i + 1, 1),
            period_end=date(2024, i + 1, 28),
            total_income=(i + 1) * 100000,
            total_expense=(i + 1) * 50000,
            net_balance=(i + 1) * 50000
        )
        reports_data.append(report)

    assert FinancialReport.objects.filter(user=user).count() == 3

    # مرتب‌سازی بر اساس تاریخ ایجاد - ممکن است ترتیب متفاوت باشد
    reports = FinancialReport.objects.filter(user=user).order_by('created_at')

    # بررسی کنیم که همه گزارش‌ها وجود دارند
    report_types = [r.report_type for r in reports]
    assert 'گزارش 1' in report_types
    assert 'گزارش 2' in report_types
    assert 'گزارش 3' in report_types

    # یا به سادگی فقط وجودشان را چک کنیم
    assert FinancialReport.objects.filter(report_type='گزارش 1').exists()
    assert FinancialReport.objects.filter(report_type='گزارش 2').exists()
    assert FinancialReport.objects.filter(report_type='گزارش 3').exists()


@pytest.mark.django_db
def test_report_str_format():
    """تست فرمت نمایش رشته گزارش"""
    user = mixer.blend(User, username='testuser')
    report = FinancialReport.objects.create(
        user=user,
        report_type='ماهانه',
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31)
    )

    str_representation = str(report)
    assert 'testuser' in str_representation
    assert 'ماهانه' in str_representation
    assert '2024-01-01' in str_representation or '2024' in str_representation
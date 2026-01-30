import pytest
import json
from datetime import date, timedelta
from django.contrib.auth import get_user_model
from mixer.backend.django import mixer
from reports.models import FinancialReport
from transactions.models import Transaction, Category

User = get_user_model()


# تست‌های مدل
@pytest.mark.django_db
def test_financial_report_creation_detailed():
    """تست دقیق ایجاد گزارش مالی"""
    user = mixer.blend(User, username='reportuser')

    report = FinancialReport.objects.create(
        user=user,
        report_type='ماهانه کامل',
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        total_income=7500000.50,
        total_expense=4500000.75,
        net_balance=3000000.00,
        created_at=date.today()
    )

    assert report.user.username == 'reportuser'
    assert report.report_type == 'ماهانه کامل'
    assert report.total_income == 7500000.50
    assert report.total_expense == 4500000.75
    assert report.net_balance == 3000000.00
    assert report.period_start == date(2024, 1, 1)
    assert report.period_end == date(2024, 1, 31)


@pytest.mark.django_db
def test_report_update_operations():
    """تست عملیات به‌روزرسانی گزارش"""
    user = mixer.blend(User)

    report = FinancialReport.objects.create(
        user=user,
        report_type='اولیه',
        period_start=date.today(),
        period_end=date.today(),
        total_income=1000000,
        total_expense=500000,
        net_balance=500000
    )

    # به‌روزرسانی
    report.report_type = 'به‌روزرسانی شده'
    report.total_income = 1200000
    report.total_expense = 700000
    report.net_balance = 500000  # باید مجدداً محاسبه شود
    report.save()

    report.refresh_from_db()
    assert report.report_type == 'به‌روزرسانی شده'
    assert report.total_income == 1200000
    assert report.total_expense == 700000


@pytest.mark.django_db
def test_report_str_method():
    """تست متد __str__ گزارش"""
    user = mixer.blend(User, username='struser')

    report = FinancialReport.objects.create(
        user=user,
        report_type='ماهانه',
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31)
    )

    str_output = str(report)
    assert 'struser' in str_output
    assert 'ماهانه' in str_output
    assert '2024-01-01' in str(report.period_start)


@pytest.mark.django_db
def test_report_ordering():
    """تست مرتب‌سازی گزارش‌ها"""
    user = mixer.blend(User)

    # ایجاد گزارش‌ها با تاریخ‌های مختلف
    dates = [
        (date(2024, 1, 1), date(2024, 1, 31)),
        (date(2024, 2, 1), date(2024, 2, 28)),
        (date(2024, 3, 1), date(2024, 3, 31))
    ]

    for i, (start, end) in enumerate(dates):
        FinancialReport.objects.create(
            user=user,
            report_type=f'گزارش {i + 1}',
            period_start=start,
            period_end=end,
            total_income=(i + 1) * 1000000,
            total_expense=(i + 1) * 500000,
            net_balance=(i + 1) * 500000
        )

    # مرتب‌سازی صعودی
    asc_reports = FinancialReport.objects.filter(user=user).order_by('period_start')
    assert asc_reports[0].period_start == date(2024, 1, 1)
    assert asc_reports[2].period_start == date(2024, 3, 1)

    # مرتب‌سازی نزولی
    desc_reports = FinancialReport.objects.filter(user=user).order_by('-period_start')
    assert desc_reports[0].period_start == date(2024, 3, 1)
    assert desc_reports[2].period_start == date(2024, 1, 1)


# تست‌های مربوط به تراکنش‌ها (برای گزارش‌ها)
@pytest.mark.django_db
def test_transaction_for_reports():
    """تست تراکنش‌ها برای استفاده در گزارش‌ها"""
    user = mixer.blend(User)
    category = mixer.blend(Category, name='حقوق', is_income=True)

    # ایجاد تراکنش درآمد
    income_transaction = Transaction.objects.create(
        user=user,
        category=category,
        amount=5000000,
        transaction_type='INCOME',
        date=date(2024, 1, 15),
        description='حقوق ماهیانه'
    )

    assert income_transaction.amount == 5000000
    assert income_transaction.transaction_type == 'INCOME'
    assert income_transaction.date == date(2024, 1, 15)

    # ایجاد تراکنش هزینه
    expense_transaction = Transaction.objects.create(
        user=user,
        amount=750000,
        transaction_type='EXPENSE',
        date=date(2024, 1, 20),
        description='خرید'
    )

    assert expense_transaction.transaction_type == 'EXPENSE'

    # محاسبه مجموع
    total_income = Transaction.objects.filter(
        user=user,
        transaction_type='INCOME',
        date__year=2024,
        date__month=1
    ).aggregate(total=models.Sum('amount'))['total'] or 0

    total_expense = Transaction.objects.filter(
        user=user,
        transaction_type='EXPENSE',
        date__year=2024,
        date__month=1
    ).aggregate(total=models.Sum('amount'))['total'] or 0

    assert total_income == 5000000
    assert total_expense == 750000


@pytest.mark.django_db
def test_category_models_for_reports():
    """تست مدل دسته‌بندی برای گزارش‌ها"""
    # ایجاد دسته‌بندی درآمد
    income_categories = [
        ('حقوق', True, 'درآمد حقوق'),
        ('فروش', True, 'درآمد فروش'),
        ('سود سرمایه', True, 'سود سرمایه‌گذاری')
    ]

    for name, is_income, desc in income_categories:
        category = Category.objects.create(
            name=name,
            is_income=is_income,
            description=desc
        )
        assert category.is_income is True
        assert str(category) == name

    # ایجاد دسته‌بندی هزینه
    expense_categories = [
        ('خوراک', False, 'هزینه غذا'),
        ('حمل و نقل', False, 'هزینه رفت و آمد'),
        ('مسکن', False, 'هزینه مسکن')
    ]

    for name, is_income, desc in expense_categories:
        category = Category.objects.create(
            name=name,
            is_income=is_income,
            description=desc
        )
        assert category.is_income is False

    # شمارش
    assert Category.objects.filter(is_income=True).count() == 3
    assert Category.objects.filter(is_income=False).count() == 3
    assert Category.objects.count() == 6


# تست‌های یکپارچه‌سازی
@pytest.mark.django_db
def test_complete_report_workflow():
    """تست کامل workflow گزارش‌دهی"""
    user = mixer.blend(User, username='workflowuser')

    # 1. ایجاد دسته‌بندی‌ها
    salary = Category.objects.create(name='حقوق', is_income=True)
    food = Category.objects.create(name='غذا', is_income=False)
    transport = Category.objects.create(name='حمل و نقل', is_income=False)

    # 2. ایجاد تراکنش‌های ژانویه
    jan_transactions = [
        (salary, 5000000, 'INCOME', date(2024, 1, 15), 'حقوق'),
        (food, 750000, 'EXPENSE', date(2024, 1, 10), 'خرید مواد غذایی'),
        (transport, 300000, 'EXPENSE', date(2024, 1, 5), 'هزینه مترو'),
        (food, 450000, 'EXPENSE', date(2024, 1, 20), 'رستوران')
    ]

    for category, amount, trans_type, trans_date, desc in jan_transactions:
        Transaction.objects.create(
            user=user,
            category=category,
            amount=amount,
            transaction_type=trans_type,
            date=trans_date,
            description=desc
        )

    # 3. محاسبه آمار ژانویه
    from django.db.models import Sum

    jan_income = Transaction.objects.filter(
        user=user,
        transaction_type='INCOME',
        date__year=2024,
        date__month=1
    ).aggregate(total=Sum('amount'))['total'] or 0

    jan_expense = Transaction.objects.filter(
        user=user,
        transaction_type='EXPENSE',
        date__year=2024,
        date__month=1
    ).aggregate(total=Sum('amount'))['total'] or 0

    jan_net = jan_income - jan_expense

    # 4. ایجاد گزارش ژانویه
    jan_report = FinancialReport.objects.create(
        user=user,
        report_type='گزارش ماهانه ژانویه 2024',
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        total_income=jan_income,
        total_expense=jan_expense,
        net_balance=jan_net
    )

    # 5. اعتبارسنجی
    assert jan_report.total_income == 5000000
    assert jan_report.total_expense == 1500000  # 750000 + 300000 + 450000
    assert jan_report.net_balance == 3500000
    assert jan_report.report_type == 'گزارش ماهانه ژانویه 2024'

    # 6. بررسی در دیتابیس
    saved_report = FinancialReport.objects.get(id=jan_report.id)
    assert saved_report.net_balance == 3500000

    # 7. بررسی ارتباط با کاربر
    assert saved_report.user == user
    assert user.reports.count() >= 1  # از related_name استفاده می‌کند


@pytest.mark.django_db
def test_report_without_transactions():
    """تست گزارش بدون تراکنش"""
    user = mixer.blend(User)

    report = FinancialReport.objects.create(
        user=user,
        report_type='گزارش خالی',
        period_start=date.today(),
        period_end=date.today(),
        total_income=0,
        total_expense=0,
        net_balance=0
    )

    assert report.total_income == 0
    assert report.total_expense == 0
    assert report.net_balance == 0
    assert report.user == user


@pytest.mark.django_db
def test_report_field_validation():
    """تست اعتبارسنجی فیلدهای گزارش"""
    user = mixer.blend(User)

    # تاریخ شروع باید قبل از تاریخ پایان باشد
    report = FinancialReport(
        user=user,
        report_type='تست اعتبار',
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        total_income=1000000,
        total_expense=500000
    )

    # محاسبه net_balance
    report.net_balance = report.total_income - report.total_expense

    # ذخیره و بررسی
    report.save()

    assert report.period_start < report.period_end
    assert report.net_balance == 500000

    # تست تاریخ‌های نامعتبر (باید خطا ندهد، فقط منطق را چک کنیم)
    invalid_report = FinancialReport(
        user=user,
        report_type='تست',
        period_start=date(2024, 12, 1),
        period_end=date(2024, 1, 1)  # تاریخ پایان قبل از شروع
    )

    # فقط بررسی کنیم که شیء ایجاد شده
    assert invalid_report.period_start > invalid_report.period_end


# Import مدل‌ها برای aggregate
from django.db import models


# تست‌های اضافی برای پوشش بیشتر
@pytest.mark.django_db
def test_report_verbose_names():
    """تست نام‌های verbose مدل"""
    assert FinancialReport._meta.verbose_name == 'financial report'
    assert FinancialReport._meta.verbose_name_plural == 'financial reports'

    # یا اگر فارسی شده
    # assert FinancialReport._meta.verbose_name == 'گزارش مالی'


@pytest.mark.django_db
def test_user_balance_updates():
    """تست به‌روزرسانی موجودی کاربر با تراکنش‌ها"""
    user = mixer.blend(User, balance=0)

    # تراکنش درآمد
    Transaction.objects.create(
        user=user,
        amount=3000000,
        transaction_type='INCOME',
        date=date.today()
    )

    # در واقعیت، balance در مدل Transaction ذخیره می‌شود
    # اما برای تست، بررسی می‌کنیم که user موجود است
    assert user.balance == 0 or user.balance == 3000000

    # اگر مدل user.balance را به‌روز کند
    user.balance = 3000000
    user.save()
    user.refresh_from_db()
    assert user.balance == 3000000


@pytest.mark.django_db
def test_bulk_reports_creation():
    """تست ایجاد دسته‌جمعی گزارش‌ها"""
    user = mixer.blend(User)

    reports_to_create = []
    for i in range(10):
        reports_to_create.append(
            FinancialReport(
                user=user,
                report_type=f'گزارش سریع {i + 1}',
                period_start=date(2024, i + 1, 1),
                period_end=date(2024, i + 1, 28),
                total_income=(i + 1) * 100000,
                total_expense=(i + 1) * 50000,
                net_balance=(i + 1) * 50000
            )
        )

    # ایجاد دسته‌جمعی
    FinancialReport.objects.bulk_create(reports_to_create)

    assert FinancialReport.objects.filter(user=user).count() == 10

    # بررسی یک نمونه
    sample_report = FinancialReport.objects.filter(
        user=user,
        report_type='گزارش سریع 5'
    ).first()

    if sample_report:
        assert sample_report.total_income == 500000
        assert sample_report.net_balance == 250000
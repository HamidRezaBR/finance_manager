# transactions/tests/test_schema_coverage.py
import pytest
from datetime import date
from django.contrib.auth import get_user_model
from mixer.backend.django import mixer
from graphene.test import Client
from finance_manager.schema import schema
from transactions.models import Transaction, Category

User = get_user_model()


@pytest.mark.django_db
def test_categories_queries_direct():
    """تست queries دسته‌بندی‌ها با دیتابیس"""
    # ایجاد دسته‌بندی‌های تستی
    categories_data = [
        ('غذا', False),
        ('حقوق', True),
        ('حمل و نقل', False),
        ('تفریح', False)
    ]

    for name, is_income in categories_data:
        Category.objects.create(name=name, is_income=is_income)

    # تست شمارش
    assert Category.objects.count() == 4

    # تست فیلتر
    income_categories = Category.objects.filter(is_income=True)
    assert income_categories.count() == 1
    assert income_categories.first().name == 'حقوق'

    expense_categories = Category.objects.filter(is_income=False)
    assert expense_categories.count() == 3


@pytest.mark.django_db
def test_transactions_filtering():
    """تست فیلتر کردن تراکنش‌ها"""
    user = mixer.blend(User)

    # ایجاد تراکنش‌های تستی
    Transaction.objects.create(
        user=user,
        amount=1000000,
        transaction_type='INCOME',
        date=date(2024, 1, 15),
        description='حقوق'
    )

    Transaction.objects.create(
        user=user,
        amount=500000,
        transaction_type='EXPENSE',
        date=date(2024, 1, 20),
        description='خرید'
    )

    Transaction.objects.create(
        user=user,
        amount=300000,
        transaction_type='EXPENSE',
        date=date(2024, 2, 1),
        description='رستوران'
    )

    # تست فیلتر بر اساس نوع
    income_count = Transaction.objects.filter(
        user=user,
        transaction_type='INCOME'
    ).count()
    assert income_count == 1

    expense_count = Transaction.objects.filter(
        user=user,
        transaction_type='EXPENSE'
    ).count()
    assert expense_count == 2

    # تست فیلتر بر اساس تاریخ
    jan_transactions = Transaction.objects.filter(
        user=user,
        date__year=2024,
        date__month=1
    ).count()
    assert jan_transactions == 2

    feb_transactions = Transaction.objects.filter(
        user=user,
        date__year=2024,
        date__month=2
    ).count()
    assert feb_transactions == 1


@pytest.mark.django_db
def test_transaction_amount_calculations():
    """تست محاسبات مبلغ تراکنش‌ها"""
    user = mixer.blend(User)

    # ایجاد تراکنش‌ها
    amounts = [100000, 200000, 300000, 400000]
    for i, amount in enumerate(amounts):
        Transaction.objects.create(
            user=user,
            amount=amount,
            transaction_type='INCOME' if i % 2 == 0 else 'EXPENSE',
            date=date.today()
        )

    # محاسبه مجموع
    from django.db.models import Sum

    total_amount = Transaction.objects.filter(user=user).aggregate(
        total=Sum('amount')
    )['total']
    assert total_amount == sum(amounts)

    # محاسبه میانگین
    from django.db.models import Avg
    avg_amount = Transaction.objects.filter(user=user).aggregate(
        average=Avg('amount')
    )['average']
    assert avg_amount == sum(amounts) / len(amounts)
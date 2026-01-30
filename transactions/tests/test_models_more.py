import pytest
from datetime import date, timedelta
from django.contrib.auth import get_user_model
from mixer.backend.django import mixer
from transactions.models import Category, Transaction

User = get_user_model()


@pytest.mark.django_db
def test_category_verbose_name():
    """تست نام verbose"""
    category = Category(name="test")
    assert category._meta.verbose_name_plural == "Categories"


@pytest.mark.django_db
def test_transaction_date_range():
    """تست محدوده تاریخ"""
    user = mixer.blend(User)

    # تراکنش با تاریخ گذشته
    past_date = date.today() - timedelta(days=10)
    transaction = Transaction.objects.create(
        user=user,
        amount=1000,
        transaction_type='INCOME',
        date=past_date
    )

    assert transaction.date == past_date

    # تراکنش با تاریخ آینده
    future_date = date.today() + timedelta(days=10)
    transaction2 = Transaction.objects.create(
        user=user,
        amount=2000,
        transaction_type='EXPENSE',
        date=future_date
    )

    assert transaction2.date == future_date


@pytest.mark.django_db
def test_transaction_amount_positive():
    """تست مقدار مثبت"""
    user = mixer.blend(User)

    transaction = Transaction.objects.create(
        user=user,
        amount=500.75,
        transaction_type='INCOME',
        date=date.today()
    )

    assert transaction.amount == 500.75
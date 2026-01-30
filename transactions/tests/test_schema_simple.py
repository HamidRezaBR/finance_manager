import pytest
from datetime import date
from django.contrib.auth import get_user_model
from mixer.backend.django import mixer
from transactions.models import Category, Transaction

User = get_user_model()


@pytest.mark.django_db
def test_transaction_model_methods():
    """تست متدهای مدل تراکنش"""
    user = mixer.blend(User)
    category = mixer.blend(Category, name='غذا', is_income=False)

    transaction = Transaction.objects.create(
        user=user,
        category=category,
        amount=50000,
        transaction_type='EXPENSE',
        description='شام',
        date=date.today()
    )

    # تست نمایش رشته
    str_repr = str(transaction)
    assert str(user.username) in str_repr
    assert '50000' in str_repr
    assert 'EXPENSE' in str_repr

    # تست به‌روزرسانی
    transaction.description = 'شام رستوران'
    transaction.save()
    transaction.refresh_from_db()
    assert transaction.description == 'شام رستوران'

    # تست حذف
    transaction_id = transaction.id
    transaction.delete()
    assert not Transaction.objects.filter(id=transaction_id).exists()


@pytest.mark.django_db
def test_category_model():
    """تست مدل دسته‌بندی"""
    # ایجاد دسته‌بندی درآمد
    income_category = Category.objects.create(
        name='حقوق',
        description='درآمد ماهیانه',
        is_income=True
    )

    assert income_category.name == 'حقوق'
    assert income_category.is_income is True
    assert str(income_category) == 'حقوق'

    # ایجاد دسته‌بندی هزینه
    expense_category = Category.objects.create(
        name='حمل و نقل',
        description='هزینه‌های رفت و آمد',
        is_income=False
    )

    assert expense_category.is_income is False

    # تست ویرایش
    expense_category.name = 'ترابری'
    expense_category.save()
    expense_category.refresh_from_db()
    assert expense_category.name == 'ترابری'


@pytest.mark.django_db
def test_transaction_relationships():
    """تست روابط تراکنش"""
    user = mixer.blend(User, username='testuser')

    # تراکنش با دسته‌بندی
    category = mixer.blend(Category, name='تفریح')
    transaction_with_category = Transaction.objects.create(
        user=user,
        category=category,
        amount=200000,
        transaction_type='EXPENSE',
        date=date.today()
    )

    assert transaction_with_category.category == category
    assert transaction_with_category.user == user

    # تراکنش بدون دسته‌بندی
    transaction_without_category = Transaction.objects.create(
        user=user,
        category=None,
        amount=100000,
        transaction_type='INCOME',
        date=date.today()
    )

    assert transaction_without_category.category is None
    assert transaction_without_category.user == user

    # بررسی reverse relationships
    assert transaction_with_category in user.transactions.all()
    if hasattr(category, 'transaction_set'):
        assert transaction_with_category in category.transaction_set.all()
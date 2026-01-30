import pytest
from django.contrib.auth import get_user_model
from mixer.backend.django import mixer
from transactions.models import Category, Transaction
from datetime import date

User = get_user_model()


@pytest.mark.django_db
class TestCategoryModel:

    def test_create_category(self):
        """تست ایجاد دسته‌بندی"""
        category = Category.objects.create(
            name='خوراک',
            description='هزینه‌های مربوط به غذا',
            is_income=False
        )

        assert category.name == 'خوراک'
        assert category.description == 'هزینه‌های مربوط به غذا'
        assert category.is_income is False

    def test_category_str(self):
        """تست نمایش رشته دسته‌بندی"""
        category = mixer.blend(Category, name='حمل و نقل')
        assert str(category) == 'حمل و نقل'

    def test_income_category(self):
        """تست دسته‌بندی درآمد"""
        category = mixer.blend(Category, name='حقوق', is_income=True)
        assert category.is_income is True


@pytest.mark.django_db
class TestTransactionModel:

    def test_create_income_transaction(self):
        """تست ایجاد تراکنش درآمد"""
        user = mixer.blend(User, username='user1')
        category = mixer.blend(Category, name='حقوق', is_income=True)

        transaction = Transaction.objects.create(
            user=user,
            category=category,
            amount=1000000,
            transaction_type='INCOME',
            description='حقوق ماهیانه',
            date = date.today()
        )

        assert transaction.user == user
        assert transaction.category == category
        assert transaction.amount == 1000000
        assert transaction.transaction_type == 'INCOME'
        assert transaction.description == 'حقوق ماهیانه'

    def test_create_expense_transaction(self):
        """تست ایجاد تراکنش هزینه"""
        user = mixer.blend(User, username='user2')
        category = mixer.blend(Category, name='غذا', is_income=False)

        transaction = Transaction.objects.create(
            user=user,
            category=category,
            amount=50000,
            transaction_type='EXPENSE',
            description='شام رستوران',
            date=date.today()
        )

        assert transaction.transaction_type == 'EXPENSE'
        assert transaction.amount == 50000

    def test_transaction_str(self):
        """تست نمایش رشته تراکنش"""
        user = mixer.blend(User, username='user3')
        transaction = mixer.blend(Transaction, user=user, amount=75000)

        assert 'user3' in str(transaction)
        assert '75000' in str(transaction)

    def test_transaction_without_category(self):
        """تست تراکنش بدون دسته‌بندی"""
        user = mixer.blend(User)
        transaction = mixer.blend(Transaction, user=user, category=None)

        assert transaction.category is None
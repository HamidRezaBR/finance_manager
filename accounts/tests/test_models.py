import pytest
from django.contrib.auth import get_user_model
from mixer.backend.django import mixer
from accounts.models import CustomUser

User = get_user_model()


@pytest.mark.django_db
class TestCustomUserModel:

    def test_create_user(self):
        """تست ایجاد کاربر"""
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            phone='09123456789',
            balance=1000000
        )

        assert user.username == 'testuser'
        assert user.email == 'test@example.com'
        assert user.phone == '09123456789'
        assert user.balance == 1000000
        assert user.check_password('testpass123')
        assert user.is_active is True
        assert user.is_staff is False
        assert user.is_superuser is False

    def test_create_superuser(self):
        """تست ایجاد سوپر کاربر"""
        admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpass123'
        )

        assert admin_user.is_superuser is True
        assert admin_user.is_staff is True

    def test_user_str(self):
        """تست نمایش رشته کاربر"""
        user = mixer.blend(User, username='john')
        assert str(user) == 'john'

    def test_user_default_balance(self):
        """تست مقدار پیش‌فرض موجودی"""
        user = mixer.blend(User, username='user1')
        assert user.balance == 0

    def test_user_phone_optional(self):
        """تست اختیاری بودن شماره تلفن"""
        user = mixer.blend(User, username='user2', phone=None)
        assert user.phone is None
import pytest
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
def test_user_model_complete_coverage():
    """تست نهایی برای پوشش کامل مدل کاربر"""
    # ایجاد کاربر با همه فیلدها
    user = User.objects.create_user(
        username='completeuser',
        email='complete@example.com',
        password='complete123',
        phone='09123456789',
        balance=999999.99
    )

    # بررسی همه فیلدها
    assert user.username == 'completeuser'
    assert user.email == 'complete@example.com'
    assert user.phone == '09123456789'
    assert user.balance == 999999.99
    assert user.check_password('complete123')
    assert user.is_active is True
    assert user.is_staff is False
    assert user.is_superuser is False

    # تست متدهای دیگر
    assert user.get_username() == 'completeuser'
    assert user.get_full_name() == ''  # چون first_name و last_name را تنظیم نکردیم
    assert user.get_short_name() == ''

    # تست ذخیره و بازیابی
    user.first_name = 'آزمایش'
    user.last_name = 'کاربر'
    user.save()

    user.refresh_from_db()
    assert user.first_name == 'آزمایش'
    assert user.last_name == 'کاربر'
    assert user.get_full_name() == 'آزمایش کاربر'


@pytest.mark.django_db
def test_user_str_methods():
    """تست متدهای نمایش رشته"""
    user = User(username='struser', email='str@test.com')

    # تست __str__
    assert str(user) == 'struser'

    # اگر متدهای دیگر داریم
    if hasattr(user, 'natural_key'):
        natural_key = user.natural_key()
        assert natural_key == ('struser',)


@pytest.mark.django_db
def test_user_permissions_simple():
    """تست ساده permissions"""
    user = User.objects.create_user(username='permuser', password='pass123')

    # کاربر معمولی نباید permissions خاصی داشته باشد
    assert not user.has_perm('auth.add_user')
    assert not user.has_perm('auth.change_user')
    assert not user.has_module_perms('auth')
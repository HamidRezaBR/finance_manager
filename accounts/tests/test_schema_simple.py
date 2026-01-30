import pytest
from django.contrib.auth import get_user_model
from graphene.test import Client
from finance_manager.schema import schema

User = get_user_model()


@pytest.mark.django_db
def test_create_user_mutation():
    client = Client(schema)

    query = '''
        mutation {
            createUser(
                username: "testuser",
                password: "testpass123",
                email: "test@example.com"
            ) {
                user {
                    id
                    username
                    email
                }
            }
        }
    '''

    result = client.execute(query)

    # تست می‌کنیم که کاربر ایجاد شده
    assert 'errors' not in result
    assert result['data']['createUser']['user']['username'] == 'testuser'

    # بررسی در دیتابیس
    user = User.objects.get(username='testuser')
    assert user.email == 'test@example.com'
    assert user.check_password('testpass123')


@pytest.mark.django_db
def test_me_query_requires_auth():
    client = Client(schema)

    query = '''
        query {
            me {
                username
            }
        }
    '''

    result = client.execute(query)

    # باید خطا بدهد چون کاربر لاگین نکرده
    assert 'errors' in result
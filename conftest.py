import pytest
from unittest.mock import Mock
from django.contrib.auth import get_user_model
from mixer.backend.django import mixer

User = get_user_model()

@pytest.fixture
def api_client():
    from rest_framework.test import APIClient
    return APIClient()

@pytest.fixture
def user():
    user = mixer.blend(User, username='testuser')
    user.set_password('testpass123')
    user.save()
    return user

@pytest.fixture
def mock_request(user):
    """ایجاد یک mock request برای GraphQL context"""
    mock = Mock()
    mock.user = user
    return mock

@pytest.fixture
def graphql_client():
    from graphene.test import Client
    from finance_manager.schema import schema
    return Client(schema)
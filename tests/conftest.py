# tests/conftest.py
import pytest

from app import create_app, db
from app.models import User
from config import TestingConfig


@pytest.fixture
def app():
    """A fresh app with an in-memory database per test."""
    application = create_app(TestingConfig)
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def user(app):
    u = User(username='alice', email='alice@example.com')
    u.set_password('secret123')
    db.session.add(u)
    db.session.commit()
    return u


def login(client, username, password):
    return client.post(
        '/auth/login',
        data={'username': username, 'password': password},
        follow_redirects=True,
    )

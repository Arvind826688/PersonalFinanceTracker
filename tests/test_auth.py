# tests/test_auth.py
from app.models import User

from tests.conftest import login


def test_login_page_renders(client):
    response = client.get('/auth/login')
    assert response.status_code == 200
    assert b'Sign In' in response.data


def test_register_page_renders(client):
    response = client.get('/auth/register')
    assert response.status_code == 200
    assert b'Register' in response.data


def test_register_creates_user(client, app):
    response = client.post(
        '/auth/register',
        data={
            'username': 'bob',
            'email': 'bob@example.com',
            'password': 'hunter2x',
            'password2': 'hunter2x',
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    user = User.query.filter_by(username='bob').first()
    assert user is not None
    assert user.email == 'bob@example.com'
    assert user.check_password('hunter2x')


def test_register_rejects_duplicate_username(client, user):
    client.post(
        '/auth/register',
        data={
            'username': 'alice',
            'email': 'other@example.com',
            'password': 'hunter2x',
            'password2': 'hunter2x',
        },
    )
    count = User.query.filter_by(username='alice').count()
    assert count == 1  # registration was refused


def test_register_rejects_mismatched_passwords(client):
    client.post(
        '/auth/register',
        data={
            'username': 'carol',
            'email': 'carol@example.com',
            'password': 'hunter2x',
            'password2': 'different',
        },
    )
    assert User.query.filter_by(username='carol').first() is None


def test_login_success_and_logout(client, user):
    response = login(client, 'alice', 'secret123')
    assert b'Welcome back, alice!' in response.data

    response = client.get('/', follow_redirects=True)
    assert response.status_code == 200
    assert b'Recent Transactions' in response.data

    response = client.get('/auth/logout', follow_redirects=True)
    assert b'logged out' in response.data

    # After logout the dashboard redirects to the login page.
    response = client.get('/')
    assert response.status_code == 302


def test_login_wrong_password(client, user):
    response = login(client, 'alice', 'wrong-password')
    assert b'Invalid username or password' in response.data


def test_login_unknown_user(client):
    response = login(client, 'ghost', 'whatever')
    assert b'Invalid username or password' in response.data


def test_authenticated_user_is_redirected_from_login(client, user):
    login(client, 'alice', 'secret123')
    response = client.get('/auth/login')
    assert response.status_code == 302  # already logged in -> dashboard

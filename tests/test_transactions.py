# tests/test_transactions.py
from app import db
from app.models import Transaction

from tests.conftest import login


def _add(client, **overrides):
    data = {
        'type': 'expense',
        'category': 'Food',
        'amount': '12.50',
        'date': '2026-12-01',
        'notes': 'lunch',
    }
    data.update(overrides)
    return client.post('/add_transaction', data=data, follow_redirects=True)


def test_dashboard_requires_login(client):
    response = client.get('/')
    assert response.status_code == 302


def test_add_transaction(client, user):
    login(client, 'alice', 'secret123')
    response = _add(client)
    assert b'Transaction added successfully!' in response.data

    stored = Transaction.query.filter_by(user_id=user.id).first()
    assert stored is not None
    assert stored.type == 'expense'
    assert stored.category == 'Food'
    assert stored.amount == 12.50


def test_transaction_amounts_shown_on_dashboard(client, user):
    login(client, 'alice', 'secret123')
    _add(client, type='income', category='Salary', amount='2000',
         date='2026-12-05', notes='paycheck')
    _add(client)
    response = client.get('/')
    assert b'2000.00' in response.data
    assert b'12.50' in response.data


def test_edit_transaction(client, user):
    login(client, 'alice', 'secret123')
    _add(client)
    stored = Transaction.query.filter_by(user_id=user.id).first()

    response = client.post(
        f'/edit_transaction/{stored.id}',
        data={'type': 'expense', 'category': 'transport', 'amount': '3.20',
              'date': '2026-12-02', 'notes': 'bus'},
        follow_redirects=True,
    )
    assert b'Transaction updated successfully!' in response.data
    assert stored.category == 'Transport'  # normalization applied
    assert stored.amount == 3.20


def test_cannot_edit_another_users_transaction(client, user):
    login(client, 'alice', 'secret123')
    _add(client)
    stored = Transaction.query.filter_by(user_id=user.id).first()

    # A second user tries to edit alice's transaction by id.
    from app.models import User
    intruder = User(username='mallory', email='m@example.com')
    intruder.set_password('hunter2x')
    db.session.add(intruder)
    db.session.commit()

    client.get('/auth/logout')
    login(client, 'mallory', 'hunter2x')
    response = client.post(
        f'/edit_transaction/{stored.id}',
        data={'type': 'expense', 'category': 'Hack', 'amount': '999',
              'date': '2026-12-02', 'notes': ''},
        follow_redirects=True,
    )
    assert b'permission' in response.data
    assert stored.category != 'Hack'


def test_delete_transaction(client, user):
    login(client, 'alice', 'secret123')
    _add(client)
    stored = Transaction.query.filter_by(user_id=user.id).first()

    response = client.post(
        f'/delete_transaction/{stored.id}', follow_redirects=True)
    assert b'Transaction deleted successfully!' in response.data
    assert Transaction.query.filter_by(user_id=user.id).count() == 0


def test_reports_page_renders_with_data(client, user):
    login(client, 'alice', 'secret123')
    _add(client, type='income', category='Salary', amount='3000',
         date='2026-11-20', notes='')
    _add(client)

    response = client.get('/reports')
    assert response.status_code == 200
    assert b'Reports' in response.data


def test_reports_filter_by_type(client, user):
    login(client, 'alice', 'secret123')
    _add(client, type='income', category='Salary', amount='3000',
         date='2026-11-20', notes='')
    _add(client)

    response = client.get('/reports?transaction_type=expense')
    assert response.status_code == 200
    assert b'Food' in response.data
    assert b'Salary' not in response.data


def test_export_csv(client, user):
    login(client, 'alice', 'secret123')
    _add(client)

    response = client.get('/export/csv')
    assert response.status_code == 200
    assert response.mimetype == 'text/csv'
    body = response.get_data(as_text=True)
    assert 'ID,Date,Type,Category,Amount,Notes' in body
    assert 'Food' in body

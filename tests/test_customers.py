from app import app, db, Customer, User
import pytest

@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv('DATABASE_URL', 'sqlite:///:memory:')
    app.config['TESTING'] = True
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            u = User(username='admin')
            u.set_password('admin')
            db.session.add(u)
            db.session.commit()
        yield client

def login(client):
    return client.post('/login', data={'username':'admin','password':'admin'}, follow_redirects=True)

def test_add_customer(client):
    login(client)
    rv = client.post('/customers/add', data={'name':'Acme','email':'a@b.com','phone':'123'}, follow_redirects=True)
    assert b'Customer added' in rv.data
    with app.app_context():
        assert Customer.query.count() == 1


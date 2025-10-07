import pytest
from app import app, db, User

@pytest.fixture
def client(tmp_path, monkeypatch):
    # use in-memory sqlite for tests
    monkeypatch.setenv('DATABASE_URL', 'sqlite:///:memory:')
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            u = User(username='testuser')
            u.set_password('testpass')
            db.session.add(u)
            db.session.commit()
        yield client

def test_login_success(client):
    rv = client.post('/login', data={'username':'testuser','password':'testpass'}, follow_redirects=True)
    assert b'Welcome back' in rv.data

def test_login_fail(client):
    rv = client.post('/login', data={'username':'bad','password':'bad'}, follow_redirects=True)
    assert b'Invalid username or password' in rv.data

def test_dashboard_requires_login(client):
    rv = client.get('/dashboard')
    # should redirect to login
    assert rv.status_code in (302, 301)


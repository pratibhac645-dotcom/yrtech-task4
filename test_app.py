import pytest, os, time
from app import app, DB_NAME, init_db

@pytest.fixture
def client():
    try:
        if os.path.exists(DB_NAME): os.remove(DB_NAME)
    except PermissionError:
        pass
    init_db()
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client
    time.sleep(0.1)
    try:
        if os.path.exists(DB_NAME): os.remove(DB_NAME)
    except PermissionError:
        pass

def test_home(client):
    assert client.get('/').status_code == 200

def test_create_validation(client):
    assert client.post('/api/users', json={"email": "a@test.com"}).status_code == 400

def test_create_invalid_email(client):
    assert client.post('/api/users', json={"name": "Test", "email": "wrong"}).status_code == 400

def test_create_invalid_age(client):
    assert client.post('/api/users', json={"name": "Test", "email": "a@test.com", "age": 150}).status_code == 400

def test_full_crud(client):
    c = client.post('/api/users', json={"name": "Pratibha", "email": "p@test.com", "age": 22, "city": "Belagavi", "salary": 55000})
    assert c.status_code == 201
    uid = c.get_json()['id']
    assert client.get(f'/api/users/{uid}').status_code == 200
    assert client.get('/api/users').get_json()['count'] == 1
    u = client.put(f'/api/users/{uid}', json={"city": "Bangalore"})
    assert u.get_json()['user']['city'] == "Bangalore"
    assert client.delete(f'/api/users/{uid}').status_code == 200
    assert client.get(f'/api/users/{uid}').status_code == 404

def test_duplicate_email(client):
    client.post('/api/users', json={"name": "A", "email": "same@test.com"})
    assert client.post('/api/users', json={"name": "B", "email": "same@test.com"}).status_code == 409

def test_filter_city(client):
    client.post('/api/users', json={"name": "FilterA", "email": "filterA@test.com", "city": "FilterCity"})
    client.post('/api/users', json={"name": "FilterB", "email": "filterB@test.com", "city": "OtherCity"})
    res = client.get('/api/users?city=FilterCity')
    users = res.get_json()['users']
    assert len(users) >= 1
    assert all(u['city'] == "FilterCity" for u in users)

def test_404(client):
    assert client.get('/api/users/9999').status_code == 404
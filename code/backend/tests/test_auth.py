import json
from backend.models.user import User

def test_faculty_registration(client, db_session):
    payload = {
        "name": "Dr. Test User",
        "email": "testuser@university.edu",
        "password": "Password@123",
        "designation": "Assistant Professor",
        "qualification": "Ph.D. in CS",
        "experience": 3.5
    }
    response = client.post('/api/auth/register', json=payload)
    assert response.status_code == 201
    data = response.get_json()
    assert 'access_token' in data
    assert data['user']['email'] == "testuser@university.edu"
    assert data['faculty']['designation'] == "Assistant Professor"

def test_faculty_login_success(client, db_session):
    # Register first
    client.post('/api/auth/register', json={
        "name": "Dr. Login Test",
        "email": "logintest@university.edu",
        "password": "Password@123"
    })

    # Login
    response = client.post('/api/auth/login', json={
        "email": "logintest@university.edu",
        "password": "Password@123"
    })
    assert response.status_code == 200
    data = response.get_json()
    assert 'access_token' in data
    assert data['user']['role'] == "FACULTY"

def test_invalid_login(client, db_session):
    response = client.post('/api/auth/login', json={
        "email": "nonexistent@university.edu",
        "password": "WrongPassword"
    })
    assert response.status_code == 401

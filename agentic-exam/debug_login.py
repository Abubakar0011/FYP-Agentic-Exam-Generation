#!/usr/bin/env python3

"""
Debug login issue
"""

from fastapi.testclient import TestClient
from backend.api.main import app
from backend.database.base import get_db, SessionLocal
from backend.database.models import User

# Override database for test
def override_get_db():
    try:
        db = SessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_login():
    print("Testing login...")
    
    # Check what users exist
    db = SessionLocal()
    users = db.query(User).all()
    print("Users in database:")
    for user in users:
        print(f"  - {user.email} (role: {user.role})")
    db.close()
    
    # Test API endpoints
    print("\nTesting API endpoints...")
    
    # Test root
    response = client.get("/")
    print(f"GET /: {response.status_code}")
    
    # Test health
    response = client.get("/health")
    print(f"GET /health: {response.status_code}")
    
    # Test login
    response = client.post("/api/v1/login", json={
        "email": "test.admin@uop.edu.pk",
        "password": "Test123!"
    })
    print(f"POST /api/v1/login: {response.status_code}")
    if response.status_code != 200:
        print(f"Response text: {response.text}")
    else:
        print("Login successful!")
        token = response.json()["access_token"]
        print(f"Token: {token[:50]}...")
        
        # Test questions endpoint
        headers = {"Authorization": f"Bearer {token}"}
        response = client.post("/api/v1/questions/", json={
            "text": "Test question",
            "type": "mcq",
            "difficulty": "medium",
            "subject_id": 1,
            "topic": "Test",
            "marks": 2,
            "time_minutes": 3,
            "learning_objective": "Test",
            "explanation": "Test explanation",
            "options": ["A", "B", "C", "D"],
            "correct_answer": "A"
        }, headers=headers)
        print(f"POST /api/v1/questions/: {response.status_code}")
        print(f"Response: {response.text}")

if __name__ == "__main__":
    test_login()

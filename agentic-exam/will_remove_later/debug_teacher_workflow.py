#!/usr/bin/env python3
"""
🎯 DEBUG TEACHER WORKFLOW ISSUE
=============================
Let's see exactly what's failing in the teacher workflow
"""

import requests
import uuid

def debug_teacher_workflow():
    base_url = "http://localhost:8000"
    
    # Setup auth
    unique_id = str(uuid.uuid4())[:8]
    user_data = {
        "email": f"debug_{unique_id}@test.com",
        "password": "Debug123!",
        "first_name": "Debug",
        "last_name": "User",
        "role": "teacher",
        "department_id": 1
    }
    
    print("🔧 Debugging teacher workflow...")
    
    # Register
    try:
        resp = requests.post(f"{base_url}/api/v1/register", json=user_data, timeout=10)
        print(f"Registration: {resp.status_code}")
        if resp.status_code not in [200, 201]:
            print(f"Registration error: {resp.text}")
            return
    except Exception as e:
        print(f"Registration exception: {e}")
        return
    
    # Login
    try:
        login_data = {"email": user_data["email"], "password": user_data["password"]}
        resp = requests.post(f"{base_url}/api/v1/login", json=login_data, timeout=10)
        print(f"Login: {resp.status_code}")
        if resp.status_code != 200:
            print(f"Login error: {resp.text}")
            return
        
        auth_token = resp.json().get("access_token")
        if not auth_token:
            print("No auth token received")
            return
            
        print("✅ Authentication successful")
    except Exception as e:
        print(f"Login exception: {e}")
        return
    
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    # Test subject creation
    try:
        subject_data = {
            "name": f"Debug Subject {uuid.uuid4().hex[:6]}",
            "code": f"DS{uuid.uuid4().hex[:4].upper()}",
            "department_id": 1,
            "description": "Debug test subject"
        }
        resp = requests.post(f"{base_url}/api/v1/subjects/", 
                           json=subject_data, headers=headers, timeout=10)
        print(f"Subject creation: {resp.status_code}")
        if resp.status_code not in [200, 201]:
            print(f"Subject error: {resp.text}")
            return
        
        subject_result = resp.json()
        subject_id = subject_result.get('id')
        print(f"✅ Subject created with ID: {subject_id}")
        
    except Exception as e:
        print(f"Subject creation exception: {e}")
        return
    
    # Test question creation
    try:
        question_data = {
            "text": "Debug test question for workflow validation?",
            "question_type": "multiple_choice",
            "options": ["Option A", "Option B", "Option C", "Option D"],
            "correct_answer": "Option A",
            "difficulty_level": "medium",
            "subject_id": subject_id,
            "marks": 2
        }
        resp = requests.post(f"{base_url}/api/v1/questions/", 
                           json=question_data, headers=headers, timeout=10)
        print(f"Question creation: {resp.status_code}")
        if resp.status_code not in [200, 201]:
            print(f"Question error: {resp.text}")
            return
        
        question_result = resp.json()
        question_id = question_result.get('id')
        print(f"✅ Question created with ID: {question_id}")
        print("✅ Teacher workflow debug complete - all working!")
        
    except Exception as e:
        print(f"Question creation exception: {e}")
        return

if __name__ == "__main__":
    debug_teacher_workflow()

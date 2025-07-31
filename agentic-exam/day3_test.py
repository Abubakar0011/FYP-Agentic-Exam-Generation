"""
Day 3 Test Suite: Question Management System
Tests for CRUD operations, file uploads, and ChromaDB integration
"""
import asyncio
import json
import io
import csv
from datetime import datetime
from typing import Dict, Any

import pytest
from fastapi.testclient import TestClient
from fastapi import UploadFile

# Local imports
from backend.api.main import app
from backend.database.base import get_db, SessionLocal as MainSessionLocal
from backend.database.models import User, Department, Subject, QuestionMetadata, Institution
from backend.auth.manager import AuthManager
from backend.schemas import (
    QuestionCreate, QuestionType, DifficultyLevel
)

# Test database setup - Use main database instead of separate test DB
TestingSessionLocal = MainSessionLocal


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

# Test data
TEST_INSTITUTION = {
    "name": "University of Peshawar",
    "code": "UOP",
    "address": "Peshawar, Khyber Pakhtunkhwa, Pakistan",
    "email": "info@uop.edu.pk",
    "phone": "+92-91-9216701",
    "website": "https://uop.edu.pk"
}

TEST_DEPARTMENT = {
    "name": "Computer Science",
    "code": "CS",
    "description": "Department of Computer Science and Information Technology",
    "institution_id": 1,  # Will be set to actual institution ID
    "head_of_department": None,
    "is_active": True
}

TEST_SUBJECT = {
    "name": "Data Structures",
    "code": "CS201",
    "description": "Fundamental data structures and algorithms",
    "credit_hours": 3,
    "department_id": 1
}

TEST_USER = {
    "email": "teacher@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "role": "teacher",
    "department_id": 1,
    "employee_id": "EMP001",
    "is_active": True,
    "email_verified": True
}

TEST_USER_PASSWORD = "password123"

TEST_QUESTION = {
    "text": "What is the time complexity of binary search?",
    "type": "mcq",
    "difficulty": "medium",
    "subject_id": 1,
    "topic": "Algorithms",
    "marks": 2,
    "time_minutes": 3,
    "learning_objective": "Understand algorithm complexity",
    "explanation": "Binary search has O(log n) time complexity",
    "options": ["O(n)", "O(log n)", "O(n^2)", "O(1)"],
    "correct_answer": "O(log n)",
    "tags": ["algorithms", "complexity", "search"]
}

class TestQuestionManagement:
    """Test class for Question Management System"""
    
    @classmethod
    def setup_class(cls):
        """Setup test data"""
        cls.auth_manager = AuthManager()
        cls.get_existing_data()
    
    @classmethod
    def get_existing_data(cls):
        """Get existing data from main database"""
        db = TestingSessionLocal()
        
        try:
            # Get existing institution (should be University of Peshawar)
            institution = db.query(Institution).first()
            if not institution:
                raise ValueError("No institution found in database")
            
            # Get existing department
            department = db.query(Department).first()
            if not department:
                raise ValueError("No department found in database")
            
            # Get existing user
            user = db.query(User).filter(
                User.email == "test.admin@uop.edu.pk"
            ).first()
            if not user:
                raise ValueError("No admin user found in database")
            
            # Get or create a test subject
            subject = db.query(Subject).filter(Subject.code == "CS101").first()
            if not subject:
                # Create test subject if not exists
                subject = Subject(
                    name="Computer Science Fundamentals",
                    code="CS101",
                    created_by=user.id
                )
                db.add(subject)
                db.commit()
                db.refresh(subject)
            
            # Store for test access
            cls.institution_id = institution.id
            cls.department_id = department.id
            cls.user_id = user.id
            cls.subject_id = subject.id
            cls.test_user_email = user.email
            
        finally:
            db.close()
    
    def get_auth_token(self) -> str:
        """Get authentication token for tests"""
        # Use existing admin user credentials
        response = client.post("/api/v1/login", json={
            "email": "test.admin@uop.edu.pk",
            "password": "Test123!"
        })
        
        if response.status_code != 200:
            print(f"Login failed with status {response.status_code}")
            print(f"Response: {response.text}")
        
        assert response.status_code == 200
        return response.json()["access_token"]
    
    def get_auth_headers(self) -> Dict[str, str]:
        """Get authorization headers"""
        token = self.get_auth_token()
        return {"Authorization": f"Bearer {token}"}

    # ========================================================================
    # QUESTION CRUD TESTS
    # ========================================================================
    
    def test_create_question_success(self):
        """Test 1: Create question successfully"""
        headers = self.get_auth_headers()
        
        # Use the correct subject_id
        test_question = TEST_QUESTION.copy()
        test_question["subject_id"] = self.subject_id
        
        response = client.post(
            "/api/v1/questions/",
            json=test_question,
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "id" in data
        assert "chromadb_id" in data
        assert data["text"] == test_question["text"]
        assert data["type"] == test_question["type"]
        assert data["difficulty"] == test_question["difficulty"]
        assert data["subject_id"] == test_question["subject_id"]
        assert data["marks"] == test_question["marks"]
        assert data["is_active"] is True
        assert data["created_by"] == self.user_id
        
        print("✅ Test 1 PASSED: Create question successfully")
        return data["id"]
    
    def test_get_question_success(self):
        """Test 2: Get question by ID"""
        # First create a question
        question_id = self.test_create_question_success()
        headers = self.get_auth_headers()
        
        response = client.get(
            f"/api/v1/questions/{question_id}",
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["id"] == question_id
        assert data["text"] == TEST_QUESTION["text"]
        assert data["subject_name"] == TEST_SUBJECT["name"]
        
        print("✅ Test 2 PASSED: Get question by ID")
    
    def test_list_questions_success(self):
        """Test 3: List questions with pagination"""
        headers = self.get_auth_headers()
        
        response = client.get(
            "/api/v1/questions/?page=1&per_page=10",
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify pagination structure
        assert "questions" in data
        assert "total" in data
        assert "page" in data
        assert "pages" in data
        assert "has_next" in data
        assert "has_prev" in data
        
        assert isinstance(data["questions"], list)
        assert data["page"] == 1
        assert data["total"] >= 0
        
        print("✅ Test 3 PASSED: List questions with pagination")
    
    def test_update_question_success(self):
        """Test 4: Update question"""
        # Create a question first
        question_id = self.test_create_question_success()
        headers = self.get_auth_headers()
        
        update_data = {
            "text": "Updated: What is the time complexity of binary search?",
            "marks": 3,
            "difficulty": "hard"
        }
        
        response = client.put(
            f"/api/v1/questions/{question_id}",
            json=update_data,
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["text"] == update_data["text"]
        assert data["marks"] == update_data["marks"]
        assert data["difficulty"] == update_data["difficulty"]
        
        print("✅ Test 4 PASSED: Update question")
    
    def test_delete_question_success(self):
        """Test 5: Delete question (soft delete)"""
        # Create a question first
        question_id = self.test_create_question_success()
        headers = self.get_auth_headers()
        
        response = client.delete(
            f"/api/v1/questions/{question_id}",
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["message"] == "Question deleted successfully"
        assert data["success"] is True
        
        # Verify question is no longer accessible
        response = client.get(
            f"/api/v1/questions/{question_id}",
            headers=headers
        )
        assert response.status_code == 404
        
        print("✅ Test 5 PASSED: Delete question")

    # ========================================================================
    # SEARCH AND FILTER TESTS
    # ========================================================================
    
    def test_search_questions_by_subject(self):
        """Test 6: Search questions by subject"""
        headers = self.get_auth_headers()
        
        response = client.get(
            f"/api/v1/questions/?subject_id={self.subject_id}",
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # All questions should belong to the specified subject
        for question in data["questions"]:
            assert question["subject_id"] == self.subject_id
        
        print("✅ Test 6 PASSED: Search questions by subject")
    
    def test_search_questions_by_type(self):
        """Test 7: Search questions by type"""
        headers = self.get_auth_headers()
        
        response = client.get(
            "/api/v1/questions/?type=mcq",
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # All questions should be MCQ type
        for question in data["questions"]:
            assert question["type"] == "mcq"
        
        print("✅ Test 7 PASSED: Search questions by type")
    
    def test_search_questions_by_difficulty(self):
        """Test 8: Search questions by difficulty"""
        headers = self.get_auth_headers()
        
        response = client.get(
            "/api/v1/questions/?difficulty=medium",
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # All questions should be medium difficulty
        for question in data["questions"]:
            assert question["difficulty"] == "medium"
        
        print("✅ Test 8 PASSED: Search questions by difficulty")
    
    def test_advanced_search_questions(self):
        """Test 9: Advanced search with multiple filters"""
        headers = self.get_auth_headers()
        
        search_data = {
            "query": "complexity algorithm",
            "subject_id": self.subject_id,
            "type": "mcq",
            "difficulty": "medium",
            "limit": 20,
            "offset": 0
        }
        
        response = client.post(
            "/api/v1/questions/search",
            json=search_data,
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "questions" in data
        assert "total" in data
        assert isinstance(data["questions"], list)
        
        print("✅ Test 9 PASSED: Advanced search with multiple filters")

    # ========================================================================
    # FILE UPLOAD TESTS
    # ========================================================================
    
    def test_upload_csv_questions(self):
        """Test 10: Upload questions from CSV file"""
        headers = self.get_auth_headers()
        
        # Create CSV content
        csv_content = """text,type,difficulty,topic,correct_answer,options,marks
"What is O(1) complexity?",mcq,easy,"Algorithms","Constant time","O(1),O(n),O(log n),O(n^2)",1
"Explain binary tree",short_answer,medium,"Data Structures","A tree with at most two children","",2
"True or False: Stack is LIFO",true_false,easy,"Data Structures","True","True,False",1"""
        
        # Create file-like object
        csv_file = io.StringIO(csv_content)
        files = {
            "file": ("questions.csv", csv_file.getvalue(), "text/csv")
        }
        data = {
            "subject_id": str(self.subject_id),
            "overwrite_subject": "false"
        }
        
        response = client.post(
            "/api/v1/questions/upload",
            files=files,
            data=data,
            headers=headers
        )
        
        assert response.status_code == 200
        result = response.json()
        
        assert result["success"] is True
        assert result["processed_questions"] == 3
        assert result["successful_imports"] >= 0
        assert "filename" in result
        
        print("✅ Test 10 PASSED: Upload questions from CSV file")
    
    def test_upload_json_questions(self):
        """Test 11: Upload questions from JSON file"""
        headers = self.get_auth_headers()
        
        # Create JSON content
        json_questions = [
            {
                "text": "What is a hash table?",
                "type": "short_answer",
                "difficulty": "medium",
                "topic": "Data Structures",
                "correct_answer": "A data structure that maps keys to values",
                "marks": 3
            },
            {
                "text": "Is Python interpreted?",
                "type": "true_false",
                "difficulty": "easy",
                "topic": "Programming Languages",
                "correct_answer": "True",
                "marks": 1
            }
        ]
        
        json_content = json.dumps(json_questions)
        files = {
            "file": ("questions.json", json_content, "application/json")
        }
        data = {
            "subject_id": str(self.subject_id),
            "overwrite_subject": "false"
        }
        
        response = client.post(
            "/api/v1/questions/upload",
            files=files,
            data=data,
            headers=headers
        )
        
        assert response.status_code == 200
        result = response.json()
        
        assert result["success"] is True
        assert result["processed_questions"] == 2
        
        print("✅ Test 11 PASSED: Upload questions from JSON file")
    
    def test_batch_create_questions(self):
        """Test 12: Batch create questions"""
        headers = self.get_auth_headers()
        
        batch_questions = [
            {
                "text": "What is recursion?",
                "type": "short_answer",
                "difficulty": "medium",
                "subject_id": self.subject_id,
                "topic": "Programming Concepts",
                "correct_answer": "A function calling itself",
                "marks": 2
            },
            {
                "text": "Is null pointer dangerous?",
                "type": "true_false",
                "difficulty": "easy",
                "subject_id": self.subject_id,
                "topic": "Programming Concepts",
                "correct_answer": "True",
                "marks": 1
            }
        ]
        
        batch_data = {
            "questions": batch_questions,
            "subject_id": self.subject_id,
            "overwrite_subject": False
        }
        
        response = client.post(
            "/api/v1/questions/batch",
            json=batch_data,
            headers=headers
        )
        
        assert response.status_code == 200
        result = response.json()
        
        assert result["successful_imports"] == 2
        assert result["failed_imports"] == 0
        assert len(result["imported_questions"]) == 2
        
        print("✅ Test 12 PASSED: Batch create questions")

    # ========================================================================
    # STATISTICS AND ANALYTICS TESTS
    # ========================================================================
    
    def test_question_statistics(self):
        """Test 13: Get question statistics"""
        headers = self.get_auth_headers()
        
        response = client.get(
            "/api/v1/questions/stats/overview",
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify statistics structure
        assert "total_questions" in data
        assert "questions_by_type" in data
        assert "questions_by_difficulty" in data
        assert "questions_by_subject" in data
        assert "recent_questions" in data
        
        assert isinstance(data["total_questions"], int)
        assert isinstance(data["questions_by_type"], dict)
        assert isinstance(data["questions_by_difficulty"], dict)
        
        print("✅ Test 13 PASSED: Get question statistics")
    
    def test_subject_specific_statistics(self):
        """Test 14: Get statistics for specific subject"""
        headers = self.get_auth_headers()
        
        response = client.get(
            f"/api/v1/questions/stats/overview?subject_id={self.subject_id}",
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["subject_filter"] == self.subject_id
        assert isinstance(data["total_questions"], int)
        
        print("✅ Test 14 PASSED: Get subject-specific statistics")

    # ========================================================================
    # ERROR HANDLING TESTS
    # ========================================================================
    
    def test_create_question_invalid_subject(self):
        """Test 15: Create question with invalid subject ID"""
        headers = self.get_auth_headers()
        
        invalid_question = TEST_QUESTION.copy()
        invalid_question["subject_id"] = 99999  # Non-existent subject
        
        response = client.post(
            "/api/v1/questions/",
            json=invalid_question,
            headers=headers
        )
        
        assert response.status_code == 404
        assert "Subject not found" in response.json()["detail"]
        
        print("✅ Test 15 PASSED: Handle invalid subject ID")
    
    def test_get_nonexistent_question(self):
        """Test 16: Get non-existent question"""
        headers = self.get_auth_headers()
        
        response = client.get(
            "/api/v1/questions/99999",
            headers=headers
        )
        
        assert response.status_code == 404
        assert "Question not found" in response.json()["detail"]
        
        print("✅ Test 16 PASSED: Handle non-existent question")
    
    def test_unauthorized_access(self):
        """Test 17: Unauthorized access to questions"""
        response = client.get("/api/v1/questions/")
        
        assert response.status_code == 401
        
        print("✅ Test 17 PASSED: Handle unauthorized access")
    
    def test_invalid_file_upload(self):
        """Test 18: Upload invalid file type"""
        headers = self.get_auth_headers()
        
        # Try to upload a text file instead of CSV/JSON/Excel
        files = {
            "file": ("test.txt", "This is not a valid question file", "text/plain")
        }
        data = {
            "subject_id": str(self.subject_id),
            "overwrite_subject": "false"
        }
        
        response = client.post(
            "/api/v1/questions/upload",
            files=files,
            data=data,
            headers=headers
        )
        
        assert response.status_code == 400
        assert "File type not supported" in response.json()["detail"]
        
        print("✅ Test 18 PASSED: Handle invalid file type")


def run_all_tests():
    """Run all Day 3 tests"""
    print("\n" + "="*60)
    print("🚀 STARTING DAY 3 QUESTION MANAGEMENT TESTS")
    print("="*60)
    
    test_instance = TestQuestionManagement()
    test_instance.setup_class()
    
    # Run all tests
    test_methods = [
        method for method in dir(test_instance) 
        if method.startswith('test_') and callable(getattr(test_instance, method))
    ]
    
    passed_tests = 0
    failed_tests = 0
    
    for test_method in test_methods:
        try:
            print(f"\n🧪 Running {test_method}...")
            getattr(test_instance, test_method)()
            passed_tests += 1
        except Exception as e:
            import traceback
            print(f"❌ {test_method} FAILED: {str(e)}")
            print("Full traceback:")
            traceback.print_exc()
            failed_tests += 1
    
    # Print summary
    print("\n" + "="*60)
    print("📊 DAY 3 TEST SUMMARY")
    print("="*60)
    print(f"✅ PASSED: {passed_tests}")
    print(f"❌ FAILED: {failed_tests}")
    print(f"📈 SUCCESS RATE: {(passed_tests/(passed_tests+failed_tests)*100):.1f}%")
    
    if failed_tests == 0:
        print("\n🎉 ALL DAY 3 TESTS PASSED! Question Management System is ready! 🎉")
    else:
        print(f"\n⚠️  {failed_tests} tests failed. Please review and fix issues.")
    
    print("="*60)


if __name__ == "__main__":
    run_all_tests()

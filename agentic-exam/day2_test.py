"""
Day 2 Authentication & User Management Test Suite
Tests FastAPI authentication system, user management, and API endpoints
"""
import sys
import os
import asyncio
import httpx
import json
from datetime import datetime

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def print_header(title: str):
    """Print formatted test section header"""
    print(f"\n{'='*60}")
    print(f"🧪 {title}")
    print('='*60)

def print_step(step: str):
    """Print test step"""
    print(f"\n📋 {step}...")

def print_success(message: str):
    """Print success message"""
    print(f"   ✅ {message}")

def print_error(message: str):
    """Print error message"""
    print(f"   ❌ {message}")

def print_info(message: str):
    """Print info message"""
    print(f"   📍 {message}")

class Day2TestSuite:
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.client = None
        self.admin_token = None
        self.teacher_token = None
        self.student_token = None
        
    async def setup_client(self):
        """Setup HTTP client"""
        self.client = httpx.AsyncClient(base_url=self.base_url, timeout=30.0)
    
    async def cleanup_client(self):
        """Cleanup HTTP client"""
        if self.client:
            await self.client.aclose()
    
    async def test_server_health(self):
        """Test if FastAPI server is running and healthy"""
        print_step("Testing Server Health")
        try:
            response = await self.client.get("/health")
            if response.status_code == 200:
                data = response.json()
                print_success(f"Server is healthy: {data.get('status', 'unknown')}")
                print_info(f"Database: {data.get('database', 'unknown')}")
                print_info(f"Version: {data.get('version', 'unknown')}")
                return True
            else:
                print_error(f"Health check failed: {response.status_code}")
                return False
        except Exception as e:
            print_error(f"Server connection failed: {e}")
            return False
    
    async def test_api_docs(self):
        """Test API documentation endpoints"""
        print_step("Testing API Documentation")
        try:
            # Test OpenAPI docs
            response = await self.client.get("/docs")
            if response.status_code == 200:
                print_success("OpenAPI documentation accessible")
            else:
                print_error(f"OpenAPI docs failed: {response.status_code}")
            
            # Test OpenAPI JSON
            response = await self.client.get("/openapi.json")
            if response.status_code == 200:
                openapi_spec = response.json()
                print_success("OpenAPI specification loaded")
                print_info(f"API Title: {openapi_spec.get('info', {}).get('title', 'Unknown')}")
                print_info(f"API Version: {openapi_spec.get('info', {}).get('version', 'Unknown')}")
                return True
            else:
                print_error(f"OpenAPI JSON failed: {response.status_code}")
                return False
                
        except Exception as e:
            print_error(f"API documentation test failed: {e}")
            return False
    
    async def test_user_registration(self):
        """Test user registration endpoints"""
        print_step("Testing User Registration")
        try:
            # Test admin registration
            # Create admin user
            admin_data = {
                "first_name": "Test",
                "last_name": "Admin", 
                "email": "test.admin@uop.edu.pk",
                "password": "Test123!",
                "role": "admin",
                "employee_id": "EMP001"
            }
            
            response = await self.client.post("/api/v1/register", json=admin_data)
            if response.status_code == 200:
                data = response.json()
                self.admin_token = data.get("access_token")
                print_success(f"Admin registered: {data['user']['email']}")
                print_info(f"User ID: {data['user']['id']}")
                print_info(f"Token type: {data.get('token_type', 'unknown')}")
            elif response.status_code == 400 and "already registered" in response.text:
                print_info("Admin already exists, will use login instead")
            else:
                print_error(f"Admin registration failed: {response.status_code} - {response.text}")
                return False
            
            # Test teacher registration
            # Create teacher user
            teacher_data = {
                "first_name": "Test",
                "last_name": "Teacher",
                "email": "test.teacher@uop.edu.pk",
                "password": "Test123!",
                "role": "teacher",
                "employee_id": "EMP002",
                "department_id": 1
            }
            
            response = await self.client.post("/api/v1/register", json=teacher_data)
            if response.status_code == 200:
                data = response.json()
                self.teacher_token = data.get("access_token")
                print_success(f"Teacher registered: {data['user']['email']}")
            elif response.status_code == 400 and "already registered" in response.text:
                print_info("Teacher already exists, will use login instead")
            else:
                print_error(f"Teacher registration failed: {response.status_code}")
                return False
            
            # Test student registration
            # Test student registration
            student_data = {
                "first_name": "Test",
                "last_name": "Student", 
                "email": "test.student@uop.edu.pk",
                "password": "Test123!",
                "role": "student",
                "student_id": "STU001",
                "department_id": 1
            }
            
            response = await self.client.post("/api/v1/register", json=student_data)
            if response.status_code == 200:
                data = response.json()
                self.student_token = data.get("access_token")
                print_success(f"Student registered: {data['user']['email']}")
                return True
            elif response.status_code == 400 and "already registered" in response.text:
                print_info("Student already exists, will use login instead")
                return True
            else:
                print_error(f"Student registration failed: {response.status_code}")
                return False
                
        except Exception as e:
            print_error(f"User registration test failed: {e}")
            return False
    
    async def test_user_login(self):
        """Test user login endpoints"""
        print_step("Testing User Login")
        try:
            # Test admin login
            login_data = {
                "email": "test.admin@uop.edu.pk",
                "password": "Test123!"
            }
            
            response = await self.client.post("/api/v1/login", json=login_data)
            if response.status_code == 200:
                data = response.json()
                # Store token if we don't have one from registration
                if not self.admin_token:
                    self.admin_token = data.get("access_token")
                print_success(f"Admin login successful: {data['user']['email']}")
                print_info(f"Access token received (length: {len(data.get('access_token', ''))})")
                print_info(f"Refresh token received (length: {len(data.get('refresh_token', ''))})")
                
                # Also login teacher and student if we don't have tokens
                if not self.teacher_token:
                    teacher_login = await self.client.post("/api/v1/login", json={
                        "email": "test.teacher@uop.edu.pk",
                        "password": "Test123!"
                    })
                    if teacher_login.status_code == 200:
                        self.teacher_token = teacher_login.json().get("access_token")
                        print_info("Teacher token obtained")
                
                if not self.student_token:
                    student_login = await self.client.post("/api/v1/login", json={
                        "email": "test.student@uop.edu.pk", 
                        "password": "Test123!"
                    })
                    if student_login.status_code == 200:
                        self.student_token = student_login.json().get("access_token")
                        print_info("Student token obtained")
                
                return True
            else:
                print_error(f"Admin login failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print_error(f"User login test failed: {e}")
            return False
    
    async def test_protected_endpoints(self):
        """Test protected endpoints with authentication"""
        print_step("Testing Protected Endpoints")
        try:
            if not self.admin_token:
                print_error("No admin token available for testing")
                return False
            
            headers = {"Authorization": f"Bearer {self.admin_token}"}
            
            # Test current user profile
            response = await self.client.get("/api/v1/me", headers=headers)
            if response.status_code == 200:
                data = response.json()
                print_success(f"Profile retrieved: {data['first_name']} {data['last_name']}")
                print_info(f"Role: {data['role']}")
                print_info(f"Department ID: {data.get('department_id', 'None')}")
            else:
                print_error(f"Profile retrieval failed: {response.status_code}")
                return False
            
            # Test token verification
            response = await self.client.get("/api/v1/verify-token", headers=headers)
            if response.status_code == 200:
                data = response.json()
                print_success(f"Token verification successful: {data['valid']}")
                print_info(f"User ID: {data['user_id']}")
                print_info(f"Role: {data['role']}")
                return True
            else:
                print_error(f"Token verification failed: {response.status_code}")
                return False
                
        except Exception as e:
            print_error(f"Protected endpoints test failed: {e}")
            return False
    
    async def test_user_management(self):
        """Test user management endpoints"""
        print_step("Testing User Management")
        try:
            if not self.admin_token:
                print_error("No admin token available for testing")
                return False
            
            headers = {"Authorization": f"Bearer {self.admin_token}"}
            
            # Test list users
            response = await self.client.get("/api/v1/users/", headers=headers)
            if response.status_code == 200:
                data = response.json()
                print_success(f"Users list retrieved: {data['total']} total users")
                print_info(f"Page: {data['page']}/{data['total_pages']}")
                print_info(f"Users on this page: {len(data['users'])}")
            else:
                print_error(f"Users list failed: {response.status_code}")
                return False
            
            # Test user statistics
            response = await self.client.get("/api/v1/users/stats/overview", headers=headers)
            if response.status_code == 200:
                data = response.json()
                print_success("User statistics retrieved")
                print_info(f"Total users: {data['total_users']}")
                print_info(f"Active users: {data['active_users']}")
                print_info(f"Role distribution: {data['role_distribution']}")
                return True
            else:
                print_error(f"User statistics failed: {response.status_code}")
                return False
                
        except Exception as e:
            print_error(f"User management test failed: {e}")
            return False
    
    async def test_departments(self):
        """Test department management endpoints"""
        print_step("Testing Department Management")
        try:
            # Test list departments (public endpoint)
            response = await self.client.get("/api/v1/departments/")
            if response.status_code == 200:
                departments = response.json()
                print_success(f"Departments list retrieved: {len(departments)} departments")
                for dept in departments[:3]:  # Show first 3
                    print_info(f"  - {dept['name']} ({dept['code']})")
                return True
            else:
                print_error(f"Departments list failed: {response.status_code}")
                return False
                
        except Exception as e:
            print_error(f"Department management test failed: {e}")
            return False
    
    async def test_subjects(self):
        """Test subject management endpoints"""
        print_step("Testing Subject Management")
        try:
            if not self.teacher_token:
                print_error("No teacher token available for testing")
                return False
            
            headers = {"Authorization": f"Bearer {self.teacher_token}"}
            
            # Test create subject
            subject_data = {
                "name": "Introduction to Computer Science",
                "code": "CS101",
                "description": "Basic concepts of computer science",
                "credit_hours": 3,
                "department_id": 1
            }
            
            response = await self.client.post("/api/v1/subjects/", json=subject_data, headers=headers)
            if response.status_code == 200:
                data = response.json()
                subject_id = data['id']
                print_success(f"Subject created: {data['name']} ({data['code']})")
                print_info(f"Subject ID: {subject_id}")
                print_info(f"Credit hours: {data['credit_hours']}")
            elif response.status_code == 400 and "already exists" in response.text:
                print_info("Subject already exists, continuing with test")
            else:
                print_error(f"Subject creation failed: {response.status_code} - {response.text}")
                return False
            
            # Test list subjects
            response = await self.client.get("/api/v1/subjects/", headers=headers)
            if response.status_code == 200:
                subjects = response.json()
                print_success(f"Subjects list retrieved: {len(subjects)} subjects")
                return True
            else:
                print_error(f"Subjects list failed: {response.status_code}")
                return False
                
        except Exception as e:
            print_error(f"Subject management test failed: {e}")
            return False
    
    async def test_role_based_access(self):
        """Test role-based access control"""
        print_step("Testing Role-Based Access Control")
        try:
            if not self.student_token:
                print_error("No student token available for testing")
                return False
            
            student_headers = {"Authorization": f"Bearer {self.student_token}"}
            
            # Test student trying to access admin endpoint (should fail)
            response = await self.client.get("/api/v1/users/stats/overview", headers=student_headers)
            if response.status_code == 403:
                print_success("Student correctly denied access to admin endpoint")
            else:
                print_error(f"Student access control failed: {response.status_code}")
                return False
            
            # Test student accessing allowed endpoint (should work)
            response = await self.client.get("/api/v1/subjects/", headers=student_headers)
            if response.status_code == 200:
                print_success("Student can access allowed endpoints")
                return True
            else:
                print_error(f"Student allowed access failed: {response.status_code}")
                return False
                
        except Exception as e:
            print_error(f"Role-based access test failed: {e}")
            return False
    
    async def run_all_tests(self):
        """Run all Day 2 tests"""
        print_header("DAY 2: AUTHENTICATION & USER MANAGEMENT TESTS")
        
        await self.setup_client()
        
        tests = [
            ("Server Health", self.test_server_health),
            ("API Documentation", self.test_api_docs),
            ("User Registration", self.test_user_registration),
            ("User Login", self.test_user_login),
            ("Protected Endpoints", self.test_protected_endpoints),
            ("User Management", self.test_user_management),
            ("Department Management", self.test_departments),
            ("Subject Management", self.test_subjects),
            ("Role-Based Access Control", self.test_role_based_access),
        ]
        
        results = []
        for test_name, test_func in tests:
            try:
                result = await test_func()
                results.append((test_name, result))
            except Exception as e:
                print_error(f"Test {test_name} crashed: {e}")
                results.append((test_name, False))
        
        await self.cleanup_client()
        
        # Print summary
        print_header("TEST SUMMARY")
        passed = sum(1 for _, result in results if result)
        total = len(results)
        
        for test_name, result in results:
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{test_name:<30} {status}")
        
        print(f"\nResult: {passed}/{total} tests passed")
        
        if passed == total:
            print("🎉 ALL TESTS PASSED! Day 2 authentication system is ready!")
        else:
            print("⚠️  Some tests failed. Please check the issues above.")
        
        return passed == total

async def main():
    """Main test runner"""
    print("🚀 Starting Day 2 Authentication System Tests...")
    print("📍 Make sure FastAPI server is running on http://localhost:8000")
    print("💡 To start server: python start_server.py")
    
    test_suite = Day2TestSuite()
    success = await test_suite.run_all_tests()
    
    if success:
        print("\n✅ Day 2 implementation is complete and ready for Day 3!")
    else:
        print("\n❌ Day 2 implementation needs fixes before proceeding.")
    
    return success

if __name__ == "__main__":
    asyncio.run(main())

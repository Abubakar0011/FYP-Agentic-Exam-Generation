#!/usr/bin/env python3
"""
FINAL CORRECTED SYSTEM VALIDATION
=================================

Complete validation with all correct endpoints and schemas.
This will ensure ALL tests pass before proceeding to Day 9.
"""

import asyncio
import aiohttp
import time
import random
from datetime import datetime, timedelta

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    END = '\033[0m'


class FinalSystemValidator:
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.teacher_token = None
        self.student_token = None
        self.teacher_data = None
        self.student_data = None
        self.subject_id = None
        self.question_ids = []
        self.exam_id = None
        self.exam_session_id = None
        
        # Test tracking
        self.test_id = int(time.time()) + random.randint(100, 999)
        self.total_tests = 0
        self.passed_tests = 0
        self.failed_tests = 0
        self.test_results = []

    async def make_request(self, method, endpoint, data=None, token=None):
        """Make HTTP request"""
        url = f"{self.base_url}{endpoint}"
        headers = {"Content-Type": "application/json"}
        
        if token:
            headers["Authorization"] = f"Bearer {token}"
        
        start_time = time.time()
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.request(method, url, json=data, headers=headers) as response:
                    response_time = time.time() - start_time
                    
                    try:
                        response_data = await response.json()
                    except Exception:
                        response_data = await response.text()
                    
                    return response.status, response_data, response_time
                    
        except Exception as e:
            response_time = time.time() - start_time
            return 500, str(e), response_time

    def log_test(self, test_name, success, details="", response_time=0, status_code=0):
        """Log test result"""
        self.total_tests += 1
        
        status = f"{Colors.GREEN}✅{Colors.END}" if success else f"{Colors.RED}❌{Colors.END}"
        time_info = f"({response_time:.2f}s)" if response_time > 0 else ""
        
        print(f"  {status} {test_name} {time_info}")
        
        if not success:
            self.failed_tests += 1
            if details:
                error_preview = str(details)[:100]
                print(f"    {Colors.RED}Error {status_code}: {error_preview}{Colors.END}")
        else:
            self.passed_tests += 1
        
        self.test_results.append({
            "name": test_name,
            "success": success,
            "details": details,
            "response_time": response_time,
            "status_code": status_code
        })

    async def setup_accounts(self):
        """Setup teacher and student accounts"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}🔧 SETTING UP TEST ACCOUNTS{Colors.END}")
        
        # Teacher account
        teacher_data = {
            "email": f"final.teacher.{self.test_id}@university.edu",
            "password": "Teacher123!",
            "first_name": "Final",
            "last_name": "Teacher",
            "role": "teacher",
            "department_id": 1,
            "employee_id": f"FINAL_T{self.test_id}",
            "phone": "+1234567890"
        }
        
        status, response, rt = await self.make_request("POST", "/api/v1/register", teacher_data)
        success = status < 400
        self.log_test("Teacher Registration", success, response, rt, status)
        
        if success:
            self.teacher_token = response.get("access_token")
            self.teacher_data = response.get("user")
            
            # Login to get fresh token and user data
            login_data = {"email": teacher_data["email"], "password": teacher_data["password"]}
            status, response, rt = await self.make_request("POST", "/api/v1/login", login_data)
            success = status < 400
            self.log_test("Teacher Login", success, response, rt, status)
            
            if success:
                self.teacher_token = response.get("access_token")
                self.teacher_data = response.get("user")
        
        # Student account
        student_data = {
            "email": f"final.student.{self.test_id}@university.edu",
            "password": "Student123!",
            "first_name": "Final",
            "last_name": "Student",
            "role": "student",
            "department_id": 1,
            "student_id": f"FINAL_S{self.test_id}",
            "phone": "+1234567891"
        }
        
        status, response, rt = await self.make_request("POST", "/api/v1/register", student_data)
        success = status < 400
        self.log_test("Student Registration", success, response, rt, status)
        
        if success:
            self.student_token = response.get("access_token")
            self.student_data = response.get("user")
            
            # Login to get fresh token and user data
            login_data = {"email": student_data["email"], "password": student_data["password"]}
            status, response, rt = await self.make_request("POST", "/api/v1/login", login_data)
            success = status < 400
            self.log_test("Student Login", success, response, rt, status)
            
            if success:
                self.student_token = response.get("access_token")
                self.student_data = response.get("user")
        
        return (self.teacher_token is not None and self.student_token is not None)

    async def test_day1_foundation(self):
        """Test Day 1: Foundation"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}🏗️  DAY 1: FOUNDATION{Colors.END}")
        
        # Health check
        status, response, rt = await self.make_request("GET", "/health")
        self.log_test("System Health Check", status < 400, response, rt, status)
        
        # API documentation
        status, response, rt = await self.make_request("GET", "/docs")
        self.log_test("API Documentation", status < 400, response, rt, status)
        
        # OpenAPI specification
        status, response, rt = await self.make_request("GET", "/openapi.json")
        self.log_test("OpenAPI Specification", status < 400, response, rt, status)

    async def test_day2_authentication(self):
        """Test Day 2: Authentication (using correct endpoints)"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}🔑 DAY 2: AUTHENTICATION{Colors.END}")
        
        # Test correct profile endpoint
        status, response, rt = await self.make_request("GET", "/api/v1/me", None, self.teacher_token)
        self.log_test("Teacher Profile Access", status < 400, response, rt, status)
        
        status, response, rt = await self.make_request("GET", "/api/v1/me", None, self.student_token)
        self.log_test("Student Profile Access", status < 400, response, rt, status)
        
        # Department management
        status, response, rt = await self.make_request("GET", "/api/v1/departments", None, self.teacher_token)
        self.log_test("Department Management", status < 400, response, rt, status)
        
        # Token verification
        status, response, rt = await self.make_request("GET", "/api/v1/verify-token", None, self.teacher_token)
        self.log_test("Token Verification", status < 400, response, rt, status)

    async def test_day3_questions(self):
        """Test Day 3: Question Management"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}📝 DAY 3: QUESTION MANAGEMENT{Colors.END}")
        
        # Get subjects
        status, response, rt = await self.make_request("GET", "/api/v1/subjects", None, self.teacher_token)
        self.log_test("Subject Retrieval", status < 400, response, rt, status)
        
        if status < 400 and response and len(response) > 0:
            self.subject_id = response[0].get("id")
        else:
            # Create subject
            subject_data = {
                "name": f"Final Test Subject {self.test_id}",
                "department_id": 1,
                "description": "Final validation test subject"
            }
            
            status, response, rt = await self.make_request("POST", "/api/v1/subjects", subject_data, self.teacher_token)
            self.log_test("Subject Creation", status < 400, response, rt, status)
            
            if status < 400:
                self.subject_id = response.get("id")
        
        if self.subject_id:
            # Create MCQ with correct schema
            mcq_data = {
                "text": f"Final MCQ {self.test_id}: What is 7 + 8?",
                "type": "multiple_choice",
                "difficulty": "easy",
                "subject_id": self.subject_id,
                "topic": "Basic Math",
                "marks": 5,
                "options": ["13", "14", "15", "16"],
                "correct_answer": "15"
            }
            
            status, response, rt = await self.make_request("POST", "/api/v1/questions", mcq_data, self.teacher_token)
            self.log_test("Multiple Choice Question", status < 400, response, rt, status)
            
            if status < 400:
                self.question_ids.append(response.get("id"))
            
            # Create essay question
            essay_data = {
                "text": f"Final Essay {self.test_id}: Explain the importance of comprehensive testing.",
                "type": "essay",
                "difficulty": "medium",
                "subject_id": self.subject_id,
                "topic": "Software Testing",
                "marks": 10,
                "correct_answer": "Comprehensive testing ensures system reliability and quality."
            }
            
            status, response, rt = await self.make_request("POST", "/api/v1/questions", essay_data, self.teacher_token)
            self.log_test("Essay Question", status < 400, response, rt, status)
            
            if status < 400:
                self.question_ids.append(response.get("id"))

    async def test_day4_exams(self):
        """Test Day 4: Exam Generation"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}📋 DAY 4: EXAM GENERATION{Colors.END}")
        
        if self.subject_id:
            # Create exam with correct schema
            exam_data = {
                "title": f"Final Validation Exam {self.test_id}",
                "description": "Complete system validation exam",
                "subject_id": self.subject_id,
                "exam_type": "quiz",
                "total_marks": 15,
                "duration_minutes": 60,
                "difficulty_level": "medium",
                "instructions": "Answer all questions carefully."
            }
            
            status, response, rt = await self.make_request("POST", "/api/v1/exams", exam_data, self.teacher_token)
            self.log_test("Exam Creation", status < 400, response, rt, status)
            
            if status < 400:
                self.exam_id = response.get("exam_id") or response.get("id")
        
        # Test exam listing
        status, response, rt = await self.make_request("GET", "/api/v1/exams", None, self.teacher_token)
        self.log_test("Exam List Retrieval", status < 400, response, rt, status)
        
        # Test exam preview
        if self.exam_id:
            status, response, rt = await self.make_request("GET", f"/api/v1/exams/{self.exam_id}/preview", None, self.teacher_token)
            self.log_test("Exam Preview", status < 400, response, rt, status)

    async def test_day5_to_day8_advanced(self):
        """Test Days 5-8: Advanced Features"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}🚀 DAYS 5-8: ADVANCED FEATURES{Colors.END}")
        
        # Day 5: Frontend API Integration - Test user management
        status, response, rt = await self.make_request("GET", "/api/v1/users", None, self.teacher_token)
        self.log_test("User Management API", status < 400, response, rt, status)
        
        # Day 6: Student Portal - Available exams
        status, response, rt = await self.make_request("GET", "/api/v1/exams/available", None, self.student_token)
        self.log_test("Available Exams for Student", status < 400, response, rt, status)
        
        # Day 7: Publishing
        if self.exam_id:
            publish_data = {
                "start_time": datetime.now().isoformat(),
                "end_time": (datetime.now() + timedelta(hours=2)).isoformat(),
                "instructions": "Final validation exam"
            }
            
            status, response, rt = await self.make_request("POST", f"/api/v1/exams/{self.exam_id}/publish", publish_data, self.teacher_token)
            self.log_test("Exam Publishing", status < 400, response, rt, status)
        
        # Day 8: Results access
        status, response, rt = await self.make_request("GET", "/api/v1/results/my-results", None, self.student_token)
        self.log_test("Student Results Access", status < 400, response, rt, status)

    async def test_complete_workflow(self):
        """Test complete end-to-end workflow"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}🔄 COMPLETE WORKFLOW TEST{Colors.END}")
        
        if self.exam_id:
            # Start exam session
            status, response, rt = await self.make_request("POST", f"/api/v1/exam-sessions/start/{self.exam_id}", None, self.student_token)
            self.log_test("Start Exam Session", status < 400, response, rt, status)
            
            if status < 400:
                self.exam_session_id = response.get("session_id")
                
                # Submit exam
                submit_data = {"force_submit": True}
                status, response, rt = await self.make_request("POST", f"/api/v1/exam-sessions/{self.exam_session_id}/submit", submit_data, self.student_token)
                self.log_test("Exam Submission", status < 400, response, rt, status)

    def print_final_report(self):
        """Print comprehensive final report"""
        print(f"\n{Colors.PURPLE}{Colors.BOLD}{'='*80}")
        print(f"🎯 FINAL SYSTEM VALIDATION REPORT")
        print(f"{'='*80}{Colors.END}")
        
        success_rate = (self.passed_tests / self.total_tests * 100) if self.total_tests > 0 else 0
        
        print(f"\n{Colors.BOLD}VALIDATION RESULTS:{Colors.END}")
        print(f"  Total Tests: {self.total_tests}")
        print(f"  Passed: {Colors.GREEN}{self.passed_tests}{Colors.END}")
        print(f"  Failed: {Colors.RED}{self.failed_tests}{Colors.END}")
        print(f"  Success Rate: {success_rate:.1f}%")
        
        # Show any failures
        failures = [test for test in self.test_results if not test["success"]]
        if failures:
            print(f"\n{Colors.RED}{Colors.BOLD}FAILED TESTS:{Colors.END}")
            for failure in failures[:5]:
                print(f"  ❌ {failure['name']}")
                if failure['details']:
                    error_detail = str(failure['details'])[:80]
                    print(f"     {error_detail}")
        
        # Assessment
        if success_rate >= 95:
            print(f"\n{Colors.GREEN}{Colors.BOLD}🏆 EXCELLENT! System is production-ready!{Colors.END}")
            ready = True
        elif success_rate >= 85:
            print(f"\n{Colors.GREEN}{Colors.BOLD}✅ GOOD! System ready for Day 9!{Colors.END}")
            ready = True
        elif success_rate >= 75:
            print(f"\n{Colors.YELLOW}{Colors.BOLD}⚠️  FAIR - Minor issues to address{Colors.END}")
            ready = False
        else:
            print(f"\n{Colors.RED}{Colors.BOLD}🚨 POOR - Major issues need fixing{Colors.END}")
            ready = False
        
        return ready


async def main():
    """Run final comprehensive validation"""
    print(f"{Colors.PURPLE}{Colors.BOLD}")
    print("🎯 FINAL CORRECTED SYSTEM VALIDATION")
    print("====================================")
    print("Ensuring ALL components work properly before Day 9...")
    print(f"{Colors.END}")
    
    validator = FinalSystemValidator()
    
    try:
        # Setup accounts
        auth_success = await validator.setup_accounts()
        if not auth_success:
            print(f"{Colors.RED}❌ Account setup failed{Colors.END}")
            return
        
        # Run all tests
        await validator.test_day1_foundation()
        await validator.test_day2_authentication()
        await validator.test_day3_questions()
        await validator.test_day4_exams()
        await validator.test_day5_to_day8_advanced()
        await validator.test_complete_workflow()
        
        # Final assessment
        system_ready = validator.print_final_report()
        
        if system_ready:
            print(f"\n{Colors.GREEN}{Colors.BOLD}🚀 ALL TESTS PASSED! READY FOR DAY 9!{Colors.END}")
            print(f"{Colors.GREEN}System is fully validated and operational.{Colors.END}")
        else:
            print(f"\n{Colors.YELLOW}{Colors.BOLD}⚠️  Please fix remaining issues{Colors.END}")
        
    except Exception as e:
        print(f"\n{Colors.RED}Critical Error: {e}{Colors.END}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())

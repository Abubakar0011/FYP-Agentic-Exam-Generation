#!/usr/bin/env python3
"""
DAY 1-8 CORRECTED COMPREHENSIVE VALIDATION
==========================================

Comprehensive test with correct schemas to ensure all components work properly.
This will fix all identified issues before proceeding to Day 9.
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


class CorrectedSystemValidator:
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.teacher_token = None
        self.student_token = None
        self.teacher_id = None
        self.student_id = None
        self.subject_id = None
        self.question_ids = []
        self.exam_id = None
        self.exam_session_id = None
        
        # Unique test identifier
        self.test_id = int(time.time()) + random.randint(100, 999)
        
        # Test tracking
        self.total_tests = 0
        self.passed_tests = 0
        self.failed_tests = 0
        self.test_results = []

    async def make_request(self, method, endpoint, data=None, token=None):
        """Make HTTP request with comprehensive error handling"""
        url = f"{self.base_url}{endpoint}"
        headers = {"Content-Type": "application/json"}
        
        if token:
            headers["Authorization"] = f"Bearer {token}"
        
        start_time = time.time()
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.request(
                    method, url, json=data, headers=headers
                ) as response:
                    response_time = time.time() - start_time
                    
                    try:
                        response_data = await response.json()
                    except Exception:
                        response_data = await response.text()
                    
                    success = response.status < 400
                    return success, response_data, response_time, response.status
                    
        except Exception as e:
            response_time = time.time() - start_time
            return False, str(e), response_time, 500

    def log_test(self, test_name, success, details="", response_time=0, status_code=0):
        """Log test result with detailed tracking"""
        self.total_tests += 1
        
        status = (f"{Colors.GREEN}✅{Colors.END}" if success 
                 else f"{Colors.RED}❌{Colors.END}")
        time_info = f"({response_time:.2f}s)" if response_time > 0 else ""
        
        print(f"  {status} {test_name} {time_info}")
        
        if not success:
            self.failed_tests += 1
            if details:
                error_preview = str(details)[:120]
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

    async def setup_authentication(self):
        """Set up authentication with proper account management"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}🔐 SETTING UP AUTHENTICATION{Colors.END}")
        
        # Try existing accounts first
        existing_teacher = {"email": "test.teacher@university.edu", "password": "Teacher123!"}
        existing_student = {"email": "test.student@university.edu", "password": "Student123!"}
        
        # Teacher login attempt
        success, response, rt, status = await self.make_request(
            "POST", "/api/v1/login", existing_teacher
        )
        
        if success:
            self.teacher_token = response.get("access_token")
            self.teacher_id = response.get("user_id")
            self.log_test("Teacher Login (Existing)", True, "", rt, status)
        else:
            # Create new teacher account
            teacher_data = {
                "email": f"teacher.corrected.{self.test_id}@university.edu",
                "password": "Teacher123!",
                "first_name": "Corrected",
                "last_name": "Teacher",
                "role": "teacher",
                "department_id": 1,
                "employee_id": f"TCORR{self.test_id}",
                "phone": "+1234567890"
            }
            
            success, response, rt, status = await self.make_request(
                "POST", "/api/v1/register", teacher_data
            )
            
            if success:
                self.teacher_id = response.get("user_id")
                self.log_test("Teacher Registration", True, "", rt, status)
                
                # Login with new account
                login_data = {"email": teacher_data["email"], "password": teacher_data["password"]}
                success, response, rt, status = await self.make_request(
                    "POST", "/api/v1/login", login_data
                )
                
                if success:
                    self.teacher_token = response.get("access_token")
                    self.log_test("Teacher Login (New)", True, "", rt, status)
                else:
                    self.log_test("Teacher Login (New)", False, response, rt, status)
                    return False
            else:
                self.log_test("Teacher Registration", False, response, rt, status)
                return False
        
        # Student login attempt
        success, response, rt, status = await self.make_request(
            "POST", "/api/v1/login", existing_student
        )
        
        if success:
            self.student_token = response.get("access_token")
            self.student_id = response.get("user_id")
            self.log_test("Student Login (Existing)", True, "", rt, status)
        else:
            # Create new student account
            student_data = {
                "email": f"student.corrected.{self.test_id}@university.edu",
                "password": "Student123!",
                "first_name": "Corrected",
                "last_name": "Student",
                "role": "student",
                "department_id": 1,
                "student_id": f"SCORR{self.test_id}",
                "phone": "+1234567891"
            }
            
            success, response, rt, status = await self.make_request(
                "POST", "/api/v1/register", student_data
            )
            
            if success:
                self.student_id = response.get("user_id")
                self.log_test("Student Registration", True, "", rt, status)
                
                # Login with new account
                login_data = {"email": student_data["email"], "password": student_data["password"]}
                success, response, rt, status = await self.make_request(
                    "POST", "/api/v1/login", login_data
                )
                
                if success:
                    self.student_token = response.get("access_token")
                    self.log_test("Student Login (New)", True, "", rt, status)
                else:
                    self.log_test("Student Login (New)", False, response, rt, status)
                    return False
            else:
                self.log_test("Student Registration", False, response, rt, status)
                return False
        
        return (self.teacher_token is not None and self.student_token is not None and
                self.teacher_id is not None and self.student_id is not None)

    async def test_day1_foundation(self):
        """Test Day 1: Database and API Foundation"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}🏗️  DAY 1: FOUNDATION TESTING{Colors.END}")
        
        # Health check
        success, response, rt, status = await self.make_request("GET", "/health")
        self.log_test("System Health Check", success, response, rt, status)
        
        # API documentation
        success, response, rt, status = await self.make_request("GET", "/docs")
        self.log_test("API Documentation", success, response, rt, status)
        
        # OpenAPI specification
        success, response, rt, status = await self.make_request("GET", "/openapi.json")
        self.log_test("OpenAPI Specification", success, response, rt, status)

    async def test_day2_authentication(self):
        """Test Day 2: Authentication System"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}🔑 DAY 2: AUTHENTICATION TESTING{Colors.END}")
        
        # Protected route access
        success, response, rt, status = await self.make_request(
            "GET", "/api/v1/users/profile", None, self.teacher_token
        )
        self.log_test("Protected Route Access", success, response, rt, status)
        
        # Department management
        success, response, rt, status = await self.make_request(
            "GET", "/api/v1/departments", None, self.teacher_token
        )
        self.log_test("Department Management", success, response, rt, status)

    async def test_day3_question_management(self):
        """Test Day 3: Question Management with Correct Schema"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}📝 DAY 3: QUESTION MANAGEMENT TESTING{Colors.END}")
        
        # Get existing subjects
        success, response, rt, status = await self.make_request(
            "GET", "/api/v1/subjects", None, self.teacher_token
        )
        self.log_test("Subject List Retrieval", success, response, rt, status)
        
        if success and response and len(response) > 0:
            self.subject_id = response[0].get("id")
            print(f"    Using existing subject ID: {self.subject_id}")
        else:
            # Create new subject
            subject_data = {
                "name": f"Corrected Test Subject {self.test_id}",
                "department_id": 1,
                "description": "Subject for corrected validation testing"
            }
            
            success, response, rt, status = await self.make_request(
                "POST", "/api/v1/subjects", subject_data, self.teacher_token
            )
            self.log_test("Subject Creation", success, response, rt, status)
            
            if success:
                self.subject_id = response.get("id")
        
        if not self.subject_id:
            print(f"    {Colors.RED}No subject available - skipping question tests{Colors.END}")
            return
        
        # Create Multiple Choice Question with CORRECT schema
        mc_question = {
            "text": f"Corrected MCQ {self.test_id}: What is 5 + 3?",
            "type": "multiple_choice",  # Correct field name from schema
            "difficulty": "easy",
            "subject_id": self.subject_id,
            "topic": "Basic Arithmetic",  # Required field
            "marks": 5,
            "options": ["6", "7", "8", "9"],
            "correct_answer": "8"
        }
        
        success, response, rt, status = await self.make_request(
            "POST", "/api/v1/questions", mc_question, self.teacher_token
        )
        self.log_test("Multiple Choice Question Creation", success, response, rt, status)
        
        if success:
            self.question_ids.append(response.get("id"))
        
        # Create Essay Question with CORRECT schema
        essay_question = {
            "text": f"Corrected Essay {self.test_id}: Explain software testing importance.",
            "type": "essay",
            "difficulty": "medium",
            "subject_id": self.subject_id,
            "topic": "Software Engineering",  # Required field
            "marks": 10,
            "correct_answer": "Software testing ensures quality, reliability, and bug-free applications."
        }
        
        success, response, rt, status = await self.make_request(
            "POST", "/api/v1/questions", essay_question, self.teacher_token
        )
        self.log_test("Essay Question Creation", success, response, rt, status)
        
        if success:
            self.question_ids.append(response.get("id"))
        
        # Search questions by subject
        success, response, rt, status = await self.make_request(
            "GET", f"/api/v1/questions?subject_id={self.subject_id}", None, self.teacher_token
        )
        self.log_test("Question Search by Subject", success, response, rt, status)

    async def test_day4_exam_generation(self):
        """Test Day 4: Exam Generation with Correct Schema"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}📋 DAY 4: EXAM GENERATION TESTING{Colors.END}")
        
        if not self.subject_id:
            print(f"    {Colors.YELLOW}Skipping - No subject available{Colors.END}")
            return
        
        # Create exam with CORRECT schema from exams.py
        exam_data = {
            "title": f"Corrected Test Exam {self.test_id}",
            "description": "Comprehensive validation test exam",
            "subject_id": self.subject_id,
            "exam_type": "quiz",  # Using ExamType enum value
            "total_marks": 15,
            "duration_minutes": 60,
            "difficulty_level": "medium",  # Using DifficultyLevel enum
            "instructions": "Read all questions carefully and provide complete answers."
        }
        
        success, response, rt, status = await self.make_request(
            "POST", "/api/v1/exams", exam_data, self.teacher_token
        )
        self.log_test("Exam Creation", success, response, rt, status)
        
        if success:
            self.exam_id = response.get("exam_id") or response.get("id")
            print(f"    Created exam ID: {self.exam_id}")
        
        # Test exam listing
        success, response, rt, status = await self.make_request(
            "GET", "/api/v1/exams", None, self.teacher_token
        )
        self.log_test("Exam List Retrieval", success, response, rt, status)
        
        # Test exam preview (if exam was created)
        if self.exam_id:
            success, response, rt, status = await self.make_request(
                "GET", f"/api/v1/exams/{self.exam_id}/preview", None, self.teacher_token
            )
            self.log_test("Exam Preview", success, response, rt, status)

    async def test_day5_to_day8_integration(self):
        """Test Days 5-8: Integration and Advanced Features"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}🔗 DAYS 5-8: INTEGRATION TESTING{Colors.END}")
        
        # Day 5: Frontend API Integration
        # User profile endpoint (corrected - no user_id path param)
        success, response, rt, status = await self.make_request(
            "GET", "/api/v1/users/profile", None, self.teacher_token
        )
        self.log_test("User Profile API", success, response, rt, status)
        
        # Day 6: Student Portal
        # Available exams for student
        success, response, rt, status = await self.make_request(
            "GET", "/api/v1/exams/available", None, self.student_token
        )
        self.log_test("Available Exams API", success, response, rt, status)
        
        # Day 7: Publishing and Scheduling
        if self.exam_id:
            # Publish exam for students
            publish_data = {
                "start_time": datetime.now().isoformat(),
                "end_time": (datetime.now() + timedelta(hours=2)).isoformat(),
                "instructions": "Good luck with your exam!"
            }
            
            success, response, rt, status = await self.make_request(
                "POST", f"/api/v1/exams/{self.exam_id}/publish", publish_data, self.teacher_token
            )
            self.log_test("Exam Publishing", success, response, rt, status)
            
            # Check exam status
            success, response, rt, status = await self.make_request(
                "GET", f"/api/v1/exams/{self.exam_id}/status", None, self.teacher_token
            )
            self.log_test("Exam Status Check", success, response, rt, status)
        
        # Day 8: Results Management
        # Student results access
        success, response, rt, status = await self.make_request(
            "GET", "/api/v1/results/my-results", None, self.student_token
        )
        self.log_test("Student Results Access", success, response, rt, status)

    async def test_complete_workflow(self):
        """Test complete end-to-end workflow if possible"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}🔄 COMPLETE WORKFLOW TESTING{Colors.END}")
        
        if not self.exam_id:
            print(f"    {Colors.YELLOW}Skipping workflow - No exam available{Colors.END}")
            return
        
        # Start exam session
        success, response, rt, status = await self.make_request(
            "POST", f"/api/v1/exam-sessions/start/{self.exam_id}", None, self.student_token
        )
        self.log_test("Start Exam Session", success, response, rt, status)
        
        if success:
            self.exam_session_id = response.get("session_id")
            print(f"    Started exam session: {self.exam_session_id}")
            
            # Submit exam
            submit_data = {"force_submit": True}
            success, response, rt, status = await self.make_request(
                "POST", f"/api/v1/exam-sessions/{self.exam_session_id}/submit", 
                submit_data, self.student_token
            )
            self.log_test("Exam Submission", success, response, rt, status)

    def print_final_assessment(self):
        """Print comprehensive final assessment"""
        print(f"\n{Colors.PURPLE}{Colors.BOLD}{'='*80}")
        print(f"🎯 CORRECTED SYSTEM VALIDATION FINAL REPORT")
        print(f"{'='*80}{Colors.END}")
        
        success_rate = (self.passed_tests / self.total_tests * 100) if self.total_tests > 0 else 0
        
        print(f"\n{Colors.BOLD}COMPREHENSIVE TEST RESULTS:{Colors.END}")
        print(f"  Total Tests Executed: {self.total_tests}")
        print(f"  Passed: {Colors.GREEN}{self.passed_tests}{Colors.END}")
        print(f"  Failed: {Colors.RED}{self.failed_tests}{Colors.END}")
        print(f"  Success Rate: {success_rate:.1f}%")
        
        # Show critical failures
        critical_failures = [
            test for test in self.test_results 
            if not test["success"] and any(keyword in test["name"].lower() 
            for keyword in ["authentication", "registration", "login", "health"])
        ]
        
        if critical_failures:
            print(f"\n{Colors.RED}{Colors.BOLD}CRITICAL FAILURES:{Colors.END}")
            for failure in critical_failures:
                print(f"  ❌ {failure['name']}")
                if failure['details']:
                    error_detail = str(failure['details'])[:100]
                    print(f"     {error_detail}")
        
        # Show schema-related failures
        schema_failures = [
            test for test in self.test_results 
            if not test["success"] and test["status_code"] == 422
        ]
        
        if schema_failures:
            print(f"\n{Colors.YELLOW}{Colors.BOLD}SCHEMA VALIDATION FAILURES:{Colors.END}")
            for failure in schema_failures:
                print(f"  ❌ {failure['name']}")
        
        # Overall system assessment
        if success_rate >= 90:
            system_status = f"{Colors.GREEN}EXCELLENT - Ready for Production{Colors.END}"
            recommendation = f"{Colors.GREEN}✅ All systems operational! Proceed to Day 9 with confidence.{Colors.END}"
        elif success_rate >= 80:
            system_status = f"{Colors.GREEN}GOOD - Minor Issues{Colors.END}"
            recommendation = f"{Colors.YELLOW}⚠️  Address minor issues, then proceed to Day 9.{Colors.END}"
        elif success_rate >= 70:
            system_status = f"{Colors.YELLOW}FAIR - Some Problems{Colors.END}"
            recommendation = f"{Colors.YELLOW}🔧 Fix identified issues before Day 9 testing.{Colors.END}"
        else:
            system_status = f"{Colors.RED}POOR - Major Issues{Colors.END}"
            recommendation = f"{Colors.RED}🚨 Significant problems require attention before proceeding.{Colors.END}"
        
        print(f"\n{Colors.BOLD}SYSTEM STATUS: {system_status}")
        print(f"\nRECOMMENDATION: {recommendation}")
        
        return success_rate >= 80


async def main():
    """Run corrected comprehensive validation"""
    print(f"{Colors.PURPLE}{Colors.BOLD}")
    print("🎯 CORRECTED DAY 1-8 COMPREHENSIVE VALIDATION")
    print("==============================================")
    print("Testing all components with corrected schemas and proper validation...")
    print(f"{Colors.END}")
    
    validator = CorrectedSystemValidator()
    
    try:
        # Setup authentication
        auth_success = await validator.setup_authentication()
        if not auth_success:
            print(f"{Colors.RED}❌ Authentication setup failed - cannot proceed{Colors.END}")
            return
        
        # Run comprehensive testing
        await validator.test_day1_foundation()
        await validator.test_day2_authentication()
        await validator.test_day3_question_management()
        await validator.test_day4_exam_generation()
        await validator.test_day5_to_day8_integration()
        await validator.test_complete_workflow()
        
        # Generate final assessment
        system_ready = validator.print_final_assessment()
        
        if system_ready:
            print(f"\n{Colors.GREEN}{Colors.BOLD}🚀 SYSTEM VALIDATED! READY FOR DAY 9!{Colors.END}")
            print(f"{Colors.GREEN}All critical components are working properly.{Colors.END}")
        else:
            print(f"\n{Colors.YELLOW}{Colors.BOLD}⚠️  Please address identified issues{Colors.END}")
        
    except Exception as e:
        print(f"\n{Colors.RED}Critical Error: {e}{Colors.END}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())

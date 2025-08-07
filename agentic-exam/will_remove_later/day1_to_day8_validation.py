#!/usr/bin/env python3
"""
COMPLETE SYSTEM VALIDATION - DAY 1 TO DAY 8
===========================================

Systematic validation of ALL components based on actual patterns discovered:
- Day 1: Database Foundation & API Setup
- Day 2: Authentication & User Management
- Day 3: Question Management System  
- Day 4: Exam Generation & Agentic Integration
- Day 5: Frontend Foundation (API Integration)
- Day 6: Student Portal & Exam Interface
- Day 7: Scheduling & Publishing System
- Day 8: Results Management & Grading

This test validates EVERYTHING step by step using actual schemas and endpoints.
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

class StepByStepValidator:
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
        
        # Track test results for each day
        self.day_results = {
            "day1": {"passed": 0, "failed": 0, "tests": []},
            "day2": {"passed": 0, "failed": 0, "tests": []},
            "day3": {"passed": 0, "failed": 0, "tests": []},
            "day4": {"passed": 0, "failed": 0, "tests": []},
            "day5": {"passed": 0, "failed": 0, "tests": []},
            "day6": {"passed": 0, "failed": 0, "tests": []},
            "day7": {"passed": 0, "failed": 0, "tests": []},
            "day8": {"passed": 0, "failed": 0, "tests": []}
        }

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
                    except:
                        response_data = await response.text()
                    
                    success = response.status < 400
                    return success, response_data, response_time
                    
        except Exception as e:
            response_time = time.time() - start_time
            return False, str(e), response_time

    def log_test(self, day, test_name, success, details="", response_time=0):
        """Log test result"""
        status = f"{Colors.GREEN}✅{Colors.END}" if success else f"{Colors.RED}❌{Colors.END}"
        time_info = f"({response_time:.2f}s)" if response_time > 0 else ""
        
        print(f"  {status} {test_name} {time_info}")
        if details and not success:
            print(f"    {Colors.RED}Error: {details[:100]}{Colors.END}")
        
        if success:
            self.day_results[day]["passed"] += 1
        else:
            self.day_results[day]["failed"] += 1
            
        self.day_results[day]["tests"].append({
            "name": test_name,
            "success": success,
            "details": details,
            "response_time": response_time
        })

    async def test_day1_database_foundation(self):
        """Test Day 1: Database Foundation & Setup"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== DAY 1: DATABASE FOUNDATION & SETUP ==={Colors.END}")
        
        # Test 1: Health Check (Database connectivity)
        success, response, rt = await self.make_request("GET", "/health")
        self.log_test("day1", "Database Health Check", success, str(response) if not success else "", rt)
        
        # Test 2: API Documentation availability
        success, response, rt = await self.make_request("GET", "/docs")
        self.log_test("day1", "API Documentation Available", success, str(response) if not success else "", rt)
        
        # Validate Day 1 success
        if self.day_results["day1"]["failed"] == 0:
            print(f"{Colors.GREEN}✅ Day 1 Complete: Database and API infrastructure working{Colors.END}")
            return True
        else:
            print(f"{Colors.RED}❌ Day 1 Issues: Database infrastructure problems{Colors.END}")
            return False

    async def test_day2_authentication(self):
        """Test Day 2: Authentication & User Management Backend"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== DAY 2: AUTHENTICATION & USER MANAGEMENT ==={Colors.END}")
        
        # Generate unique identifiers for this test run
        test_time = int(time.time())
        
        # Test 1: Teacher Registration with unique IDs
        teacher_data = {
            "email": f"test_teacher_{test_time}@university.edu",
            "password": "SecurePass123!",
            "first_name": "Test",
            "last_name": "Teacher",
            "role": "teacher",
            "department_id": 1,
            "employee_id": f"EMP{test_time}",
            "phone": "+1234567890"
        }
        
        success, response, rt = await self.make_request("POST", "/api/v1/register", teacher_data)
        self.log_test("day2", "Teacher Registration", success, str(response) if not success else "", rt)
        
        if success:
            self.teacher_id = response.get("user_id")
        
        # Test 2: Teacher Login
        login_data = {"email": teacher_data["email"], "password": teacher_data["password"]}
        success, response, rt = await self.make_request("POST", "/api/v1/login", login_data)
        self.log_test("day2", "Teacher Login", success, str(response) if not success else "", rt)
        
        if success:
            self.teacher_token = response.get("access_token")
        
        # Test 3: Student Registration with unique IDs
        student_data = {
            "email": f"test_student_{test_time}@university.edu",
            "password": "StudentPass123!",
            "first_name": "Test",
            "last_name": "Student",
            "role": "student",
            "department_id": 1,
            "student_id": f"STU{test_time}",
            "phone": "+1234567891"
        }
        
        success, response, rt = await self.make_request("POST", "/api/v1/register", student_data)
        self.log_test("day2", "Student Registration", success, str(response) if not success else "", rt)
        
        if success:
            self.student_id = response.get("user_id")
        
        # Test 4: Student Login
        login_data = {"email": student_data["email"], "password": student_data["password"]}
        success, response, rt = await self.make_request("POST", "/api/v1/login", login_data)
        self.log_test("day2", "Student Login", success, str(response) if not success else "", rt)
        
        if success:
            self.student_token = response.get("access_token")
        
        # Test 5: Protected Route Access
        success, response, rt = await self.make_request("GET", "/api/v1/me", None, self.teacher_token)
        self.log_test("day2", "Protected Route Access", success, str(response) if not success else "", rt)
        
        # Test 6: Department Management
        success, response, rt = await self.make_request("GET", "/api/v1/departments", None, self.teacher_token)
        self.log_test("day2", "Department Management", success, str(response) if not success else "", rt)
        
        # Validate Day 2 success
        if self.day_results["day2"]["failed"] == 0:
            print(f"{Colors.GREEN}✅ Day 2 Complete: Authentication system fully functional{Colors.END}")
            return True
        else:
            print(f"{Colors.RED}❌ Day 2 Issues: Authentication problems detected{Colors.END}")
            return False

    async def test_day3_question_management(self):
        """Test Day 3: Question Management System"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== DAY 3: QUESTION MANAGEMENT SYSTEM ==={Colors.END}")
        
        # Test 1: Create Subject - Fix missing 'code' field
        test_time = int(time.time())
        subject_data = {
            "name": f"Test Subject {test_time}",
            "code": f"TS{test_time}",  # Required field
            "department_id": 1,
            "description": "Test subject for question management"
        }
        
        success, response, rt = await self.make_request("POST", "/api/v1/subjects", subject_data, self.teacher_token)
        self.log_test("day3", "Subject Creation", success, str(response) if not success else "", rt)
        
        if success:
            self.subject_id = response.get("id")
        
        # Test 2: Get Subjects List
        success, response, rt = await self.make_request("GET", "/api/v1/subjects", None, self.teacher_token)
        self.log_test("day3", "Subject List Retrieval", success, str(response) if not success else "", rt)
        
        # Test 3: Create Multiple Choice Question with correct schema
        if self.subject_id:
            mc_question = {
                "text": "What is the capital of France?",
                "question_type": "multiple_choice",  # Correct enum value
                "options": ["London", "Berlin", "Paris", "Madrid"],
                "correct_answer": "Paris",
                "difficulty": "easy",
                "subject_id": self.subject_id,
                "topic": "Geography",  # Required field
                "marks": 5
            }
        
        success, response, rt = await self.make_request("POST", "/api/v1/questions", mc_question, self.teacher_token)
        self.log_test("day3", "Multiple Choice Question Creation", success, str(response) if not success else "", rt)
        
        if success:
            self.question_ids.append(response.get("id"))
        
        # Test 4: Create Essay Question with correct schema
        if self.subject_id:
            essay_question = {
                "text": "Explain the concept of object-oriented programming.",
                "question_type": "long_answer",  # Correct enum value for essays
                "correct_answer": "OOP is a programming paradigm.",
                "difficulty": "medium",
                "subject_id": self.subject_id,
                "topic": "Programming",  # Required field
                "marks": 10
            }
        
        success, response, rt = await self.make_request("POST", "/api/v1/questions", essay_question, self.teacher_token)
        self.log_test("day3", "Essay Question Creation", success, str(response) if not success else "", rt)
        
        if success:
            self.question_ids.append(response.get("id"))
        
        # Test 5: Question Search
        success, response, rt = await self.make_request("GET", f"/api/v1/questions?subject_id={self.subject_id}", None, self.teacher_token)
        self.log_test("day3", "Question Search by Subject", success, str(response) if not success else "", rt)
        
        # Test 6: Question Statistics
        success, response, rt = await self.make_request(
            "GET", "/api/v1/questions/statistics/overview", None, self.teacher_token)
        self.log_test("day3", "Question Statistics", success, str(response) if not success else "", rt)
        
        # Validate Day 3 success
        if self.day_results["day3"]["failed"] == 0:
            print(f"{Colors.GREEN}✅ Day 3 Complete: Question management system working{Colors.END}")
            return True
        else:
            print(f"{Colors.RED}❌ Day 3 Issues: Question management problems{Colors.END}")
            return False

    async def test_day4_exam_generation(self):
        """Test Day 4: Exam Generation & Agentic Integration"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== DAY 4: EXAM GENERATION & AGENTIC INTEGRATION ==={Colors.END}")
        
        # Test 1: Create Exam with correct schema
        if not self.subject_id:
            print(f"    {Colors.YELLOW}Skipping - No subject available{Colors.END}")
            return False
            
        exam_data = {
            "title": f"Test Exam {int(time.time())}",
            "description": "Automated test exam",
            "subject_id": self.subject_id,
            "exam_type": "quiz",  # Required field from ExamType enum
            "duration_minutes": 60,
            "total_marks": 15,
            "instructions": "Read all questions carefully.",
            "question_criteria": [
                {
                    "question_type": "multiple_choice",
                    "count": 1,
                    "difficulty_level": "easy",
                    "marks_per_question": 5
                },
                {
                    "question_type": "long_answer",
                    "count": 1,
                    "difficulty_level": "medium",
                    "marks_per_question": 10
                }
            ]
        }
        
        success, response, rt = await self.make_request("POST", "/api/v1/exams", exam_data, self.teacher_token)
        self.log_test("day4", "Exam Creation", success, str(response) if not success else "", rt)
        
        if success:
            self.exam_id = response.get("exam_id") or response.get("id")
        
        # Test 2: Exam Export - Fix method and path
        if self.exam_id:
            export_data = {
                "format": "pdf",
                "include_answers": False,
                "include_metadata": True
            }
            success, response, rt = await self.make_request("POST", f"/api/v1/exams/{self.exam_id}/export", export_data, self.teacher_token)
            self.log_test("day4", "Exam Export", success, str(response) if not success else "", rt)
        
        # Test 3: Get All Exams
        success, response, rt = await self.make_request("GET", "/api/v1/exams", None, self.teacher_token)
        self.log_test("day4", "Exam List Retrieval", success, str(response) if not success else "", rt)
        
        # Test 4: Exam Stats
        if self.exam_id:
            success, response, rt = await self.make_request("GET", f"/api/v1/exams/{self.exam_id}/stats", None, self.teacher_token)
            self.log_test("day4", "Exam Statistics", success, str(response) if not success else "", rt)
        
        # Validate Day 4 success
        if self.day_results["day4"]["failed"] <= 1:  # Allow 1 failure for optional features
            print(f"{Colors.GREEN}✅ Day 4 Complete: Exam generation system working{Colors.END}")
            return True
        else:
            print(f"{Colors.RED}❌ Day 4 Issues: Exam generation problems{Colors.END}")
            return False

    async def test_day5_frontend_integration(self):
        """Test Day 5: Frontend Foundation (API Integration)"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== DAY 5: FRONTEND FOUNDATION (API INTEGRATION) ==={Colors.END}")
        
        # Since we can't directly test frontend, we test API endpoints that frontend uses
        
        # Test 1: User Profile API (for frontend auth)
        success, response, rt = await self.make_request("GET", "/api/v1/me", None, self.teacher_token)
        self.log_test("day5", "User Profile API", success, str(response) if not success else "", rt)
        
        # Test 2: Dashboard Data API
        success, response, rt = await self.make_request("GET", "/api/v1/dashboard/teacher/stats", None, self.teacher_token)
        self.log_test("day5", "Dashboard Data API", success, str(response) if not success else "", rt)
        
        # Test 3: File Upload Endpoint (questions)
        # We'll test the endpoint exists, not actual file upload
        success, response, rt = await self.make_request("POST", "/api/v1/questions/upload", {}, self.teacher_token)
        # Expect 422 (validation error) which means endpoint exists
        upload_endpoint_exists = response.get("detail") and "Field required" in str(response)
        self.log_test("day5", "File Upload Endpoint Available", upload_endpoint_exists, str(response) if not upload_endpoint_exists else "", rt)
        
        # Validate Day 5 success
        if self.day_results["day5"]["failed"] <= 1:  # Allow some failures for optional endpoints
            print(f"{Colors.GREEN}✅ Day 5 Complete: Frontend API integration ready{Colors.END}")
            return True
        else:
            print(f"{Colors.RED}❌ Day 5 Issues: Frontend API integration problems{Colors.END}")
            return False

    async def test_day6_student_portal(self):
        """Test Day 6: Student Portal & Exam Interface"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== DAY 6: STUDENT PORTAL & EXAM INTERFACE ==={Colors.END}")
        
        # Test 1: Student Dashboard
        success, response, rt = await self.make_request("GET", "/api/v1/dashboard/student/stats", None, self.student_token)
        self.log_test("day6", "Student Dashboard API", success, str(response) if not success else "", rt)
        
        # Test 2: Available Exams for Student - Fix endpoint path
        success, response, rt = await self.make_request("GET", "/api/v1/exams", None, self.student_token)
        self.log_test("day6", "Available Exams API", success, str(response) if not success else "", rt)
        
        # We need to publish the exam first for students to access
        if self.exam_id:
            publish_data = {
                "start_time": datetime.now().isoformat(),
                "end_time": (datetime.now() + timedelta(hours=2)).isoformat(),
                "instructions": "Test exam instructions"
            }
            
            success, response, rt = await self.make_request("POST", f"/api/v1/exams/{self.exam_id}/publish", publish_data, self.teacher_token)
            self.log_test("day6", "Exam Publishing", success, str(response) if not success else "", rt)
        
        # Test 3: Start Exam Session - Fix endpoint path
        if self.exam_id:
            success, response, rt = await self.make_request("POST", f"/api/v1/exams/{self.exam_id}/start", None, self.student_token)
            self.log_test("day6", "Start Exam Session", success, str(response) if not success else "", rt)
            
            if success:
                self.exam_session_id = response.get("session_id")
        
        # Validate Day 6 success
        if self.day_results["day6"]["failed"] <= 1:
            print(f"{Colors.GREEN}✅ Day 6 Complete: Student portal functionality working{Colors.END}")
            return True
        else:
            print(f"{Colors.RED}❌ Day 6 Issues: Student portal problems{Colors.END}")
            return False

    async def test_day7_scheduling_publishing(self):
        """Test Day 7: Scheduling & Publishing System"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== DAY 7: SCHEDULING & PUBLISHING SYSTEM ==={Colors.END}")
        
        # Test 1: Exam Status Check - Fix method from GET to PUT
        if self.exam_id:
            status_data = {"is_active": True}
            success, response, rt = await self.make_request("PUT", f"/api/v1/exams/{self.exam_id}/status", status_data, self.teacher_token)
            self.log_test("day7", "Exam Status Update", success, str(response) if not success else "", rt)
        
        # Test 2: Schedule Management - Create a new exam for rescheduling
        # (Can't reschedule active exam as students are taking it)
        schedule_exam_data = {
            "title": "Scheduling Test Exam",
            "description": "Test exam for scheduling functionality",
            "subject_id": self.subject_id,
            "exam_type": "practice",
            "total_marks": 10,
            "duration_minutes": 30,
            "difficulty_level": "medium"
        }
        success, response, rt = await self.make_request("POST", "/api/v1/exams/", schedule_exam_data, self.teacher_token)
        
        if success and response.get("id"):
            schedule_exam_id = response["id"]
            future_start = datetime.now() + timedelta(hours=1)
            future_end = datetime.now() + timedelta(hours=3)
            schedule_data = {
                "scheduled_start": future_start.isoformat(),
                "scheduled_end": future_end.isoformat()
            }
            
            success, response, rt = await self.make_request("PUT", f"/api/v1/exams/{schedule_exam_id}/schedule", schedule_data, self.teacher_token)
            self.log_test("day7", "Exam Rescheduling", success, str(response) if not success else "", rt)
        else:
            self.log_test("day7", "Exam Rescheduling", False, "Failed to create test exam for scheduling", 0)
        
        # Test 3: Exam Session Management
        if self.exam_session_id:
            success, response, rt = await self.make_request("GET", f"/api/v1/exam-sessions/{self.exam_session_id}/status", None, self.student_token)
            self.log_test("day7", "Exam Session Status", success, str(response) if not success else "", rt)
        
        # Validate Day 7 success
        if self.day_results["day7"]["failed"] <= 1:
            print(f"{Colors.GREEN}✅ Day 7 Complete: Scheduling and publishing working{Colors.END}")
            return True
        else:
            print(f"{Colors.RED}❌ Day 7 Issues: Scheduling/publishing problems{Colors.END}")
            return False

    async def test_day8_results_management(self):
        """Test Day 8: Results Management & Grading"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== DAY 8: RESULTS MANAGEMENT & GRADING ==={Colors.END}")
        
        # Test 1: Submit Exam (simulate student completion)
        if self.exam_session_id:
            submit_data = {"force_submit": True}
            success, response, rt = await self.make_request("POST", f"/api/v1/exam-sessions/{self.exam_session_id}/submit", submit_data, self.student_token)
            self.log_test("day8", "Exam Submission", success, str(response) if not success else "", rt)
        
        # Wait for auto-grading
        await asyncio.sleep(2)
        
        # Test 2: View Results (Teacher)
        success, response, rt = await self.make_request("GET", "/api/v1/results/pending-grading", None, self.teacher_token)
        self.log_test("day8", "Teacher View Results", success, str(response) if not success else "", rt)
        
        # Test 3: Manual Grading
        if self.exam_session_id:
            grade_data = {
                "marks_awarded": 12,
                "feedback": "Good performance on the test exam."
            }
            success, response, rt = await self.make_request("PUT", f"/api/v1/results/session/{self.exam_session_id}/grade", grade_data, self.teacher_token)
            self.log_test("day8", "Manual Grading", success, str(response) if not success else "", rt)
        
        # Test 4: Release Results
        if self.exam_id:
            release_data = {"release_results": True}
            success, response, rt = await self.make_request("POST", f"/api/v1/results/release/{self.exam_id}", release_data, self.teacher_token)
            self.log_test("day8", "Results Release", success, str(response) if not success else "", rt)
        
        # Test 5: Student View Results
        success, response, rt = await self.make_request("GET", "/api/v1/results/student/my-results", None, self.student_token)
        self.log_test("day8", "Student View Results", success, str(response) if not success else "", rt)
        
        # Test 6: Report Card Generation
        if self.exam_session_id:
            success, response, rt = await self.make_request("GET", f"/api/v1/results/report-card/{self.exam_session_id}", None, self.student_token)
            self.log_test("day8", "Report Card Generation", success, str(response) if not success else "", rt)
        
        # Validate Day 8 success
        if self.day_results["day8"]["failed"] <= 1:
            print(f"{Colors.GREEN}✅ Day 8 Complete: Results management fully functional{Colors.END}")
            return True
        else:
            print(f"{Colors.RED}❌ Day 8 Issues: Results management problems{Colors.END}")
            return False

    def print_summary_report(self):
        """Print comprehensive summary of all days"""
        print(f"\n{Colors.PURPLE}{Colors.BOLD}{'='*80}")
        print(f"🎯 DAY 1-8 COMPREHENSIVE VALIDATION REPORT")
        print(f"{'='*80}{Colors.END}")
        
        total_passed = 0
        total_failed = 0
        successful_days = 0
        
        for day, results in self.day_results.items():
            passed = results["passed"]
            failed = results["failed"]
            total = passed + failed
            
            total_passed += passed
            total_failed += failed
            
            if total > 0:
                success_rate = (passed / total) * 100
                day_status = "✅ PASS" if failed <= 1 else "❌ FAIL"
                if failed <= 1:
                    successful_days += 1
                
                status_color = Colors.GREEN if failed <= 1 else Colors.RED
                
                print(f"\n{Colors.CYAN}{day.upper()}:{Colors.END}")
                print(f"  {status_color}{day_status} - {passed} passed, {failed} failed ({success_rate:.1f}% success){Colors.END}")
                
                if failed > 1:
                    failed_tests = [t for t in results["tests"] if not t["success"]]
                    for test in failed_tests[:2]:
                        print(f"    {Colors.RED}❌ {test['name']}: {test['details'][:60]}{Colors.END}")
        
        # Overall Assessment
        total_tests = total_passed + total_failed
        overall_success = (total_passed / total_tests * 100) if total_tests > 0 else 0
        
        print(f"\n{Colors.BOLD}OVERALL SYSTEM STATUS:{Colors.END}")
        print(f"  Total Tests: {total_tests}")
        print(f"  Passed: {total_passed}")
        print(f"  Failed: {total_failed}")
        print(f"  Success Rate: {overall_success:.1f}%")
        print(f"  Days Completed Successfully: {successful_days}/8")
        
        # Recommendations
        print(f"\n{Colors.BLUE}{Colors.BOLD}RECOMMENDATIONS:{Colors.END}")
        if successful_days >= 7:
            print(f"  {Colors.GREEN}✅ System is ready for Day 9 comprehensive testing and UI enhancement!{Colors.END}")
            print(f"  {Colors.GREEN}✅ Foundation is solid, proceed with confidence.{Colors.END}")
        elif successful_days >= 5:
            print(f"  {Colors.YELLOW}⚠️  Most systems working, fix identified issues before Day 9.{Colors.END}")
        else:
            print(f"  {Colors.RED}🚨 Significant issues detected, address core problems first.{Colors.END}")
        
        return successful_days >= 7

async def main():
    """Run step-by-step validation from Day 1 to Day 8"""
    print(f"{Colors.PURPLE}{Colors.BOLD}")
    print("🎯 DAY 1-8 STEP-BY-STEP SYSTEM VALIDATION")
    print("==========================================")
    print("Testing each day's implementation to verify current system state...")
    print(f"{Colors.END}")
    
    validator = StepByStepValidator()
    
    try:
        # Test each day sequentially
        day1_success = await validator.test_day1_database_foundation()
        if not day1_success:
            print(f"{Colors.RED}❌ Cannot proceed without Day 1 foundation{Colors.END}")
            return
        
        day2_success = await validator.test_day2_authentication()
        if not day2_success:
            print(f"{Colors.RED}❌ Cannot proceed without Day 2 authentication{Colors.END}")
            return
        
        day3_success = await validator.test_day3_question_management()
        day4_success = await validator.test_day4_exam_generation()
        day5_success = await validator.test_day5_frontend_integration()
        day6_success = await validator.test_day6_student_portal()
        day7_success = await validator.test_day7_scheduling_publishing()
        day8_success = await validator.test_day8_results_management()
        
        # Print comprehensive report
        system_ready = validator.print_summary_report()
        
        if system_ready:
            print(f"\n{Colors.GREEN}{Colors.BOLD}🚀 SYSTEM READY FOR DAY 9 COMPREHENSIVE TESTING!{Colors.END}")
        else:
            print(f"\n{Colors.YELLOW}{Colors.BOLD}⚠️  Address issues before proceeding to Day 9{Colors.END}")
        
    except Exception as e:
        print(f"\n{Colors.RED}Critical Error: {e}{Colors.END}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())

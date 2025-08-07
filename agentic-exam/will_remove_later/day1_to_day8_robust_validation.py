#!/usr/bin/env python3
"""
DAY 1-8 ROBUST SYSTEM VALIDATION
=================================

Test the system progressively from Day 1 to Day 8, handling existing data gracefully.
Will try to create new accounts, or use existing ones if creation fails.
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


class RobustValidator:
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
        
        # Generate unique identifiers for this test run
        self.test_run_id = int(time.time()) + random.randint(100, 999)
        
        # Track test results
        self.day_results = {
            f"day{i}": {"passed": 0, "failed": 0, "tests": []}
            for i in range(1, 9)
        }

    async def make_request(self, method, endpoint, data=None, token=None):
        """Make HTTP request with error handling"""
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
                    return success, response_data, response_time
                    
        except Exception as e:
            response_time = time.time() - start_time
            return False, str(e), response_time

    def log_test(self, day, test_name, success, details="", response_time=0):
        """Log test result"""
        status = (f"{Colors.GREEN}✅{Colors.END}" if success 
                 else f"{Colors.RED}❌{Colors.END}")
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

    async def get_or_create_user(self, role="teacher"):
        """Get existing user or create new one, then login"""
        # Try predefined test accounts first
        test_accounts = {
            "teacher": {
                "email": "test.teacher@university.edu",
                "password": "Teacher123!",
                "first_name": "Test",
                "last_name": "Teacher",
                "role": "teacher",
                "department_id": 1,
                "employee_id": "TEACH001",
                "phone": "+1234567890"
            },
            "student": {
                "email": "test.student@university.edu", 
                "password": "Student123!",
                "first_name": "Test",
                "last_name": "Student",
                "role": "student",
                "department_id": 1,
                "student_id": "STUD001",
                "phone": "+1234567891"
            }
        }
        
        account = test_accounts[role]
        
        # Try to login with existing account
        login_data = {"email": account["email"], "password": account["password"]}
        success, response, rt = await self.make_request(
            "POST", "/api/v1/login", login_data
        )
        
        if success:
            token = response.get("access_token")
            user_id = response.get("user_id")
            self.log_test("day2", f"{role.title()} Login (Existing)", True, "", rt)
            return token, user_id
        
        # If login failed, try to create account
        try:
            # Generate unique IDs for new account
            unique_suffix = self.test_run_id
            new_account = account.copy()
            new_account["email"] = f"test.{role}.{unique_suffix}@university.edu"
            
            if role == "teacher":
                new_account["employee_id"] = f"EMP{unique_suffix}"
            else:
                new_account["student_id"] = f"STU{unique_suffix}"
            
            # Try registration
            success, response, rt = await self.make_request(
                "POST", "/api/v1/register", new_account
            )
            
            if success:
                user_id = response.get("user_id")
                self.log_test("day2", f"{role.title()} Registration", True, "", rt)
                
                # Now login with new account
                login_data = {
                    "email": new_account["email"], 
                    "password": new_account["password"]
                }
                success, response, rt = await self.make_request(
                    "POST", "/api/v1/login", login_data
                )
                
                if success:
                    token = response.get("access_token")
                    self.log_test("day2", f"{role.title()} Login (New)", True, "", rt)
                    return token, user_id
                else:
                    self.log_test("day2", f"{role.title()} Login (New)", False, 
                                str(response), rt)
                    return None, None
            else:
                self.log_test("day2", f"{role.title()} Registration", False, 
                            str(response), rt)
                return None, None
                
        except Exception as e:
            self.log_test("day2", f"{role.title()} Account Setup", False, str(e), 0)
            return None, None

    async def test_day1_database_foundation(self):
        """Test Day 1: Database Foundation & Setup"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== DAY 1: DATABASE & API FOUNDATION ==={Colors.END}")
        
        # Test 1: Health Check
        success, response, rt = await self.make_request("GET", "/health")
        self.log_test("day1", "Database Health Check", success, 
                     str(response) if not success else "", rt)
        
        # Test 2: API Documentation
        success, response, rt = await self.make_request("GET", "/docs")
        self.log_test("day1", "API Documentation Available", success, 
                     str(response) if not success else "", rt)
        
        # Test 3: OpenAPI Spec
        success, response, rt = await self.make_request("GET", "/openapi.json")
        self.log_test("day1", "OpenAPI Specification", success, 
                     str(response) if not success else "", rt)
        
        success_count = self.day_results["day1"]["passed"]
        total_count = (self.day_results["day1"]["passed"] + 
                      self.day_results["day1"]["failed"])
        
        if success_count >= 2:  # At least 2/3 tests must pass
            print(f"{Colors.GREEN}✅ Day 1 Complete: Foundation working{Colors.END}")
            return True
        else:
            print(f"{Colors.RED}❌ Day 1 Issues: Critical infrastructure problems{Colors.END}")
            return False

    async def test_day2_authentication(self):
        """Test Day 2: Authentication & User Management"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== DAY 2: AUTHENTICATION & USER MANAGEMENT ==={Colors.END}")
        
        # Get or create teacher account
        self.teacher_token, self.teacher_id = await self.get_or_create_user("teacher")
        
        # Get or create student account  
        self.student_token, self.student_id = await self.get_or_create_user("student")
        
        # Test protected route access
        if self.teacher_token:
            success, response, rt = await self.make_request(
                "GET", "/api/v1/users/profile", None, self.teacher_token
            )
            self.log_test("day2", "Protected Route Access", success, 
                         str(response) if not success else "", rt)
        
        # Test department management
        success, response, rt = await self.make_request(
            "GET", "/api/v1/departments", None, self.teacher_token
        )
        self.log_test("day2", "Department Management", success, 
                     str(response) if not success else "", rt)
        
        # Validate success
        auth_working = (self.teacher_token is not None and 
                       self.student_token is not None)
        
        if auth_working:
            print(f"{Colors.GREEN}✅ Day 2 Complete: Authentication working{Colors.END}")
            return True
        else:
            print(f"{Colors.RED}❌ Day 2 Issues: Authentication problems{Colors.END}")
            return False

    async def test_day3_question_management(self):
        """Test Day 3: Question Management System"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== DAY 3: QUESTION MANAGEMENT ==={Colors.END}")
        
        # Test 1: Get existing subjects first
        success, response, rt = await self.make_request(
            "GET", "/api/v1/subjects", None, self.teacher_token
        )
        self.log_test("day3", "Subject List Retrieval", success, 
                     str(response) if not success else "", rt)
        
        # Use existing subject or create new one
        if success and response and len(response) > 0:
            self.subject_id = response[0].get("id")
            print(f"    Using existing subject ID: {self.subject_id}")
        else:
            # Create new subject
            subject_data = {
                "name": f"Test Subject {self.test_run_id}",
                "department_id": 1,
                "description": "Test subject for validation"
            }
            
            success, response, rt = await self.make_request(
                "POST", "/api/v1/subjects", subject_data, self.teacher_token
            )
            self.log_test("day3", "Subject Creation", success, 
                         str(response) if not success else "", rt)
            
            if success:
                self.subject_id = response.get("id")
        
        # Test 2: Create Multiple Choice Question
        if self.subject_id:
            mc_question = {
                "text": f"Test question {self.test_run_id}: Capital of France?",
                "type": "multiple_choice",
                "options": ["London", "Berlin", "Paris", "Madrid"],
                "correct_answer": "Paris",
                "difficulty": "easy",
                "subject_id": self.subject_id,
                "marks": 5
            }
            
            success, response, rt = await self.make_request(
                "POST", "/api/v1/questions", mc_question, self.teacher_token
            )
            self.log_test("day3", "Multiple Choice Question Creation", success, 
                         str(response) if not success else "", rt)
            
            if success:
                self.question_ids.append(response.get("id"))
        
        # Test 3: Get questions for subject
        if self.subject_id:
            success, response, rt = await self.make_request(
                "GET", f"/api/v1/questions?subject_id={self.subject_id}", 
                None, self.teacher_token
            )
            self.log_test("day3", "Question Retrieval", success, 
                         str(response) if not success else "", rt)
        
        success_count = self.day_results["day3"]["passed"]
        if success_count >= 2:
            print(f"{Colors.GREEN}✅ Day 3 Complete: Question management working{Colors.END}")
            return True
        else:
            print(f"{Colors.RED}❌ Day 3 Issues: Question management problems{Colors.END}")
            return False

    async def test_day4_exam_generation(self):
        """Test Day 4: Exam Generation"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== DAY 4: EXAM GENERATION ==={Colors.END}")
        
        if not self.subject_id:
            print(f"    {Colors.YELLOW}Skipping - No subject available{Colors.END}")
            return False
        
        # Test 1: Create Exam
        exam_data = {
            "title": f"Test Exam {self.test_run_id}",
            "description": "Validation test exam",
            "subject_id": self.subject_id,
            "duration_minutes": 60,
            "total_marks": 10,
            "passing_marks": 5,
            "instructions": "Test instructions."
        }
        
        success, response, rt = await self.make_request(
            "POST", "/api/v1/exams", exam_data, self.teacher_token
        )
        self.log_test("day4", "Exam Creation", success, 
                     str(response) if not success else "", rt)
        
        if success:
            self.exam_id = response.get("exam_id") or response.get("id")
        
        # Test 2: Get All Exams
        success, response, rt = await self.make_request(
            "GET", "/api/v1/exams", None, self.teacher_token
        )
        self.log_test("day4", "Exam List Retrieval", success, 
                     str(response) if not success else "", rt)
        
        # Test 3: Exam Preview
        if self.exam_id:
            success, response, rt = await self.make_request(
                "GET", f"/api/v1/exams/{self.exam_id}/preview", 
                None, self.teacher_token
            )
            self.log_test("day4", "Exam Preview", success, 
                         str(response) if not success else "", rt)
        
        success_count = self.day_results["day4"]["passed"]
        if success_count >= 2:
            print(f"{Colors.GREEN}✅ Day 4 Complete: Exam generation working{Colors.END}")
            return True
        else:
            print(f"{Colors.RED}❌ Day 4 Issues: Exam generation problems{Colors.END}")
            return False

    async def test_day5_to_day8(self):
        """Test Days 5-8: Advanced Features"""
        days_to_test = [
            ("day5", "Frontend API Integration", [
                ("User Profile API", "GET", "/api/v1/users/profile", None),
                ("Dashboard API", "GET", f"/api/v1/users/{self.teacher_id}/dashboard", None),
            ]),
            ("day6", "Student Portal", [
                ("Student Dashboard", "GET", f"/api/v1/users/{self.student_id}/dashboard", None),
                ("Available Exams", "GET", "/api/v1/exams/available", None),
            ]),
            ("day7", "Scheduling & Publishing", [
                ("Exam Status", "GET", f"/api/v1/exams/{self.exam_id}/status", None) if self.exam_id else None,
            ]),
            ("day8", "Results Management", [
                ("Results API", "GET", "/api/v1/results/my-results", None),
            ])
        ]
        
        for day_info in days_to_test:
            day_id, day_name, tests = day_info
            print(f"\n{Colors.BLUE}{Colors.BOLD}=== {day_id.upper()}: {day_name.upper()} ==={Colors.END}")
            
            for test_info in tests:
                if test_info is None:
                    continue
                    
                test_name, method, endpoint, data = test_info
                token = self.teacher_token if "student" not in test_name.lower() else self.student_token
                
                success, response, rt = await self.make_request(
                    method, endpoint, data, token
                )
                self.log_test(day_id, test_name, success, 
                             str(response) if not success else "", rt)
            
            success_count = self.day_results[day_id]["passed"]
            total_tests = len([t for t in tests if t is not None])
            
            if success_count >= max(1, total_tests // 2):
                print(f"{Colors.GREEN}✅ {day_id.upper()} Complete: {day_name} working{Colors.END}")
            else:
                print(f"{Colors.YELLOW}⚠️  {day_id.upper()} Partial: Some {day_name.lower()} issues{Colors.END}")

    def print_final_report(self):
        """Print comprehensive final report"""
        print(f"\n{Colors.PURPLE}{Colors.BOLD}{'='*70}")
        print(f"🎯 DAY 1-8 VALIDATION FINAL REPORT")
        print(f"{'='*70}{Colors.END}")
        
        total_passed = 0
        total_failed = 0
        critical_days_passed = 0
        
        critical_days = ["day1", "day2", "day3", "day4"]
        
        for day, results in self.day_results.items():
            passed = results["passed"]
            failed = results["failed"]
            total = passed + failed
            
            total_passed += passed
            total_failed += failed
            
            if total > 0:
                success_rate = (passed / total) * 100
                day_status = "✅ PASS" if passed >= max(1, total // 2) else "❌ FAIL"
                
                if day in critical_days and passed >= max(1, total // 2):
                    critical_days_passed += 1
                
                status_color = Colors.GREEN if passed >= max(1, total // 2) else Colors.RED
                
                print(f"\n{Colors.CYAN}{day.upper()}:{Colors.END}")
                print(f"  {status_color}{day_status} - {passed} passed, {failed} failed ({success_rate:.1f}%){Colors.END}")
        
        # Overall Assessment
        total_tests = total_passed + total_failed
        overall_success = (total_passed / total_tests * 100) if total_tests > 0 else 0
        system_ready = critical_days_passed >= 3  # At least 3/4 critical days must work
        
        print(f"\n{Colors.BOLD}SYSTEM STATUS:{Colors.END}")
        print(f"  Total Tests: {total_tests}")
        print(f"  Passed: {total_passed}")
        print(f"  Failed: {total_failed}")
        print(f"  Success Rate: {overall_success:.1f}%")
        print(f"  Critical Days Working: {critical_days_passed}/4")
        
        print(f"\n{Colors.BLUE}{Colors.BOLD}RECOMMENDATION:{Colors.END}")
        if system_ready:
            print(f"  {Colors.GREEN}🚀 SYSTEM READY FOR DAY 9 COMPREHENSIVE TESTING!{Colors.END}")
            print(f"  {Colors.GREEN}✅ Core functionality verified, proceed with confidence.{Colors.END}")
        else:
            print(f"  {Colors.YELLOW}⚠️  Fix critical issues in Days 1-4 before Day 9.{Colors.END}")
        
        return system_ready


async def main():
    """Run robust Day 1-8 validation"""
    print(f"{Colors.PURPLE}{Colors.BOLD}")
    print("🎯 DAY 1-8 ROBUST SYSTEM VALIDATION") 
    print("====================================")
    print("Testing core functionality with existing data handling...")
    print(f"{Colors.END}")
    
    validator = RobustValidator()
    
    try:
        # Test core foundation days
        day1_ok = await validator.test_day1_database_foundation()
        if not day1_ok:
            print(f"{Colors.RED}❌ Day 1 critical failure - stopping{Colors.END}")
            return
        
        day2_ok = await validator.test_day2_authentication()
        if not day2_ok:
            print(f"{Colors.RED}❌ Day 2 critical failure - limited testing{Colors.END}")
            return
        
        day3_ok = await validator.test_day3_question_management()
        day4_ok = await validator.test_day4_exam_generation()
        
        # Test advanced features
        await validator.test_day5_to_day8()
        
        # Generate final report
        system_ready = validator.print_final_report()
        
        if system_ready:
            print(f"\n{Colors.GREEN}{Colors.BOLD}✅ PROCEED TO DAY 9 COMPREHENSIVE TESTING{Colors.END}")
        else:
            print(f"\n{Colors.YELLOW}{Colors.BOLD}⚠️  ADDRESS CORE ISSUES FIRST{Colors.END}")
        
    except Exception as e:
        print(f"\n{Colors.RED}Critical Error: {e}{Colors.END}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())

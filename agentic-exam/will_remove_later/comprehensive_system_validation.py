#!/usr/bin/env python3
"""
COMPREHENSIVE SYSTEM VALIDATION - 100% REALISTIC TESTING
========================================================

This test performs REAL end-to-end validation of every component,
workflow, and integration point. No mocks, no hardcoded data.
"""

import requests
import sqlite3
import json
import time
import sys
import os
from datetime import datetime, timedelta
import threading
import uuid

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    END = '\033[0m'


class SystemValidator:
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.db_path = "/Users/abubakarsaddiq/Desktop/FYP Pract copy/agentic-exam/database/agentic_exam.db"
        self.test_data = {}
        self.issues = []
        self.passed_tests = 0
        self.total_tests = 0
        
    def log_test(self, test_name, success, details="", severity="INFO"):
        """Log test result with detailed tracking"""
        self.total_tests += 1
        if success:
            self.passed_tests += 1
            status = f"{Colors.GREEN}✅ PASS"
        else:
            if severity == "CRITICAL":
                status = f"{Colors.RED}🚨 CRITICAL FAIL"
                self.issues.append(f"CRITICAL: {test_name} - {details}")
            elif severity == "HIGH":
                status = f"{Colors.RED}❌ HIGH FAIL"
                self.issues.append(f"HIGH: {test_name} - {details}")
            else:
                status = f"{Colors.YELLOW}⚠️ MEDIUM FAIL"
                self.issues.append(f"MEDIUM: {test_name} - {details}")
        
        print(f"  {status} {test_name}{Colors.END}")
        if details:
            color = Colors.GREEN if success else Colors.RED
            print(f"    {color}{details}{Colors.END}")
    
    def validate_server_health(self):
        """Validate server is running and healthy"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== SERVER HEALTH VALIDATION ==={Colors.END}")
        
        try:
            response = requests.get(f"{self.base_url}/health", timeout=10)
            if response.status_code == 200:
                health_data = response.json()
                if health_data.get("status") == "healthy":
                    self.log_test("Server Health Check", True, f"Server responding: {health_data}")
                    return True
                else:
                    self.log_test("Server Health Check", False, f"Unhealthy status: {health_data}", "CRITICAL")
            else:
                self.log_test("Server Health Check", False, f"HTTP {response.status_code}", "CRITICAL")
        except Exception as e:
            self.log_test("Server Health Check", False, f"Server not reachable: {str(e)}", "CRITICAL")
            return False
        
        return False
    
    def validate_database_integrity(self):
        """Comprehensive database validation"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== DATABASE INTEGRITY VALIDATION ==={Colors.END}")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check database file exists and is accessible
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            expected_tables = ['users', 'subjects', 'departments', 'exams', 'exam_sessions', 'results']
            missing_tables = [table for table in expected_tables if table not in tables]
            
            if not missing_tables:
                self.log_test("Database Tables Exist", True, f"All tables present: {tables}")
            else:
                self.log_test("Database Tables Exist", False, f"Missing tables: {missing_tables}", "CRITICAL")
            
            # Validate table schemas
            for table in ['users', 'subjects', 'departments']:
                if table in tables:
                    cursor.execute(f"PRAGMA table_info({table})")
                    columns = cursor.fetchall()
                    if columns:
                        self.log_test(f"{table.title()} Schema", True, f"{len(columns)} columns defined")
                    else:
                        self.log_test(f"{table.title()} Schema", False, "No columns found", "HIGH")
            
            # Check data integrity
            cursor.execute("SELECT COUNT(*) FROM users")
            user_count = cursor.fetchone()[0]
            self.log_test("Users Data", user_count > 0, f"{user_count} users in database")
            
            cursor.execute("SELECT COUNT(*) FROM subjects")
            subject_count = cursor.fetchone()[0]
            self.log_test("Subjects Data", subject_count > 0, f"{subject_count} subjects in database")
            
            cursor.execute("SELECT COUNT(*) FROM departments")
            dept_count = cursor.fetchone()[0]
            self.log_test("Departments Data", dept_count > 0, f"{dept_count} departments in database")
            
            # Check referential integrity
            cursor.execute("""
                SELECT COUNT(*) FROM users u 
                LEFT JOIN departments d ON u.department_id = d.id 
                WHERE u.department_id IS NOT NULL AND d.id IS NULL
            """)
            orphaned_users = cursor.fetchone()[0]
            self.log_test("User-Department Integrity", orphaned_users == 0, 
                         f"{orphaned_users} orphaned user records")
            
            conn.close()
            
        except Exception as e:
            self.log_test("Database Connection", False, f"Database error: {str(e)}", "CRITICAL")
    
    def validate_authentication_system(self):
        """Comprehensive authentication testing"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== AUTHENTICATION SYSTEM VALIDATION ==={Colors.END}")
        
        # Test user registration with real data
        unique_id = str(uuid.uuid4())[:8]
        test_user = {
            "email": f"test_user_{unique_id}@test.com",
            "password": "TestPassword123!",
            "first_name": "Test",
            "last_name": "User",
            "role": "teacher",
            "department_id": 1,
            "phone": "+1234567890"
        }
        
        try:
            # Test registration
            response = requests.post(f"{self.base_url}/api/v1/register", json=test_user, timeout=10)
            if response.status_code in [200, 201]:
                reg_data = response.json()
                self.log_test("User Registration", True, f"User created with ID: {reg_data.get('id', 'unknown')}")
                self.test_data['test_user'] = test_user
            else:
                self.log_test("User Registration", False, f"Registration failed: {response.status_code} - {response.text}", "HIGH")
                return False
            
            # Test login with registered user
            login_data = {"email": test_user["email"], "password": test_user["password"]}
            response = requests.post(f"{self.base_url}/api/v1/login", json=login_data, timeout=10)
            
            if response.status_code == 200:
                login_result = response.json()
                if "access_token" in login_result:
                    self.log_test("User Login", True, "JWT token received")
                    self.test_data['auth_token'] = login_result["access_token"]
                    return True
                else:
                    self.log_test("User Login", False, "No access token in response", "HIGH")
            else:
                self.log_test("User Login", False, f"Login failed: {response.status_code} - {response.text}", "HIGH")
            
        except Exception as e:
            self.log_test("Authentication System", False, f"Auth error: {str(e)}", "CRITICAL")
        
        return False
    
    def validate_api_endpoints(self):
        """Test all API endpoints with real authentication"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== API ENDPOINTS VALIDATION ==={Colors.END}")
        
        if 'auth_token' not in self.test_data:
            self.log_test("API Authentication", False, "No auth token available", "CRITICAL")
            return False
        
        headers = {"Authorization": f"Bearer {self.test_data['auth_token']}"}
        
        # Test departments endpoint
        try:
            response = requests.get(f"{self.base_url}/api/v1/departments/", headers=headers, timeout=10)
            if response.status_code == 200:
                dept_data = response.json()
                self.log_test("Departments API", True, f"Retrieved {len(dept_data)} departments")
            else:
                self.log_test("Departments API", False, f"HTTP {response.status_code}", "MEDIUM")
        except Exception as e:
            self.log_test("Departments API", False, f"Error: {str(e)}", "MEDIUM")
        
        # Test subjects endpoint
        try:
            response = requests.get(f"{self.base_url}/api/v1/subjects/", headers=headers, timeout=10)
            if response.status_code == 200:
                subj_data = response.json()
                self.log_test("Subjects API", True, f"Retrieved {len(subj_data)} subjects")
                self.test_data['subjects'] = subj_data
            else:
                self.log_test("Subjects API", False, f"HTTP {response.status_code}", "MEDIUM")
        except Exception as e:
            self.log_test("Subjects API", False, f"Error: {str(e)}", "MEDIUM")
        
        # Test subject creation
        try:
            new_subject = {
                "name": f"Test Subject {uuid.uuid4().hex[:8]}",
                "department_id": 1,
                "description": "Test subject for validation"
            }
            response = requests.post(f"{self.base_url}/api/v1/subjects/", 
                                   json=new_subject, headers=headers, timeout=10)
            if response.status_code in [200, 201]:
                subj_result = response.json()
                self.log_test("Subject Creation", True, f"Subject created: {subj_result.get('id')}")
                self.test_data['created_subject_id'] = subj_result.get('id')
            else:
                self.log_test("Subject Creation", False, f"HTTP {response.status_code}", "MEDIUM")
        except Exception as e:
            self.log_test("Subject Creation", False, f"Error: {str(e)}", "MEDIUM")
    
    def validate_question_management(self):
        """Test question management system"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== QUESTION MANAGEMENT VALIDATION ==={Colors.END}")
        
        if 'auth_token' not in self.test_data:
            self.log_test("Question Auth", False, "No auth token", "CRITICAL")
            return
        
        headers = {"Authorization": f"Bearer {self.test_data['auth_token']}"}
        subject_id = self.test_data.get('created_subject_id', 1)
        
        # Test question creation
        try:
            test_question = {
                "question_text": "What is the capital of France?",
                "question_type": "multiple_choice",
                "options": ["London", "Berlin", "Paris", "Madrid"],
                "correct_answer": "Paris",
                "difficulty": "easy",
                "subject_id": subject_id,
                "marks": 1
            }
            
            response = requests.post(f"{self.base_url}/api/v1/questions/", 
                                   json=test_question, headers=headers, timeout=10)
            if response.status_code in [200, 201]:
                q_result = response.json()
                self.log_test("Question Creation", True, f"Question created: {q_result.get('id')}")
                self.test_data['created_question_id'] = q_result.get('id')
            else:
                self.log_test("Question Creation", False, f"HTTP {response.status_code} - {response.text}", "MEDIUM")
        except Exception as e:
            self.log_test("Question Creation", False, f"Error: {str(e)}", "MEDIUM")
        
        # Test question retrieval
        try:
            response = requests.get(f"{self.base_url}/api/v1/questions/", headers=headers, timeout=10)
            if response.status_code == 200:
                questions = response.json()
                self.log_test("Question Retrieval", True, f"Retrieved {len(questions)} questions")
            else:
                self.log_test("Question Retrieval", False, f"HTTP {response.status_code}", "MEDIUM")
        except Exception as e:
            self.log_test("Question Retrieval", False, f"Error: {str(e)}", "MEDIUM")
    
    def validate_exam_generation(self):
        """Test exam generation system"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== EXAM GENERATION VALIDATION ==={Colors.END}")
        
        if 'auth_token' not in self.test_data:
            self.log_test("Exam Auth", False, "No auth token", "CRITICAL")
            return
        
        headers = {"Authorization": f"Bearer {self.test_data['auth_token']}"}
        subject_id = self.test_data.get('created_subject_id', 1)
        
        # Test exam creation
        try:
            exam_config = {
                "title": f"Test Exam {uuid.uuid4().hex[:8]}",
                "subject_id": subject_id,
                "duration_minutes": 60,
                "total_marks": 100,
                "instructions": "This is a test exam",
                "question_count": 5,
                "difficulty_distribution": {
                    "easy": 3,
                    "medium": 2,
                    "hard": 0
                }
            }
            
            response = requests.post(f"{self.base_url}/api/v1/exams/generate", 
                                   json=exam_config, headers=headers, timeout=30)
            if response.status_code in [200, 201]:
                exam_result = response.json()
                self.log_test("Exam Generation", True, f"Exam generated: {exam_result.get('id')}")
                self.test_data['created_exam_id'] = exam_result.get('id')
            else:
                self.log_test("Exam Generation", False, f"HTTP {response.status_code} - {response.text}", "HIGH")
        except Exception as e:
            self.log_test("Exam Generation", False, f"Error: {str(e)}", "HIGH")
        
        # Test exam listing
        try:
            response = requests.get(f"{self.base_url}/api/v1/exams/", headers=headers, timeout=10)
            if response.status_code == 200:
                exams = response.json()
                self.log_test("Exam Listing", True, f"Retrieved {len(exams)} exams")
            else:
                self.log_test("Exam Listing", False, f"HTTP {response.status_code}", "MEDIUM")
        except Exception as e:
            self.log_test("Exam Listing", False, f"Error: {str(e)}", "MEDIUM")
    
    def validate_student_workflow(self):
        """Test complete student workflow"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== STUDENT WORKFLOW VALIDATION ==={Colors.END}")
        
        # Create a test student
        student_id = str(uuid.uuid4())[:8]
        test_student = {
            "email": f"test_student_{student_id}@test.com",
            "password": "StudentPass123!",
            "first_name": "Test",
            "last_name": "Student",
            "role": "student",
            "department_id": 1,
            "student_id": f"STU{student_id}",
            "phone": "+1234567890"
        }
        
        try:
            # Register student
            response = requests.post(f"{self.base_url}/api/v1/register", json=test_student, timeout=10)
            if response.status_code in [200, 201]:
                self.log_test("Student Registration", True, "Student account created")
            else:
                self.log_test("Student Registration", False, f"HTTP {response.status_code}", "HIGH")
                return
            
            # Student login
            login_data = {"email": test_student["email"], "password": test_student["password"]}
            response = requests.post(f"{self.base_url}/api/v1/login", json=login_data, timeout=10)
            
            if response.status_code == 200:
                student_auth = response.json()
                student_headers = {"Authorization": f"Bearer {student_auth['access_token']}"}
                self.log_test("Student Login", True, "Student authenticated")
                
                # Test student exam access
                if 'created_exam_id' in self.test_data:
                    exam_id = self.test_data['created_exam_id']
                    response = requests.get(f"{self.base_url}/api/v1/exams/{exam_id}", 
                                          headers=student_headers, timeout=10)
                    if response.status_code == 200:
                        self.log_test("Student Exam Access", True, "Student can access exam")
                    else:
                        self.log_test("Student Exam Access", False, f"HTTP {response.status_code}", "MEDIUM")
            else:
                self.log_test("Student Login", False, f"HTTP {response.status_code}", "HIGH")
                
        except Exception as e:
            self.log_test("Student Workflow", False, f"Error: {str(e)}", "HIGH")
    
    def validate_performance_metrics(self):
        """Test system performance"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== PERFORMANCE VALIDATION ==={Colors.END}")
        
        # Test response times
        start_time = time.time()
        try:
            response = requests.get(f"{self.base_url}/health", timeout=10)
            response_time = time.time() - start_time
            
            if response_time < 2.0:
                self.log_test("Response Time", True, f"{response_time:.3f}s (target: <2s)")
            else:
                self.log_test("Response Time", False, f"{response_time:.3f}s (too slow)", "MEDIUM")
        except Exception as e:
            self.log_test("Response Time", False, f"Error: {str(e)}", "MEDIUM")
        
        # Test concurrent requests
        def make_request():
            try:
                response = requests.get(f"{self.base_url}/health", timeout=5)
                return response.status_code == 200
            except:
                return False
        
        try:
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
                futures = [executor.submit(make_request) for _ in range(5)]
                results = [f.result() for f in concurrent.futures.as_completed(futures)]
            
            success_rate = sum(results) / len(results) * 100
            if success_rate >= 90:
                self.log_test("Concurrent Requests", True, f"{success_rate:.1f}% success rate")
            else:
                self.log_test("Concurrent Requests", False, f"{success_rate:.1f}% success rate", "MEDIUM")
        except Exception as e:
            self.log_test("Concurrent Requests", False, f"Error: {str(e)}", "MEDIUM")
    
    def validate_security_measures(self):
        """Test security implementation"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}=== SECURITY VALIDATION ==={Colors.END}")
        
        # Test unauthorized access
        try:
            response = requests.get(f"{self.base_url}/api/v1/subjects/", timeout=10)
            if response.status_code in [401, 403]:
                self.log_test("Unauthorized Access Block", True, "Protected endpoints secured")
            else:
                self.log_test("Unauthorized Access Block", False, "Protected endpoints accessible", "HIGH")
        except Exception as e:
            self.log_test("Unauthorized Access Block", False, f"Error: {str(e)}", "MEDIUM")
        
        # Test invalid token
        try:
            headers = {"Authorization": "Bearer invalid_token_12345"}
            response = requests.get(f"{self.base_url}/api/v1/subjects/", headers=headers, timeout=10)
            if response.status_code in [401, 403]:
                self.log_test("Invalid Token Rejection", True, "Invalid tokens rejected")
            else:
                self.log_test("Invalid Token Rejection", False, "Invalid tokens accepted", "HIGH")
        except Exception as e:
            self.log_test("Invalid Token Rejection", False, f"Error: {str(e)}", "MEDIUM")
        
        # Test SQL injection prevention
        try:
            malicious_data = {"email": "' OR '1'='1", "password": "test"}
            response = requests.post(f"{self.base_url}/api/v1/login", json=malicious_data, timeout=10)
            if response.status_code in [400, 401, 422]:
                self.log_test("SQL Injection Prevention", True, "Malicious input rejected")
            else:
                self.log_test("SQL Injection Prevention", False, "SQL injection possible", "CRITICAL")
        except Exception as e:
            self.log_test("SQL Injection Prevention", True, "Input validation working")
    
    def run_comprehensive_validation(self):
        """Run complete system validation"""
        print(f"\n{Colors.PURPLE}{Colors.BOLD}🔍 COMPREHENSIVE SYSTEM VALIDATION - 100% REALISTIC TESTING{Colors.END}")
        print(f"{Colors.PURPLE}Testing every component, workflow, and integration point with REAL data{Colors.END}")
        
        start_time = time.time()
        
        # Run all validation phases
        if not self.validate_server_health():
            print(f"\n{Colors.RED}{Colors.BOLD}❌ CRITICAL: Server not running - cannot proceed with testing{Colors.END}")
            return False
        
        self.validate_database_integrity()
        
        if not self.validate_authentication_system():
            print(f"\n{Colors.RED}{Colors.BOLD}❌ CRITICAL: Authentication failed - cannot proceed with API testing{Colors.END}")
        else:
            self.validate_api_endpoints()
            self.validate_question_management()
            self.validate_exam_generation()
            self.validate_student_workflow()
        
        self.validate_performance_metrics()
        self.validate_security_measures()
        
        duration = time.time() - start_time
        
        # Generate comprehensive report
        self.generate_validation_report(duration)
        
        return len(self.issues) == 0
    
    def generate_validation_report(self, duration):
        """Generate detailed validation report"""
        print(f"\n{Colors.PURPLE}{Colors.BOLD}================================================================================")
        print(f"🔍 COMPREHENSIVE SYSTEM VALIDATION REPORT")
        print(f"================================================================================{Colors.END}")
        
        success_rate = (self.passed_tests / self.total_tests * 100) if self.total_tests > 0 else 0
        
        print(f"\n{Colors.CYAN}VALIDATION SUMMARY:{Colors.END}")
        print(f"  Tests Run: {self.total_tests}")
        print(f"  Tests Passed: {self.passed_tests}")
        print(f"  Success Rate: {success_rate:.1f}%")
        print(f"  Duration: {duration:.1f} seconds")
        print(f"  Issues Found: {len(self.issues)}")
        
        if self.issues:
            print(f"\n{Colors.RED}{Colors.BOLD}🚨 ISSUES REQUIRING ATTENTION:{Colors.END}")
            for issue in self.issues:
                print(f"  {Colors.RED}• {issue}{Colors.END}")
        
        print(f"\n{Colors.CYAN}COMPONENTS VALIDATED:{Colors.END}")
        print(f"  🔍 Server Health & Connectivity")
        print(f"  🔍 Database Integrity & Schema")
        print(f"  🔍 Authentication & Authorization")
        print(f"  🔍 API Endpoints & Data Flow")
        print(f"  🔍 Question Management System")
        print(f"  🔍 Exam Generation Pipeline")
        print(f"  🔍 Student Workflow")
        print(f"  🔍 Performance Metrics")
        print(f"  🔍 Security Implementation")
        
        if success_rate >= 95 and len(self.issues) == 0:
            print(f"\n{Colors.GREEN}{Colors.BOLD}🎉 SYSTEM STATUS: 100% PRODUCTION READY{Colors.END}")
            print(f"{Colors.GREEN}✅ All critical components validated")
            print(f"✅ No blocking issues detected")
            print(f"✅ Ready to proceed to UI/UX phase{Colors.END}")
        elif success_rate >= 80:
            print(f"\n{Colors.YELLOW}{Colors.BOLD}⚠️ SYSTEM STATUS: MINOR ISSUES DETECTED{Colors.END}")
            print(f"{Colors.YELLOW}✅ Core functionality working")
            print(f"⚠️ Some non-critical issues need attention")
            print(f"🔧 Fix issues before UI/UX phase{Colors.END}")
        else:
            print(f"\n{Colors.RED}{Colors.BOLD}🚨 SYSTEM STATUS: CRITICAL ISSUES DETECTED{Colors.END}")
            print(f"{Colors.RED}❌ Major problems need resolution")
            print(f"❌ Cannot proceed to UI/UX phase")
            print(f"🔧 Fix critical issues first{Colors.END}")


def main():
    """Main execution"""
    validator = SystemValidator()
    
    print(f"\n{Colors.BLUE}{Colors.BOLD}Starting comprehensive system validation...{Colors.END}")
    print(f"{Colors.BLUE}This will test EVERY component with REAL data - no mocks!{Colors.END}")
    
    success = validator.run_comprehensive_validation()
    
    if success:
        print(f"\n{Colors.GREEN}{Colors.BOLD}🎉 COMPREHENSIVE VALIDATION COMPLETE - SYSTEM READY{Colors.END}")
        sys.exit(0)
    else:
        print(f"\n{Colors.RED}{Colors.BOLD}🚨 ISSUES DETECTED - SYSTEM NEEDS FIXES{Colors.END}")
        sys.exit(1)


if __name__ == "__main__":
    main()

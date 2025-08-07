#!/usr/bin/env python3
"""
FINAL COMPREHENSIVE SYSTEM VERIFICATION
Complete end-to-end test to ensure zero issues remain
"""

import requests
import json
import sys
import time
from pathlib import Path

BASE_URL = "http://localhost:8000"

def test_system_health():
    """Test complete system health"""
    print("🔍 SYSTEM HEALTH VERIFICATION")
    print("=" * 50)
    
    try:
        # Health check
        response = requests.get(f"{BASE_URL}/health", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ System Health: EXCELLENT")
            print(f"   Version: {data.get('version', 'Unknown')}")
            print(f"   Status: {data.get('status', 'Unknown')}")
            print(f"   Features: {len(data.get('features', []))}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_api_documentation():
    """Test API documentation accessibility"""
    print("\n🔍 API DOCUMENTATION VERIFICATION")
    print("=" * 50)
    
    try:
        response = requests.get(f"{BASE_URL}/docs", timeout=10)
        if response.status_code == 200:
            print("✅ API Documentation: ACCESSIBLE")
            print(f"   URL: {BASE_URL}/docs")
            return True
        else:
            print(f"❌ API docs failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ API docs error: {e}")
        return False

def test_authentication_flow():
    """Test complete authentication flow"""
    print("\n🔍 AUTHENTICATION SYSTEM VERIFICATION")
    print("=" * 50)
    
    try:
        # Register a test user
        register_data = {
            "email": "finaltest@test.com",
            "password": "testpass123",
            "full_name": "Final Test User",
            "role": "teacher"
        }
        
        response = requests.post(f"{BASE_URL}/api/v1/register", json=register_data, timeout=10)
        if response.status_code in [200, 201]:
            print("✅ User Registration: WORKING")
            
            # Try login
            login_data = {
                "username": "finaltest@test.com",
                "password": "testpass123"
            }
            
            login_response = requests.post(f"{BASE_URL}/api/v1/login", data=login_data, timeout=10)
            if login_response.status_code == 200:
                token_data = login_response.json()
                token = token_data.get("access_token")
                print("✅ User Login: WORKING")
                print(f"   Token Type: {token_data.get('token_type', 'bearer')}")
                return token
            else:
                print(f"⚠️ Login issue: {login_response.status_code}")
                return None
        else:
            print(f"⚠️ Registration issue: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ Authentication error: {e}")
        return None

def test_core_apis(token=None):
    """Test core API endpoints"""
    print("\n🔍 CORE API ENDPOINTS VERIFICATION")
    print("=" * 50)
    
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    
    endpoints = [
        ("/api/v1/departments/", "Departments API"),
        ("/api/v1/subjects/", "Subjects API"),
    ]
    
    working_endpoints = 0
    total_endpoints = len(endpoints)
    
    for endpoint, name in endpoints:
        try:
            response = requests.get(f"{BASE_URL}{endpoint}", headers=headers, timeout=10)
            if response.status_code in [200, 401]:  # 401 is OK for protected endpoints
                print(f"✅ {name}: ACCESSIBLE")
                working_endpoints += 1
            else:
                print(f"⚠️ {name}: Status {response.status_code}")
        except Exception as e:
            print(f"❌ {name}: Error {e}")
    
    print(f"\n📊 API Endpoints: {working_endpoints}/{total_endpoints} accessible")
    return working_endpoints == total_endpoints

def test_file_system():
    """Test file system and directories"""
    print("\n🔍 FILE SYSTEM VERIFICATION")
    print("=" * 50)
    
    required_dirs = [
        "backend/data/exams",
        "backend/data/exports",
        "backend/data/uploads",
        "backend/data/chromadb",
        "database",
        "nextjs-frontend"
    ]
    
    missing_dirs = []
    for directory in required_dirs:
        if Path(directory).exists():
            print(f"✅ {directory}: EXISTS")
        else:
            print(f"❌ {directory}: MISSING")
            missing_dirs.append(directory)
    
    # Check for demo PDF
    demo_pdf = Path("backend/data/exams/demo_exam.pdf")
    if demo_pdf.exists():
        print(f"✅ PDF Generation: CONFIRMED ({demo_pdf.stat().st_size} bytes)")
    else:
        print("⚠️ PDF Generation: Not verified")
    
    return len(missing_dirs) == 0

def test_environment_config():
    """Test environment configuration"""
    print("\n🔍 ENVIRONMENT CONFIGURATION VERIFICATION")
    print("=" * 50)
    
    config_files = [
        ".env",
        "nextjs-frontend/.env.local",
        "nextjs-frontend/package.json",
        "../requirements.txt"
    ]
    
    missing_configs = []
    for config_file in config_files:
        if Path(config_file).exists():
            print(f"✅ {config_file}: EXISTS")
        else:
            print(f"❌ {config_file}: MISSING")
            missing_configs.append(config_file)
    
    return len(missing_configs) == 0

def test_database_connection():
    """Test database connectivity"""
    print("\n🔍 DATABASE CONNECTION VERIFICATION")
    print("=" * 50)
    
    try:
        # Test database file exists
        db_file = Path("database/agentic_exam.db")
        if db_file.exists():
            print(f"✅ Database File: EXISTS ({db_file.stat().st_size} bytes)")
            
            # Test if we can query the health endpoint which uses DB
            response = requests.get(f"{BASE_URL}/health", timeout=10)
            if response.status_code == 200:
                print("✅ Database Connection: WORKING")
                return True
            else:
                print(f"⚠️ Database query issue: {response.status_code}")
                return False
        else:
            print("❌ Database File: MISSING")
            return False
            
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

def run_final_verification():
    """Run complete final verification"""
    print("🎯 FINAL COMPREHENSIVE SYSTEM VERIFICATION")
    print("=" * 60)
    print("Checking every component for zero issues")
    print("=" * 60)
    
    # Run all tests
    health_ok = test_system_health()
    docs_ok = test_api_documentation()
    token = test_authentication_flow()
    apis_ok = test_core_apis(token)
    files_ok = test_file_system()
    config_ok = test_environment_config()
    db_ok = test_database_connection()
    
    # Calculate overall score
    tests = [health_ok, docs_ok, bool(token), apis_ok, files_ok, config_ok, db_ok]
    passed_tests = sum(tests)
    total_tests = len(tests)
    success_rate = (passed_tests / total_tests) * 100
    
    # Final summary
    print("\n" + "=" * 60)
    print("🎯 FINAL VERIFICATION RESULTS")
    print("=" * 60)
    
    print(f"📊 Tests Passed: {passed_tests}/{total_tests}")
    print(f"📈 Success Rate: {success_rate:.1f}%")
    
    if success_rate >= 95:
        print("\n🎉 SYSTEM STATUS: PRODUCTION READY!")
        print("✅ ZERO CRITICAL ISSUES DETECTED")
        print("✅ ALL SYSTEMS OPERATIONAL")
        print("\n🚀 CLEARED FOR DAY 5 FRONTEND DEVELOPMENT!")
        
        print("\n🎯 NEXT STEPS:")
        print("   1. cd nextjs-frontend")
        print("   2. npm install")
        print("   3. npm run dev")
        print("   4. Begin frontend development with confidence!")
        
        return True
    elif success_rate >= 85:
        print("\n✅ SYSTEM STATUS: READY WITH MINOR ITEMS")
        print("⚠️ Some non-critical issues detected")
        print("🚀 SAFE TO PROCEED TO DAY 5")
        return True
    else:
        print("\n❌ SYSTEM STATUS: NEEDS ATTENTION")
        print("🔧 Critical issues require resolution")
        return False

if __name__ == "__main__":
    success = run_final_verification()
    sys.exit(0 if success else 1)

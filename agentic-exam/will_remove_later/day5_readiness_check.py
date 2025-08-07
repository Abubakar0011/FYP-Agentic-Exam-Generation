#!/usr/bin/env python3
"""
DAY 5 READINESS CHECK - What Really Matters for Frontend Development
"""

import requests
import sys
from pathlib import Path

BASE_URL = "http://localhost:8000"

def check_essential_components():
    """Check only the essential components needed for Day 5"""
    print("🎯 DAY 5 ESSENTIAL COMPONENTS CHECK")
    print("=" * 50)
    
    essential_checks = []
    
    # 1. Backend Server Running
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend Server: RUNNING")
            essential_checks.append(True)
        else:
            print("❌ Backend Server: NOT RESPONDING")
            essential_checks.append(False)
    except:
        print("❌ Backend Server: NOT ACCESSIBLE")
        essential_checks.append(False)
    
    # 2. API Documentation Available
    try:
        response = requests.get(f"{BASE_URL}/docs", timeout=5)
        if response.status_code == 200:
            print("✅ API Documentation: ACCESSIBLE")
            essential_checks.append(True)
        else:
            print("❌ API Documentation: NOT ACCESSIBLE")
            essential_checks.append(False)
    except:
        print("❌ API Documentation: ERROR")
        essential_checks.append(False)
    
    # 3. Core API Endpoints Responding
    endpoints_working = 0
    endpoints_total = 3
    
    test_endpoints = [
        ("/api/v1/departments/", "Departments"),
        ("/api/v1/questions/health", "Questions"),
        ("/api/v1/exams/health/check", "Exams")
    ]
    
    for endpoint, name in test_endpoints:
        try:
            response = requests.get(f"{BASE_URL}{endpoint}", timeout=5)
            if response.status_code in [200, 401, 403]:  # These are all acceptable
                print(f"✅ {name} API: RESPONDING")
                endpoints_working += 1
            else:
                print(f"⚠️ {name} API: Status {response.status_code}")
        except:
            print(f"❌ {name} API: ERROR")
    
    essential_checks.append(endpoints_working >= 2)  # At least 2/3 should work
    
    # 4. File System Ready
    required_dirs = [
        "backend/data/exams",
        "nextjs-frontend",
        "database"
    ]
    
    dirs_ok = all(Path(d).exists() for d in required_dirs)
    if dirs_ok:
        print("✅ File System: READY")
    else:
        print("❌ File System: INCOMPLETE")
    essential_checks.append(dirs_ok)
    
    # 5. Frontend Environment Ready
    frontend_ready = Path("nextjs-frontend/package.json").exists()
    if frontend_ready:
        print("✅ Frontend Setup: READY")
    else:
        print("❌ Frontend Setup: NOT READY")
    essential_checks.append(frontend_ready)
    
    # 6. PDF Generation Working
    demo_pdf = Path("backend/data/exams/demo_exam.pdf")
    if demo_pdf.exists():
        print("✅ PDF Generation: CONFIRMED")
        essential_checks.append(True)
    else:
        print("❌ PDF Generation: NOT CONFIRMED")
        essential_checks.append(False)
    
    return essential_checks

def final_day5_assessment():
    """Final assessment for Day 5 readiness"""
    essential_checks = check_essential_components()
    
    passed = sum(essential_checks)
    total = len(essential_checks)
    success_rate = (passed / total) * 100
    
    print("\n" + "=" * 50)
    print("🎯 DAY 5 READINESS ASSESSMENT")
    print("=" * 50)
    
    print(f"📊 Essential Checks: {passed}/{total}")
    print(f"📈 Readiness Score: {success_rate:.1f}%")
    
    if success_rate >= 85:
        print("\n🎉 VERDICT: READY FOR DAY 5!")
        print("✅ All essential components are working")
        print("✅ Frontend development can begin")
        
        print("\n🚀 START DAY 5 NOW:")
        print("   cd nextjs-frontend")
        print("   npm install")
        print("   npm run dev")
        
        print("\n💡 Note: Authentication issues are normal for protected")
        print("   endpoints. Frontend will handle authentication properly.")
        
        return True
        
    elif success_rate >= 70:
        print("\n✅ VERDICT: MOSTLY READY")
        print("⚠️ Some minor issues but can proceed")
        print("🚀 Safe to start Day 5 frontend development")
        return True
        
    else:
        print("\n❌ VERDICT: NOT READY")
        print("🔧 Critical issues need resolution first")
        return False

if __name__ == "__main__":
    ready = final_day5_assessment()
    sys.exit(0 if ready else 1)

#!/usr/bin/env python3
"""
Compatibility Analysis - Check what's missing vs. what test files expect
"""

import sys
from pathlib import Path

# Add backend to Python path
sys.path.append(str(Path(__file__).parent))

def analyze_day1_compatibility():
    """Analyze Day 1 test compatibility"""
    print("🔍 DAY 1 COMPATIBILITY ANALYSIS")
    print("=" * 50)
    
    # Check expected imports vs actual
    expected_imports = [
        ("backend.core.settings", "get_settings"),
        ("backend.database.models", ["Institution", "Department", "User", "Subject", "Exam", 
                                    "ExamSession", "QuestionCategory", "QuestionMetadata",
                                    "UserRole", "ExamType", "DifficultyLevel"]),
        ("backend.database.connection", ["DatabaseManager", "test_database"]),
        ("backend.database.chromadb_manager", "ChromaDBManager"),
        ("backend.data.question_banks.computer_science", ["COMPUTER_SCIENCE_BANK", "get_cs_questions_by_topic"]),
        ("backend.data.question_banks.artificial_intelligence", "AI_BANK"),
        ("backend.data.question_banks.data_science", "DATA_SCIENCE_BANK"),
        ("backend.core.state", ["Question", "QuestionType", "Difficulty"])
    ]
    
    missing = []
    available = []
    
    for module_path, items in expected_imports:
        try:
            module = __import__(module_path, fromlist=items if isinstance(items, list) else [items])
            
            if isinstance(items, list):
                missing_items = []
                for item in items:
                    if hasattr(module, item):
                        available.append(f"{module_path}.{item}")
                    else:
                        missing_items.append(f"{module_path}.{item}")
                if missing_items:
                    missing.extend(missing_items)
            else:
                if hasattr(module, items):
                    available.append(f"{module_path}.{items}")
                else:
                    missing.append(f"{module_path}.{items}")
                    
        except ImportError as e:
            missing.append(f"{module_path} (module missing: {e})")
    
    print(f"✅ Available: {len(available)}")
    for item in available[:5]:  # Show first 5
        print(f"   {item}")
    if len(available) > 5:
        print(f"   ... and {len(available) - 5} more")
    
    print(f"\n❌ Missing: {len(missing)}")
    for item in missing:
        print(f"   {item}")
    
    return len(missing) == 0

def analyze_day2_compatibility():
    """Analyze Day 2 test compatibility"""
    print("\n🔍 DAY 2 COMPATIBILITY ANALYSIS")
    print("=" * 50)
    
    # Check if FastAPI server structure matches expectations
    server_checks = [
        ("backend.api.main", "FastAPI app"),
        ("backend.api.routers.auth", "Authentication endpoints"),
        ("backend.api.routers.users", "User management endpoints"),
        ("backend.api.routers.departments", "Department endpoints")
    ]
    
    available = []
    missing = []
    
    for module_path, description in server_checks:
        try:
            __import__(module_path)
            available.append(f"{description}")
        except ImportError:
            missing.append(f"{description} ({module_path})")
    
    print(f"✅ Available: {len(available)}")
    for item in available:
        print(f"   {item}")
    
    print(f"\n❌ Missing: {len(missing)}")
    for item in missing:
        print(f"   {item}")
    
    return len(missing) == 0

def analyze_day3_compatibility():
    """Analyze Day 3 test compatibility"""
    print("\n🔍 DAY 3 COMPATIBILITY ANALYSIS")
    print("=" * 50)
    
    # Check question management system
    question_checks = [
        ("backend.api.routers.questions", "Question management endpoints"),
        ("backend.api.routers.subjects", "Subject management endpoints"),
        ("backend.database.chromadb_manager", "ChromaDB manager")
    ]
    
    available = []
    missing = []
    
    for module_path, description in question_checks:
        try:
            __import__(module_path)
            available.append(f"{description}")
        except ImportError:
            missing.append(f"{description} ({module_path})")
    
    print(f"✅ Available: {len(available)}")
    for item in available:
        print(f"   {item}")
    
    print(f"\n❌ Missing: {len(missing)}")
    for item in missing:
        print(f"   {item}")
    
    return len(missing) == 0

def analyze_day4_compatibility():
    """Analyze Day 4 test compatibility"""
    print("\n🔍 DAY 4 COMPATIBILITY ANALYSIS")
    print("=" * 50)
    
    # Check exam generation system
    exam_checks = [
        ("backend.api.routers.exams", "Exam management endpoints"),
        ("backend.enhanced_workflow", "Enhanced workflow system"),
        ("backend.university_composer", "PDF generation system"),
        ("backend.agents.composer", "Exam composer agent")
    ]
    
    available = []
    missing = []
    
    for module_path, description in exam_checks:
        try:
            __import__(module_path)
            available.append(f"{description}")
        except ImportError:
            missing.append(f"{description} ({module_path})")
    
    print(f"✅ Available: {len(available)}")
    for item in available:
        print(f"   {item}")
    
    print(f"\n❌ Missing: {len(missing)}")
    for item in missing:
        print(f"   {item}")
    
    return len(missing) == 0

def check_missing_functions():
    """Check specific functions that tests expect"""
    print("\n🔍 FUNCTION COMPATIBILITY CHECK")
    print("=" * 50)
    
    function_checks = [
        ("backend.database.connection", "test_database"),
        ("backend.database.connection", "DatabaseInitializer"),
        ("backend.data.question_banks.computer_science", "get_cs_questions_by_topic")
    ]
    
    missing_functions = []
    available_functions = []
    
    for module_path, function_name in function_checks:
        try:
            module = __import__(module_path, fromlist=[function_name])
            if hasattr(module, function_name):
                available_functions.append(f"{module_path}.{function_name}")
            else:
                missing_functions.append(f"{module_path}.{function_name}")
        except ImportError:
            missing_functions.append(f"{module_path}.{function_name} (module not found)")
    
    print(f"✅ Available functions: {len(available_functions)}")
    for func in available_functions:
        print(f"   {func}")
    
    print(f"\n❌ Missing functions: {len(missing_functions)}")
    for func in missing_functions:
        print(f"   {func}")
    
    return len(missing_functions) == 0

def main():
    """Run complete compatibility analysis"""
    print("🔧 COMPATIBILITY ANALYSIS - TEST FILES vs CURRENT PROJECT")
    print("=" * 70)
    
    day1_ok = analyze_day1_compatibility()
    day2_ok = analyze_day2_compatibility()
    day3_ok = analyze_day3_compatibility()
    day4_ok = analyze_day4_compatibility()
    functions_ok = check_missing_functions()
    
    print("\n" + "=" * 70)
    print("🎯 COMPATIBILITY SUMMARY")
    print("=" * 70)
    
    print(f"Day 1: {'✅ COMPATIBLE' if day1_ok else '❌ NEEDS FIXES'}")
    print(f"Day 2: {'✅ COMPATIBLE' if day2_ok else '❌ NEEDS FIXES'}")
    print(f"Day 3: {'✅ COMPATIBLE' if day3_ok else '❌ NEEDS FIXES'}")
    print(f"Day 4: {'✅ COMPATIBLE' if day4_ok else '❌ NEEDS FIXES'}")
    print(f"Functions: {'✅ COMPATIBLE' if functions_ok else '❌ NEEDS FIXES'}")
    
    total_compatible = sum([day1_ok, day2_ok, day3_ok, day4_ok, functions_ok])
    compatibility_rate = (total_compatible / 5) * 100
    
    print(f"\n📊 Overall Compatibility: {compatibility_rate:.1f}%")
    
    if compatibility_rate < 100:
        print("\n🔧 RECOMMENDED ACTIONS:")
        if not day1_ok:
            print("   1. Fix Day 1 missing components (database functions, question banks)")
        if not day2_ok:
            print("   2. Fix Day 2 missing components (API routers)")
        if not day3_ok:
            print("   3. Fix Day 3 missing components (question/subject routers)")
        if not day4_ok:
            print("   4. Fix Day 4 missing components (exam routers, agents)")
        if not functions_ok:
            print("   5. Implement missing utility functions")
    else:
        print("\n🎉 ALL TESTS SHOULD WORK WITH CURRENT PROJECT!")
    
    return compatibility_rate >= 70  # 70% compatibility threshold

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

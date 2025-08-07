#!/usr/bin/env python3
"""
Day 3 Test Compatibility Fix
Fix the data structure mismatches between test expectations and current models
"""

import sys
from pathlib import Path

def fix_day3_test():
    """Fix Day 3 test data structures"""
    test_file = Path("day3_test.py")
    
    if not test_file.exists():
        print("❌ day3_test.py not found")
        return False
    
    # Read the current content
    with open(test_file, 'r') as f:
        content = f.read()
    
    # Fix the department data structure
    old_department = '''TEST_DEPARTMENT = {
    "name": "Computer Science",
    "code": "CS",
    "head_id": None
}'''
    
    new_department = '''TEST_DEPARTMENT = {
    "name": "Computer Science",
    "code": "CS",
    "head_of_department": None,
    "institution_id": 1,
    "is_active": True
}'''
    
    # Fix the user data structure (our User model might have different fields)
    old_user = '''TEST_USER = {
    "email": "teacher@example.com",
    "password": "password123",
    "first_name": "John",
    "last_name": "Doe",
    "role": "teacher",
    "department_id": 1,
    "employee_id": "EMP001"
}'''
    
    new_user = '''TEST_USER = {
    "email": "teacher@example.com",
    "password": "password123",
    "first_name": "John",
    "last_name": "Doe",
    "role": "teacher",
    "department_id": 1,
    "employee_id": "EMP001",
    "is_active": True
}'''
    
    # Apply fixes
    content = content.replace(old_department, new_department)
    content = content.replace(old_user, new_user)
    
    # Write back the fixed content
    with open(test_file, 'w') as f:
        f.write(content)
    
    print("✅ Day 3 test compatibility fixes applied")
    return True

def fix_user_model_compatibility():
    """Check and fix user model field compatibility"""
    print("🔍 Checking User model compatibility...")
    
    try:
        from backend.database.models import User
        
        # Get User model attributes
        user_attrs = [attr for attr in dir(User) if not attr.startswith('_')]
        print(f"   📊 User model has {len(user_attrs)} attributes")
        
        # Check for common expected fields (password_hash is used instead of password)
        expected_fields = ['email', 'first_name', 'last_name', 'role', 'department_id', 'password_hash']
        missing_fields = []
        
        for field in expected_fields:
            if not hasattr(User, field):
                missing_fields.append(field)
        
        if missing_fields:
            print(f"   ⚠️ Missing fields: {missing_fields}")
            return False
        else:
            print("   ✅ All expected User fields present")
            return True
            
    except Exception as e:
        print(f"   ❌ Error checking User model: {e}")
        return False

def main():
    """Apply all Day 3 compatibility fixes"""
    print("🔧 DAY 3 TEST COMPATIBILITY FIXES")
    print("=" * 40)
    
    department_fixed = fix_day3_test()
    user_ok = fix_user_model_compatibility()
    
    if department_fixed and user_ok:
        print("\n✅ Day 3 test should now be compatible!")
        print("🚀 You can run: ../venv/bin/python day3_test.py")
        return True
    else:
        print("\n❌ Some compatibility issues remain")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

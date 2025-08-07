#!/usr/bin/env python3
"""
AUTHENTICATION DIAGNOSTIC TEST
==============================

Quick diagnostic to identify and fix authentication issues.
"""

import asyncio
import aiohttp
import time
import random

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    END = '\033[0m'

async def make_request(method, endpoint, data=None, token=None):
    """Make HTTP request"""
    base_url = "http://localhost:8000"
    url = f"{base_url}{endpoint}"
    headers = {"Content-Type": "application/json"}
    
    if token:
        headers["Authorization"] = f"Bearer {token}"
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.request(method, url, json=data, headers=headers) as response:
                try:
                    response_data = await response.json()
                except Exception:
                    response_data = await response.text()
                
                return response.status, response_data
                
    except Exception as e:
        return 500, str(e)

async def diagnostic_test():
    """Run authentication diagnostic"""
    print(f"{Colors.BLUE}{Colors.BOLD}🔍 AUTHENTICATION DIAGNOSTIC TEST{Colors.END}")
    
    test_id = int(time.time()) + random.randint(100, 999)
    
    # Test 1: Health check
    print(f"\n1. Testing system health...")
    status, response = await make_request("GET", "/health")
    print(f"   Status: {status}, Response: {response}")
    
    # Test 2: Department check
    print(f"\n2. Testing departments endpoint...")
    status, response = await make_request("GET", "/api/v1/departments")
    print(f"   Status: {status}, Response: {response}")
    
    # Test 3: Registration
    print(f"\n3. Testing registration...")
    reg_data = {
        "email": f"diag.teacher.{test_id}@university.edu",
        "password": "Teacher123!",
        "first_name": "Diagnostic",
        "last_name": "Teacher",
        "role": "teacher",
        "department_id": 1,
        "employee_id": f"DIAG{test_id}",
        "phone": "+1234567890"
    }
    
    status, response = await make_request("POST", "/api/v1/register", reg_data)
    print(f"   Registration Status: {status}")
    print(f"   Registration Response: {response}")
    
    if status < 400:
        user_id = response.get("user_id") if isinstance(response, dict) else None
        print(f"   User ID: {user_id}")
        
        # Test 4: Login
        print(f"\n4. Testing login...")
        login_data = {"email": reg_data["email"], "password": reg_data["password"]}
        status, response = await make_request("POST", "/api/v1/login", login_data)
        print(f"   Login Status: {status}")
        print(f"   Login Response: {response}")
        
        if status < 400:
            token = response.get("access_token") if isinstance(response, dict) else None
            login_user_id = response.get("user_id") if isinstance(response, dict) else None
            print(f"   Token: {token[:20]}..." if token else "   No token")
            print(f"   Login User ID: {login_user_id}")
            
            # Test 5: Protected route
            if token:
                print(f"\n5. Testing protected route...")
                status, response = await make_request("GET", "/api/v1/users/profile", None, token)
                print(f"   Profile Status: {status}")
                print(f"   Profile Response: {response}")
                
                # Check if IDs match
                if user_id and login_user_id:
                    ids_match = str(user_id) == str(login_user_id)
                    print(f"   User ID Match: {ids_match}")
                    
                    if ids_match and status < 400:
                        print(f"\n{Colors.GREEN}✅ Authentication is working correctly!{Colors.END}")
                        return True
    
    print(f"\n{Colors.RED}❌ Authentication has issues that need fixing{Colors.END}")
    return False

async def main():
    success = await diagnostic_test()
    if success:
        print(f"\n{Colors.GREEN}{Colors.BOLD}✅ Ready to proceed with full validation{Colors.END}")
    else:
        print(f"\n{Colors.YELLOW}{Colors.BOLD}⚠️  Authentication needs debugging{Colors.END}")

if __name__ == "__main__":
    asyncio.run(main())

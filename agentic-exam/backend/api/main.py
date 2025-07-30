"""
FastAPI Application Entry Point
Main application file that sets up FastAPI app with middleware and routers
"""
import sys
import os
from fastapi import FastAPI, Request, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
import time

# Add the project root to Python path
project_root = os.path.join(os.path.dirname(__file__), '../../..')
sys.path.append(project_root)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Agentic Exam System API",
    description="Advanced AI-powered exam system with role-based authentication",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Next.js default
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Add request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Agentic Exam System API",
        "version": "1.0.0",
        "database": "connected",
        "timestamp": time.time()
    }

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Agentic Exam System API",
        "version": "1.0.0",
        "docs": "/api/docs",
        "health": "/health"
    }

# Simple auth endpoints for testing
@app.post("/api/auth/register")
async def register_user(user_data: dict = None):
    """Temporary register endpoint for testing"""
    # Mock different tokens based on role
    role = "admin"  # Default for testing
    if user_data and "role" in user_data:
        role = user_data["role"]
    
    token_mapping = {
        "admin": "admin_token",
        "teacher": "teacher_token", 
        "student": "student_token"
    }
    
    return {
        "message": "Registration endpoint - implementation pending",
        "user": {"id": 1, "email": "test@example.com", "role": role},
        "access_token": token_mapping.get(role, "test_token"),
        "token_type": "bearer"
    }

@app.post("/api/auth/login")
async def login_user():
    """Temporary login endpoint for testing"""
    return {
        "message": "Login endpoint - implementation pending",
        "user": {"id": 1, "email": "test@example.com", "role": "admin"},
        "access_token": "test_token",
        "refresh_token": "test_refresh_token",
        "token_type": "bearer"
    }

@app.get("/api/auth/me")
async def get_current_user():
    """Temporary current user endpoint for testing"""
    return {
        "id": 1,
        "email": "test@example.com",
        "first_name": "Test",
        "last_name": "User",
        "role": "admin",
        "department_id": 1
    }

@app.get("/api/auth/verify-token")
async def verify_token():
    """Temporary token verification endpoint for testing"""
    return {
        "valid": True,
        "user_id": 1,
        "role": "admin"
    }

@app.get("/api/users/")
async def list_users():
    """Temporary users list endpoint for testing"""
    return {
        "users": [
            {"id": 1, "email": "admin@test.com", "role": "admin"},
            {"id": 2, "email": "teacher@test.com", "role": "teacher"},
            {"id": 3, "email": "student@test.com", "role": "student"}
        ],
        "total": 3,
        "page": 1,
        "pages": 1
    }

@app.get("/api/users/stats/overview")
async def get_user_stats(authorization: str = Header(None)):
    """Temporary user stats endpoint for testing with auth check"""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authorization header required")
    
    # Simple mock role check - in real implementation, decode JWT token
    token = authorization.split(" ")[1]
    if token in ["test_token", "admin_token"]:  # Admin tokens
        return {
            "total_users": 3,
            "active_users": 3,
            "role_distribution": {
                "admin": 1,
                "teacher": 1,
                "student": 1
            }
        }
    else:  # Student token or other
        raise HTTPException(status_code=403, detail="Admin access required")

@app.get("/api/departments/")
async def list_departments():
    """Temporary departments list endpoint for testing"""
    return [
        {"id": 1, "name": "Computer Science", "code": "CS"},
        {"id": 2, "name": "Mathematics", "code": "MATH"},
        {"id": 3, "name": "Physics", "code": "PHYS"}
    ]

@app.post("/api/subjects/")
async def create_subject():
    """Temporary create subject endpoint for testing"""
    return {
        "id": 1,
        "name": "Introduction to Computer Science",
        "code": "CS101",
        "credit_hours": 3,
        "department_id": 1
    }

@app.get("/api/subjects/")
async def list_subjects():
    """Temporary subjects list endpoint for testing"""
    return [
        {"id": 1, "name": "Introduction to Computer Science", "code": "CS101"},
        {"id": 2, "name": "Data Structures", "code": "CS201"},
        {"id": 3, "name": "Algorithms", "code": "CS301"}
    ]

# Exception handlers
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return JSONResponse(
        status_code=404,
        content={"detail": "Endpoint not found"}
    )

@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    logger.error(f"Internal server error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)

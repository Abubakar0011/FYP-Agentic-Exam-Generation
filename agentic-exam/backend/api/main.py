"""
FastAPI main application for agentic exam system
Day 2 + Day 3: Authentication, User Management & Question Management
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .routers import (
    auth, users, departments, subjects, questions, exams,
    exam_sessions, results, dashboard
)

# Create FastAPI app
app = FastAPI(
    title="Agentic Exam System API",
    description="Complete exam generation and management system",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/v1", tags=["authentication"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(
    departments.router, prefix="/api/v1/departments", tags=["departments"]
)
app.include_router(
    subjects.router, prefix="/api/v1/subjects", tags=["subjects"]
)
app.include_router(
    questions.router, prefix="/api/v1/questions", tags=["questions"]
)  # NEW: Day 3
app.include_router(
    exams.router, prefix="/api/v1/exams", tags=["exams"]
)  # NEW: Day 4
app.include_router(
    exam_sessions.router, prefix="/api/v1", tags=["exam-sessions"]
)  # NEW: Day 7 - Student exam taking functionality
app.include_router(
    results.router, prefix="/api/v1/results", tags=["results"]
)  # NEW: Day 8 - Results management and grading
app.include_router(
    dashboard.router, prefix="/api/v1/dashboard", tags=["dashboard"]
)  # NEW: Day 5 - Dashboard APIs


@app.get("/")
async def root():
    return {
        "message": "Agentic Exam System API - Days 6-8 Backend Complete",
        "features": "Student Portal, Scheduling & Results Management"
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "version": "2.0.0",
        "day": "Days 6-8 Backend Complete",
        "features": [
            "Authentication",
            "User Management",
            "Department Management",
            "Subject Management",
            "Question Management",
            "File Upload",
            "ChromaDB Integration",
            "Exam Generation",
            "Agentic Integration",
            "Student Exam Sessions",  # NEW: Day 6
            "Exam Scheduling",  # NEW: Day 7
            "Publishing System",  # NEW: Day 7
            "Results Management",  # NEW: Day 8
            "Auto Grading",  # NEW: Day 8
            "Manual Grading"  # NEW: Day 8
        ]
    }


@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"message": "Endpoint not found", "success": False}
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"message": "Internal server error", "success": False}
    )

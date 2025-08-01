"""
FastAPI main application for agentic exam system
Day 2 + Day 3: Authentication, User Management & Question Management
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .routers import auth, users, departments, subjects, questions, exams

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
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/v1", tags=["authentication"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(departments.router, prefix="/api/v1/departments", tags=["departments"])
app.include_router(subjects.router, prefix="/api/v1/subjects", tags=["subjects"])
app.include_router(questions.router, prefix="/api/v1/questions", tags=["questions"])  # NEW: Day 3
app.include_router(
    exams.router, prefix="/api/v1/exams", tags=["exams"]
)  # NEW: Day 4


@app.get("/")
async def root():
    return {
        "message": "Agentic Exam System API - Day 4 Complete",
        "features": "Exam Generation & Agentic Integration"
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "version": "2.0.0",
        "day": "Day 4 Complete",
        "features": [
            "Authentication",
            "User Management",
            "Department Management",
            "Subject Management",
            "Question Management",
            "File Upload",
            "ChromaDB Integration",
            "Exam Generation",  # NEW: Day 4
            "Agentic Integration"  # NEW: Day 4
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

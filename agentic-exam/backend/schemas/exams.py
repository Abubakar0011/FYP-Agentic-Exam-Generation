"""
Exam Schemas for Agentic Exam System
Day 4: Exam Generation & Agentic Integration
"""
from datetime import datetime
from decimal import Decimal
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, validator
from enum import Enum


# =====================================================
# ENUMS
# =====================================================

class ExamType(str, Enum):
    MIDTERM = "midterm"
    FINAL = "final"
    QUIZ = "quiz"
    ASSIGNMENT = "assignment"
    PRACTICE = "practice"


class DifficultyLevel(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class ExamStatus(str, Enum):
    DRAFT = "draft"
    REVIEW = "review"
    APPROVED = "approved"
    PUBLISHED = "published"
    ACTIVE = "active"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class QuestionType(str, Enum):
    MCQ = "mcq"
    SHORT_ANSWER = "short_answer"
    ESSAY = "essay"
    TRUE_FALSE = "true_false"
    FILL_BLANK = "fill_blank"


# =====================================================
# EXAM GENERATION REQUEST SCHEMAS
# =====================================================

class QuestionCriteria(BaseModel):
    """Criteria for question selection in exam generation"""
    question_type: QuestionType
    count: int = Field(
        ..., ge=1, le=50, description="Number of questions of this type"
    )
    difficulty_level: Optional[DifficultyLevel] = None
    marks_per_question: int = Field(default=1, ge=1, le=20)
    category_id: Optional[int] = None
    tags: Optional[List[str]] = []
    
    class Config:
        json_schema_extra = {
            "example": {
                "question_type": "mcq",
                "count": 10,
                "difficulty_level": "medium",
                "marks_per_question": 2,
                "category_id": 1,
                "tags": ["algorithms", "sorting"]
            }
        }


class ExamGenerationRequest(BaseModel):
    """Request for generating an exam using agentic workflow"""
    title: str = Field(..., min_length=3, max_length=255)
    description: Optional[str] = None
    subject_id: int = Field(..., description="Subject for the exam")
    exam_type: ExamType
    total_marks: int = Field(default=100, ge=10, le=500)
    duration_minutes: int = Field(default=120, ge=30, le=480)
    instructions: Optional[str] = None
    
    # Question criteria
    question_criteria: List[QuestionCriteria] = Field(..., min_items=1)
    
    # Difficulty distribution (percentages)
    difficulty_distribution: Optional[Dict[DifficultyLevel, int]] = Field(
        default={"easy": 30, "medium": 50, "hard": 20}
    )
    
    # Scheduling
    scheduled_start: Optional[datetime] = None
    scheduled_end: Optional[datetime] = None
    
    # Agentic options
    use_ai_balancing: bool = Field(
        default=True, description="Use AI for question balancing"
    )
    enable_human_review: bool = Field(
        default=True, description="Require human approval"
    )
    
    @validator('difficulty_distribution')
    def validate_difficulty_distribution(cls, v):
        if v and sum(v.values()) != 100:
            raise ValueError("Difficulty distribution must sum to 100%")
        return v
    
    @validator('question_criteria')
    def validate_total_marks(cls, v, values):
        if 'total_marks' in values:
            total_calculated = sum(q.count * q.marks_per_question for q in v)
            if total_calculated != values['total_marks']:
                msg = (f"Total marks mismatch: calculated {total_calculated}, "
                       f"expected {values['total_marks']}")
                raise ValueError(msg)
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "Data Structures Midterm",
                "description": "Midterm exam covering basic data structures",
                "subject_id": 1,
                "exam_type": "midterm",
                "total_marks": 50,
                "duration_minutes": 90,
                "instructions": "Answer all questions. Show your work.",
                "question_criteria": [
                    {
                        "question_type": "mcq",
                        "count": 20,
                        "difficulty_level": "medium",
                        "marks_per_question": 2,
                        "tags": ["arrays", "linked_lists"]
                    },
                    {
                        "question_type": "short_answer",
                        "count": 2,
                        "marks_per_question": 5
                    }
                ],
                "difficulty_distribution": {
                    "easy": 30, "medium": 50, "hard": 20
                },
                "use_ai_balancing": True,
                "enable_human_review": True
            }
        }


# =====================================================
# EXAM CRUD SCHEMAS
# =====================================================

class ExamCreate(BaseModel):
    """Schema for creating a new exam manually"""
    title: str = Field(..., min_length=3, max_length=255)
    description: Optional[str] = None
    subject_id: int
    exam_type: ExamType
    total_marks: int = Field(default=100, ge=1, le=500)
    duration_minutes: int = Field(default=120, ge=30, le=480)
    difficulty_level: DifficultyLevel = DifficultyLevel.MEDIUM
    instructions: Optional[str] = None
    scheduled_start: Optional[datetime] = None
    scheduled_end: Optional[datetime] = None


class ExamUpdate(BaseModel):
    """Schema for updating an existing exam"""
    title: Optional[str] = Field(None, min_length=3, max_length=255)
    description: Optional[str] = None
    exam_type: Optional[ExamType] = None
    total_marks: Optional[int] = Field(None, ge=1, le=500)
    duration_minutes: Optional[int] = Field(None, ge=30, le=480)
    difficulty_level: Optional[DifficultyLevel] = None
    instructions: Optional[str] = None
    scheduled_start: Optional[datetime] = None
    scheduled_end: Optional[datetime] = None
    is_published: Optional[bool] = None
    is_active: Optional[bool] = None


class ExamApproval(BaseModel):
    """Schema for exam approval workflow"""
    approved: bool
    feedback: Optional[str] = None
    modifications_required: Optional[List[str]] = []
    
    class Config:
        json_schema_extra = {
            "example": {
                "approved": True,
                "feedback": "Exam looks good, ready for publication",
                "modifications_required": []
            }
        }


# =====================================================
# EXAM RESPONSE SCHEMAS
# =====================================================

class ExamQuestionInfo(BaseModel):
    """Information about a question in an exam"""
    question_id: str
    question_type: QuestionType
    difficulty_level: DifficultyLevel
    marks: int
    estimated_time_minutes: int
    category: Optional[str] = None
    tags: Optional[List[str]] = []


class ExamResponse(BaseModel):
    """Full exam response with metadata"""
    id: int
    title: str
    description: Optional[str]
    subject_id: int
    subject_name: Optional[str]
    created_by: int
    creator_name: Optional[str]
    exam_type: ExamType
    total_marks: int
    duration_minutes: int
    difficulty_level: DifficultyLevel
    instructions: Optional[str]
    is_published: bool
    is_active: bool
    scheduled_start: Optional[datetime]
    scheduled_end: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    # Stats
    total_questions: Optional[int] = 0
    question_breakdown: Optional[Dict[str, int]] = {}
    
    class Config:
        from_attributes = True


class ExamListResponse(BaseModel):
    """Response for exam listing with pagination"""
    exams: List[ExamResponse]
    total: int
    page: int
    per_page: int
    total_pages: int


class ExamGenerationResponse(BaseModel):
    """Response for exam generation request"""
    exam_id: int
    status: ExamStatus
    message: str
    generation_details: Dict[str, Any]
    questions: List[ExamQuestionInfo]
    estimated_completion_time: int  # minutes
    requires_approval: bool
    
    class Config:
        json_schema_extra = {
            "example": {
                "exam_id": 123,
                "status": "review",
                "message": "Exam generated successfully and pending review",
                "generation_details": {
                    "total_questions": 22,
                    "ai_selected": 20,
                    "manually_added": 2,
                    "difficulty_achieved": {
                        "easy": 32, "medium": 48, "hard": 20
                    }
                },
                "questions": [],
                "estimated_completion_time": 90,
                "requires_approval": True
            }
        }


# =====================================================
# EXPORT SCHEMAS
# =====================================================

class ExamExportRequest(BaseModel):
    """Request for exporting exam"""
    format: str = Field(..., pattern="^(pdf|json|docx)$")
    include_answers: bool = Field(default=False)
    include_metadata: bool = Field(default=True)
    
    class Config:
        json_schema_extra = {
            "example": {
                "format": "pdf",
                "include_answers": False,
                "include_metadata": True
            }
        }


# =====================================================
# FILTER & SEARCH SCHEMAS
# =====================================================

class ExamFilters(BaseModel):
    """Filters for exam listing and searching"""
    subject_id: Optional[int] = None
    exam_type: Optional[ExamType] = None
    difficulty_level: Optional[DifficultyLevel] = None
    is_published: Optional[bool] = None
    is_active: Optional[bool] = None
    created_by: Optional[int] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    search: Optional[str] = Field(
        None, description="Search in title and description"
    )


# =====================================================
# EXAM SESSION SCHEMAS (for Day 6)
# =====================================================

class ExamSessionCreate(BaseModel):
    """Schema for creating an exam session (student taking exam)"""
    exam_id: int


class ExamSessionResponse(BaseModel):
    """Response for exam session"""
    id: int
    exam_id: int
    exam_title: str
    student_id: int
    started_at: datetime
    submitted_at: Optional[datetime]
    duration_taken: Optional[int]
    total_score: Optional[Decimal]
    max_score: Optional[int]
    percentage: Optional[Decimal]
    status: str
    
    class Config:
        from_attributes = True

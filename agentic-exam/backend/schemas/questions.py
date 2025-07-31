"""
Question Management Schemas
Pydantic models for question validation and serialization
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any, Union
from enum import Enum
from datetime import datetime


class DifficultyLevel(str, Enum):
    """Question difficulty levels"""
    easy = "easy"
    medium = "medium"
    hard = "hard"


class QuestionType(str, Enum):
    """Question types supported by the system"""
    multiple_choice = "multiple_choice"
    short_answer = "short_answer"
    long_answer = "long_answer"
    numerical = "numerical"
    true_false = "true_false"
    diagrammatic = "diagrammatic"


class FileFormat(str, Enum):
    """Supported file formats for question upload"""
    csv = "csv"
    excel = "excel"
    json = "json"


# Base Question Schemas
class QuestionBase(BaseModel):
    """Base question schema with common fields"""
    text: str = Field(..., min_length=10, max_length=2000, description="Question text")
    question_type: QuestionType = Field(..., description="Type of question")
    difficulty_level: DifficultyLevel = Field(default=DifficultyLevel.medium, description="Difficulty level")
    marks: int = Field(default=1, ge=1, le=50, description="Marks for the question")
    estimated_time_minutes: int = Field(default=2, ge=1, le=60, description="Estimated time to answer")
    tags: Optional[List[str]] = Field(default=[], description="Tags for categorization")
    options: Optional[List[str]] = Field(default=None, description="Options for MCQ/True-False")
    correct_answer: str = Field(..., min_length=1, description="Correct answer")
    explanation: Optional[str] = Field(default=None, max_length=1000, description="Answer explanation")

    @validator('options')
    def validate_options(cls, v, values):
        """Validate options based on question type"""
        question_type = values.get('question_type')
        
        if question_type in [QuestionType.multiple_choice, QuestionType.true_false]:
            if not v or len(v) < 2:
                raise ValueError(f"{question_type} questions must have at least 2 options")
            
            if question_type == QuestionType.true_false and len(v) != 2:
                raise ValueError("True/False questions must have exactly 2 options")
                
            if question_type == QuestionType.multiple_choice and len(v) < 2:
                raise ValueError("Multiple choice questions must have at least 2 options")
        
        elif question_type in [QuestionType.short_answer, QuestionType.long_answer, 
                              QuestionType.numerical, QuestionType.diagrammatic]:
            # These question types should not have options
            if v is not None and len(v) > 0:
                raise ValueError(f"{question_type} questions should not have options")
        
        return v

    @validator('correct_answer')
    def validate_correct_answer(cls, v, values):
        """Validate correct answer against options for MCQ/True-False"""
        question_type = values.get('question_type')
        options = values.get('options')
        
        if question_type in [QuestionType.multiple_choice, QuestionType.true_false]:
            if options and v not in options:
                raise ValueError("Correct answer must be one of the provided options")
        
        return v


class QuestionCreate(QuestionBase):
    """Schema for creating a new question"""
    subject_id: int = Field(..., gt=0, description="Subject ID")
    category_id: Optional[int] = Field(default=None, description="Question category ID")


class QuestionUpdate(BaseModel):
    """Schema for updating an existing question"""
    text: Optional[str] = Field(None, min_length=10, max_length=2000)
    question_type: Optional[QuestionType] = None
    difficulty_level: Optional[DifficultyLevel] = None
    marks: Optional[int] = Field(None, ge=1, le=50)
    estimated_time_minutes: Optional[int] = Field(None, ge=1, le=60)
    tags: Optional[List[str]] = None
    options: Optional[List[str]] = None
    correct_answer: Optional[str] = Field(None, min_length=1)
    explanation: Optional[str] = Field(None, max_length=1000)
    category_id: Optional[int] = None
    is_active: Optional[bool] = None


class QuestionResponse(QuestionBase):
    """Schema for question response"""
    id: int
    chroma_id: str
    subject_id: int
    subject_name: Optional[str] = None
    category_id: Optional[int] = None
    category_name: Optional[str] = None
    created_by: Optional[int] = None
    creator_name: Optional[str] = None
    usage_count: int = 0
    success_rate: Optional[float] = None
    is_active: bool = True
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# File Upload Schemas
class QuestionFileUpload(BaseModel):
    """Schema for question file upload metadata"""
    file_format: FileFormat
    subject_id: int = Field(..., gt=0)
    category_id: Optional[int] = None
    default_difficulty: DifficultyLevel = DifficultyLevel.medium
    default_marks: int = Field(default=1, ge=1, le=50)
    overwrite_existing: bool = Field(default=False, description="Whether to overwrite existing questions")


class FileUploadResult(BaseModel):
    """Result of file upload operation"""
    success: bool
    message: str
    total_processed: int = 0
    successful_imports: int = 0
    failed_imports: int = 0
    errors: List[str] = []
    question_ids: List[int] = []


# Search and Filtering Schemas
class QuestionFilter(BaseModel):
    """Schema for filtering questions"""
    subject_id: Optional[int] = None
    category_id: Optional[int] = None
    question_type: Optional[QuestionType] = None
    difficulty_level: Optional[DifficultyLevel] = None
    tags: Optional[List[str]] = None
    created_by: Optional[int] = None
    is_active: Optional[bool] = True
    min_marks: Optional[int] = None
    max_marks: Optional[int] = None


class QuestionSearch(BaseModel):
    """Schema for question search"""
    query: str = Field(..., min_length=3, max_length=200, description="Search query")
    subject_id: Optional[int] = None
    limit: int = Field(default=20, ge=1, le=100)
    similarity_threshold: float = Field(default=0.7, ge=0.0, le=1.0)


class QuestionListResponse(BaseModel):
    """Schema for paginated question list response"""
    questions: List[QuestionResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


# Statistics Schemas
class QuestionStats(BaseModel):
    """Question statistics"""
    total_questions: int = 0
    by_difficulty: Dict[str, int] = {}
    by_type: Dict[str, int] = {}
    by_subject: Dict[str, int] = {}
    average_marks: float = 0.0
    average_success_rate: Optional[float] = None


class SubjectQuestionStats(BaseModel):
    """Question statistics for a specific subject"""
    subject_id: int
    subject_name: str
    total_questions: int = 0
    by_difficulty: Dict[str, int] = {}
    by_type: Dict[str, int] = {}
    by_category: Dict[str, int] = {}
    average_marks: float = 0.0
    most_used_tags: List[str] = []

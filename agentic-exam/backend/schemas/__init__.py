"""
Pydantic schemas for authentication and user management
"""
from datetime import datetime, date
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, EmailStr, validator
from enum import Enum

from ..database.models import UserRole


# ============================================================================
# AUTHENTICATION & USER SCHEMAS
# ============================================================================


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserRegisterRequest(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    role: UserRole
    department_id: Optional[int] = None
    employee_id: Optional[str] = None
    student_id: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[date] = None
    
    @validator('employee_id')
    def validate_employee_id(cls, v, values):
        role = values.get('role')
        if role in [UserRole.ADMIN, UserRole.TEACHER] and not v:
            raise ValueError(
                'Employee ID required for admin and teacher roles'
            )
        return v
    
    @validator('student_id')
    def validate_student_id(cls, v, values):
        role = values.get('role')
        if role == UserRole.STUDENT and not v:
            raise ValueError('Student ID required for student role')
        return v


# ============================================================================
# DEPARTMENT SCHEMAS (Day 2 - MISSING)
# ============================================================================


class DepartmentBase(BaseModel):
    name: str
    code: str
    description: Optional[str] = None


class DepartmentCreateRequest(DepartmentBase):
    pass


class DepartmentUpdateRequest(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None


class DepartmentResponse(DepartmentBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class DepartmentWithUsersResponse(DepartmentResponse):
    users: List['UserResponse'] = []
    total_users: int = 0


# Aliases for compatibility
DepartmentCreate = DepartmentCreateRequest
DepartmentUpdate = DepartmentUpdateRequest


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: 'UserResponse'


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str
    confirm_password: str
    
    @validator('confirm_password')
    def passwords_match(cls, v, values):
        if 'new_password' in values and v != values['new_password']:
            raise ValueError('Passwords do not match')
        return v


class MessageResponse(BaseModel):
    message: str
    success: bool = True


class UserResponse(BaseModel):
    id: int
    email: str
    first_name: str
    last_name: str
    role: UserRole
    department_id: Optional[int]
    employee_id: Optional[str]
    student_id: Optional[str]
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime]
    
    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    role: UserRole
    department_id: Optional[int] = None
    employee_id: Optional[str] = None
    student_id: Optional[str] = None


class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    department_id: Optional[int] = None
    employee_id: Optional[str] = None
    is_active: Optional[bool] = None


class UserLogin(BaseModel):
    email: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str


# ============================================================================
# SUBJECT SCHEMAS
# ============================================================================


class SubjectBase(BaseModel):
    name: str
    code: str
    description: Optional[str] = None
    credit_hours: Optional[int] = None
    department_id: int


class SubjectCreate(SubjectBase):
    pass


class SubjectUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None
    credit_hours: Optional[int] = None
    department_id: Optional[int] = None
    is_active: Optional[bool] = None


class SubjectResponse(SubjectBase):
    id: int
    created_by: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class SubjectWithDetailsResponse(SubjectResponse):
    department_name: Optional[str] = None
    creator_name: Optional[str] = None
    question_count: int = 0
    enrollment_count: int = 0


# ============================================================================
# QUESTION SCHEMAS (NEW FOR DAY 3)
# ============================================================================


class QuestionType(str, Enum):
    MCQ = "mcq"
    TRUE_FALSE = "true_false"
    SHORT_ANSWER = "short_answer"
    ESSAY = "essay"
    FILL_BLANK = "fill_blank"
    CODING = "coding"


class DifficultyLevel(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class QuestionBase(BaseModel):
    text: str
    type: QuestionType
    difficulty: DifficultyLevel
    subject_id: int
    topic: str
    marks: int = 1
    time_minutes: Optional[int] = None
    learning_objective: Optional[str] = None
    explanation: Optional[str] = None


class QuestionCreate(QuestionBase):
    options: Optional[List[str]] = None  # For MCQ questions
    correct_answer: str
    tags: Optional[List[str]] = None


class QuestionUpdate(BaseModel):
    text: Optional[str] = None
    type: Optional[QuestionType] = None
    difficulty: Optional[DifficultyLevel] = None
    subject_id: Optional[int] = None
    topic: Optional[str] = None
    marks: Optional[int] = None
    time_minutes: Optional[int] = None
    learning_objective: Optional[str] = None
    explanation: Optional[str] = None
    options: Optional[List[str]] = None
    correct_answer: Optional[str] = None
    tags: Optional[List[str]] = None
    is_active: Optional[bool] = None


class QuestionResponse(QuestionBase):
    id: int
    chromadb_id: str
    created_by: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime]
    
    # Additional fields for response
    options: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    subject_name: Optional[str] = None
    creator_name: Optional[str] = None
    
    class Config:
        from_attributes = True


class QuestionSearchRequest(BaseModel):
    query: Optional[str] = None
    subject_id: Optional[int] = None
    topic: Optional[str] = None
    type: Optional[QuestionType] = None
    difficulty: Optional[DifficultyLevel] = None
    tags: Optional[List[str]] = None
    created_by: Optional[int] = None
    is_active: Optional[bool] = True
    limit: int = 20
    offset: int = 0


class QuestionSearchResponse(BaseModel):
    questions: List[QuestionResponse]
    total: int
    page: int
    pages: int
    has_next: bool
    has_prev: bool


# ============================================================================
# FILE UPLOAD SCHEMAS (NEW FOR DAY 3)
# ============================================================================


class FileUploadResponse(BaseModel):
    filename: str
    file_size: int
    processed_questions: int
    successful_imports: int
    failed_imports: int
    errors: List[str]
    success: bool


class BatchQuestionCreate(BaseModel):
    questions: List[QuestionCreate]
    subject_id: int
    overwrite_subject: bool = False


class QuestionImportResult(BaseModel):
    total_processed: int
    successful_imports: int
    failed_imports: int
    errors: List[Dict[str, Any]]
    imported_questions: List[QuestionResponse]


# ============================================================================
# PAGINATION SCHEMAS
# ============================================================================


class PaginationParams(BaseModel):
    page: int = 1
    per_page: int = 20
    
    @validator('page')
    def validate_page(cls, v):
        if v < 1:
            raise ValueError('Page must be greater than 0')
        return v
    
    @validator('per_page')
    def validate_per_page(cls, v):
        if v < 1 or v > 100:
            raise ValueError('Per page must be between 1 and 100')
        return v


class UserListResponse(BaseModel):
    """Response schema for user list with pagination"""
    users: List[UserResponse]
    total: int
    page: int
    per_page: int
    total_pages: int


# Forward reference resolution
UserResponse.model_rebuild()
TokenResponse.model_rebuild()

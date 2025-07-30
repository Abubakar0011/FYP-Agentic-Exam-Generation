"""
Pydantic schemas for authentication and user management
"""
from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, EmailStr, validator
from enum import Enum

from ..database.models import UserRole


# =====================================================
# AUTH SCHEMAS
# =====================================================

class UserLoginRequest(BaseModel):
    """User login request schema"""
    email: EmailStr
    password: str


class UserRegisterRequest(BaseModel):
    """User registration request schema"""
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    role: UserRole
    department_id: Optional[int] = None
    employee_id: Optional[str] = None
    student_id: Optional[str] = None
    phone: Optional[str] = None
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        return v
    
    @validator('employee_id')
    def validate_employee_id(cls, v, values):
        role = values.get('role')
        if role in [UserRole.TEACHER, UserRole.ADMIN, UserRole.DEPARTMENT_HEAD]:
            if not v:
                raise ValueError('Employee ID is required for staff roles')
        return v
    
    @validator('student_id')
    def validate_student_id(cls, v, values):
        role = values.get('role')
        if role == UserRole.STUDENT:
            if not v:
                raise ValueError('Student ID is required for student role')
        return v


class PasswordChangeRequest(BaseModel):
    """Password change request schema"""
    current_password: str
    new_password: str
    
    @validator('new_password')
    def validate_new_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        return v


class TokenResponse(BaseModel):
    """JWT token response schema"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: 'UserResponse'


class RefreshTokenRequest(BaseModel):
    """Refresh token request schema"""
    refresh_token: str


# =====================================================
# USER SCHEMAS
# =====================================================

class UserBase(BaseModel):
    """Base user schema"""
    email: EmailStr
    first_name: str
    last_name: str
    role: UserRole
    department_id: Optional[int] = None
    employee_id: Optional[str] = None
    student_id: Optional[str] = None
    phone: Optional[str] = None
    profile_picture_url: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[date] = None


class UserCreate(UserBase):
    """User creation schema"""
    password: str
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        return v


class UserUpdate(BaseModel):
    """User update schema"""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    profile_picture_url: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[date] = None
    department_id: Optional[int] = None
    is_active: Optional[bool] = None


class UserResponse(BaseModel):
    """User response schema"""
    id: int
    email: EmailStr
    first_name: str
    last_name: str
    full_name: str
    display_id: str
    role: UserRole
    department_id: Optional[int] = None
    employee_id: Optional[str] = None
    student_id: Optional[str] = None
    phone: Optional[str] = None
    profile_picture_url: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[date] = None
    is_active: bool
    email_verified: bool
    last_login: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    """User list response schema"""
    users: List[UserResponse]
    total: int
    page: int
    per_page: int
    pages: int


# =====================================================
# DEPARTMENT SCHEMAS
# =====================================================

class DepartmentBase(BaseModel):
    """Base department schema"""
    name: str
    code: str
    description: Optional[str] = None


class DepartmentCreate(DepartmentBase):
    """Department creation schema"""
    institution_id: int
    head_of_department: Optional[int] = None


class DepartmentUpdate(BaseModel):
    """Department update schema"""
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None
    head_of_department: Optional[int] = None
    is_active: Optional[bool] = None


class DepartmentResponse(BaseModel):
    """Department response schema"""
    id: int
    name: str
    code: str
    description: Optional[str] = None
    institution_id: int
    head_of_department: Optional[int] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class DepartmentWithUsersResponse(DepartmentResponse):
    """Department response with users"""
    user_count: int
    head: Optional[UserResponse] = None


# =====================================================
# SUBJECT SCHEMAS
# =====================================================

class SubjectBase(BaseModel):
    """Base subject schema"""
    name: str
    code: str
    description: Optional[str] = None
    credit_hours: int = 3


class SubjectCreate(SubjectBase):
    """Subject creation schema"""
    department_id: int


class SubjectUpdate(BaseModel):
    """Subject update schema"""
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None
    credit_hours: Optional[int] = None
    department_id: Optional[int] = None
    is_active: Optional[bool] = None


class SubjectResponse(BaseModel):
    """Subject response schema"""
    id: int
    name: str
    code: str
    description: Optional[str] = None
    credit_hours: int
    department_id: int
    created_by: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class SubjectWithDetailsResponse(SubjectResponse):
    """Subject response with additional details"""
    creator: Optional[UserResponse] = None
    department: Optional[DepartmentResponse] = None
    enrollment_count: int = 0


# =====================================================
# COMMON SCHEMAS
# =====================================================

class MessageResponse(BaseModel):
    """Generic message response"""
    message: str
    success: bool = True


class ErrorResponse(BaseModel):
    """Error response schema"""
    error: bool = True
    message: str
    status_code: int
    details: Optional[dict] = None


class PaginationParams(BaseModel):
    """Pagination parameters"""
    page: int = 1
    per_page: int = 20
    
    @validator('page')
    def validate_page(cls, v):
        if v < 1:
            raise ValueError('Page must be >= 1')
        return v
    
    @validator('per_page')
    def validate_per_page(cls, v):
        if v < 1 or v > 100:
            raise ValueError('Per page must be between 1 and 100')
        return v


# Update forward references
TokenResponse.model_rebuild()

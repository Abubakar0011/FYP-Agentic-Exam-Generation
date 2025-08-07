"""
SQLAlchemy Models for Agentic Exam System
"""
from datetime import datetime, date
from typing import Optional, List
from decimal import Decimal

from sqlalchemy import (
    Column, Integer, String, Text, Boolean, DateTime, Date,
    ForeignKey, Enum, UniqueConstraint
)
from sqlalchemy.types import DECIMAL as SQLDecimal
from sqlalchemy import JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from .base import Base


# =====================================================
# ENUMS
# =====================================================

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    TEACHER = "teacher"
    STUDENT = "student"
    DEPARTMENT_HEAD = "department_head"


class ExamType(str, enum.Enum):
    MIDTERM = "midterm"
    FINAL = "final"
    QUIZ = "quiz"
    ASSIGNMENT = "assignment"
    PRACTICE = "practice"


class DifficultyLevel(str, enum.Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


# =====================================================
# INSTITUTION & ORGANIZATIONAL MODELS
# =====================================================

class Institution(Base):
    __tablename__ = "institutions"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    code = Column(String(50), unique=True, nullable=False)
    address = Column(Text)
    email = Column(String(255))
    phone = Column(String(50))
    website = Column(String(255))
    logo_url = Column(String(500))
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    departments = relationship("Department", back_populates="institution")


class Department(Base):
    __tablename__ = "departments"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    code = Column(String(50), nullable=False)
    description = Column(Text)
    institution_id = Column(Integer, ForeignKey("institutions.id", ondelete="CASCADE"))
    head_of_department = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    __table_args__ = (
        UniqueConstraint('institution_id', 'code', name='_institution_department_code_uc'),
    )
    
    # Relationships
    institution = relationship("Institution", back_populates="departments")
    head = relationship("User", foreign_keys=[head_of_department])
    users = relationship("User", foreign_keys="User.department_id", back_populates="department")
    subjects = relationship("Subject", back_populates="department")


# =====================================================
# USER MODELS
# =====================================================

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    role = Column(Enum(UserRole), nullable=False, index=True)
    department_id = Column(Integer, ForeignKey("departments.id", ondelete="SET NULL"))
    employee_id = Column(String(50), unique=True)
    student_id = Column(String(50), unique=True)
    profile_picture_url = Column(String(500))
    phone = Column(String(50))
    address = Column(Text)
    date_of_birth = Column(Date)
    is_active = Column(Boolean, default=True, index=True)
    email_verified = Column(Boolean, default=False)
    last_login = Column(DateTime)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    department = relationship("Department", foreign_keys=[department_id], back_populates="users")
    sessions = relationship("UserSession", back_populates="user", cascade="all, delete-orphan")
    created_subjects = relationship("Subject", foreign_keys="Subject.created_by", back_populates="creator")
    created_exams = relationship("Exam", foreign_keys="Exam.created_by", back_populates="creator")
    exam_sessions = relationship("ExamSession", back_populates="student")
    enrollments = relationship("Enrollment", back_populates="student")
    
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
    
    @property
    def display_id(self) -> str:
        return self.employee_id if self.employee_id else self.student_id or str(self.id)


class UserSession(Base):
    __tablename__ = "user_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    token_hash = Column(String(255), nullable=False, index=True)
    device_info = Column(Text)
    ip_address = Column(String(50))  # Store IP address as string
    expires_at = Column(DateTime, nullable=False, index=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="sessions")


# =====================================================
# ACADEMIC MODELS
# =====================================================

class Subject(Base):
    __tablename__ = "subjects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    code = Column(String(50), nullable=False)
    description = Column(Text)
    credit_hours = Column(Integer, default=3)
    department_id = Column(Integer, ForeignKey("departments.id", ondelete="CASCADE"))
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    __table_args__ = (
        UniqueConstraint('department_id', 'code', name='_department_subject_code_uc'),
    )
    
    # Relationships
    department = relationship("Department", back_populates="subjects")
    creator = relationship("User", foreign_keys=[created_by], back_populates="created_subjects")
    exams = relationship("Exam", back_populates="subject")
    enrollments = relationship("Enrollment", back_populates="subject")
    question_categories = relationship("QuestionCategory", back_populates="subject")
    question_metadata = relationship("QuestionMetadata", back_populates="subject")


class Enrollment(Base):
    __tablename__ = "enrollments"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    subject_id = Column(Integer, ForeignKey("subjects.id", ondelete="CASCADE"))
    academic_year = Column(String(20), nullable=False)  # e.g., "2024-2025"
    semester = Column(String(20), nullable=False)       # e.g., "Fall", "Spring"
    enrollment_date = Column(DateTime, default=func.now())
    status = Column(String(20), default='active')  # active, completed, dropped
    final_grade = Column(String(5))  # A, B, C, D, F
    
    __table_args__ = (
        UniqueConstraint('student_id', 'subject_id', 'academic_year', 'semester', 
                        name='_student_subject_year_semester_uc'),
    )
    
    # Relationships
    student = relationship("User", back_populates="enrollments")
    subject = relationship("Subject", back_populates="enrollments")


# =====================================================
# EXAM MODELS
# =====================================================

class Exam(Base):
    __tablename__ = "exams"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    subject_id = Column(Integer, ForeignKey("subjects.id", ondelete="CASCADE"))
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))
    exam_type = Column(Enum(ExamType), nullable=False)
    total_marks = Column(Integer, default=100)
    duration_minutes = Column(Integer, default=120)
    difficulty_level = Column(Enum(DifficultyLevel), default=DifficultyLevel.MEDIUM)
    instructions = Column(Text)
    is_published = Column(Boolean, default=False, index=True)
    is_active = Column(Boolean, default=True)
    scheduled_start = Column(DateTime)
    scheduled_end = Column(DateTime)
    # Day 8: Results management fields
    results_released = Column(Boolean, default=False, index=True)
    results_release_date = Column(DateTime)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    subject = relationship("Subject", back_populates="exams")
    creator = relationship("User", foreign_keys=[created_by], back_populates="created_exams")
    sessions = relationship("ExamSession", back_populates="exam", cascade="all, delete-orphan")


class ExamSession(Base):
    __tablename__ = "exam_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    exam_id = Column(Integer, ForeignKey("exams.id", ondelete="CASCADE"))
    student_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    started_at = Column(DateTime, default=func.now())
    submitted_at = Column(DateTime)
    duration_taken = Column(Integer)  # in minutes
    total_score = Column(SQLDecimal(5, 2))
    max_score = Column(Integer)
    percentage = Column(SQLDecimal(5, 2))
    status = Column(String(20), default='in_progress')  # in_progress, submitted, graded, expired
    session_data = Column(JSON)  # Store exam state, answers, etc.
    ip_address = Column(String(50))  # Store IP address as string
    browser_info = Column(Text)
    
    __table_args__ = (
        UniqueConstraint('exam_id', 'student_id', name='_exam_student_session_uc'),
    )
    
    # Relationships
    exam = relationship("Exam", back_populates="sessions")
    student = relationship("User", back_populates="exam_sessions")
    results = relationship("ExamResult", back_populates="session", cascade="all, delete-orphan")


class ExamResult(Base):
    __tablename__ = "exam_results"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("exam_sessions.id", ondelete="CASCADE"))
    question_id = Column(String(100), nullable=False)  # Reference to ChromaDB question
    question_type = Column(String(50), nullable=False)  # mcq, short_answer, essay
    student_answer = Column(Text)
    correct_answer = Column(Text)
    marks_awarded = Column(SQLDecimal(4, 2))
    max_marks = Column(SQLDecimal(4, 2))
    is_correct = Column(Boolean)
    feedback = Column(Text)
    graded_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))
    graded_at = Column(DateTime)
    created_at = Column(DateTime, default=func.now())
    
    # Relationships
    session = relationship("ExamSession", back_populates="results")
    grader = relationship("User", foreign_keys=[graded_by])


# =====================================================
# QUESTION BANK MODELS
# =====================================================

class QuestionCategory(Base):
    __tablename__ = "question_categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    subject_id = Column(Integer, ForeignKey("subjects.id", ondelete="CASCADE"))
    parent_category_id = Column(Integer, ForeignKey("question_categories.id", ondelete="CASCADE"))
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    
    __table_args__ = (
        UniqueConstraint('subject_id', 'name', name='_subject_category_name_uc'),
    )
    
    # Relationships
    subject = relationship("Subject", back_populates="question_categories")
    parent_category = relationship("QuestionCategory", remote_side=[id])
    question_metadata = relationship("QuestionMetadata", back_populates="category")


class QuestionMetadata(Base):
    __tablename__ = "question_metadata"
    
    id = Column(Integer, primary_key=True, index=True)
    chroma_id = Column(String(255), unique=True, nullable=False)  # ChromaDB document ID
    subject_id = Column(Integer, ForeignKey("subjects.id", ondelete="CASCADE"))
    category_id = Column(Integer, ForeignKey("question_categories.id", ondelete="SET NULL"))
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))
    question_type = Column(String(50), nullable=False, index=True)
    difficulty_level = Column(Enum(DifficultyLevel), default=DifficultyLevel.MEDIUM, index=True)
    marks = Column(Integer, default=1)
    estimated_time_minutes = Column(Integer, default=2)
    tags = Column(JSON)  # JSON array of tags for filtering
    usage_count = Column(Integer, default=0)
    success_rate = Column(SQLDecimal(4, 2))  # Percentage of students who got it right
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    subject = relationship("Subject", back_populates="question_metadata")
    category = relationship("QuestionCategory", back_populates="question_metadata")
    creator = relationship("User", foreign_keys=[created_by])


# =====================================================
# SYSTEM MODELS
# =====================================================

class SystemSetting(Base):
    __tablename__ = "system_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    setting_key = Column(String(100), unique=True, nullable=False)
    setting_value = Column(Text, nullable=False)
    description = Column(Text)
    data_type = Column(String(20), default='string')  # string, integer, boolean, json
    is_public = Column(Boolean, default=False)  # Can students see this setting?
    updated_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    updater = relationship("User", foreign_keys=[updated_by])

"""
Pydantic schemas for Results Management
Day 8: Results Management & Grading
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from decimal import Decimal


# =====================================================
# RESULT CREATION & UPDATES
# =====================================================

class ExamResultCreate(BaseModel):
    """Schema for creating exam results"""
    question_id: str = Field(..., description="Question identifier")
    question_type: str = Field(..., description="Type of question (mcq, short_answer, essay)")
    student_answer: Optional[str] = Field(None, description="Student's answer")
    correct_answer: Optional[str] = Field(None, description="Correct answer for comparison")
    max_marks: Decimal = Field(..., description="Maximum marks for this question")


class ExamResultUpdate(BaseModel):
    """Schema for updating exam results"""
    marks_awarded: Optional[Decimal] = Field(None, description="Marks awarded to student")
    feedback: Optional[str] = Field(None, description="Feedback for the answer")
    is_correct: Optional[bool] = Field(None, description="Whether the answer is correct")


class ExamResultResponse(BaseModel):
    """Schema for exam result response"""
    id: int
    session_id: int
    question_id: str
    question_type: str
    student_answer: Optional[str]
    marks_awarded: Optional[float]
    max_marks: float
    is_correct: Optional[bool]
    feedback: Optional[str]
    graded_by: Optional[int]
    graded_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


# =====================================================
# GRADING INTERFACES
# =====================================================

class ExamGradingRequest(BaseModel):
    """Schema for manual grading request"""
    marks_awarded: Decimal = Field(..., ge=0, description="Marks to award (>= 0)")
    feedback: Optional[str] = Field(None, description="Feedback for the student")


class ExamGradingResponse(BaseModel):
    """Schema for grading interface response"""
    result_id: int
    session_id: int
    student_name: str
    exam_title: str
    question_id: str
    question_type: str
    student_answer: Optional[str]
    max_marks: float
    current_marks: float
    feedback: Optional[str]
    submitted_at: datetime


# =====================================================
# RESULT RELEASE CONTROL
# =====================================================

class ResultReleaseRequest(BaseModel):
    """Schema for releasing/hiding exam results"""
    release_results: bool = Field(..., description="Whether to release results to students")
    notification_message: Optional[str] = Field(None, description="Optional message for students")


# =====================================================
# RESULT SUMMARIES & ANALYTICS
# =====================================================

class ResultSummaryResponse(BaseModel):
    """Schema for exam result summary"""
    exam_id: int
    exam_title: str
    total_students: int
    completed_students: int
    average_score: float
    highest_score: float
    lowest_score: float
    results_released: bool
    grading_complete: bool


class StudentResultResponse(BaseModel):
    """Schema for detailed student results"""
    session_id: int
    exam_title: str
    student_name: str
    total_marks: float
    max_marks: float
    percentage: float
    completed_at: Optional[datetime]
    results: List[Dict[str, Any]]


# =====================================================
# BULK GRADING
# =====================================================

class BulkGradingRequest(BaseModel):
    """Schema for bulk grading operations"""
    results: List[Dict[str, Any]] = Field(..., description="List of result IDs and grades")


class BulkGradingResponse(BaseModel):
    """Schema for bulk grading response"""
    total_processed: int
    successful: int
    failed: int
    errors: List[str]


# =====================================================
# ANALYTICS & REPORTS
# =====================================================

class ExamAnalyticsResponse(BaseModel):
    """Schema for exam analytics"""
    exam_id: int
    exam_title: str
    total_questions: int
    mcq_questions: int
    subjective_questions: int
    average_completion_time: Optional[float]
    difficulty_distribution: Dict[str, int]
    score_distribution: Dict[str, int]
    question_performance: List[Dict[str, Any]]


class ReportCardData(BaseModel):
    """Schema for student report card"""
    session_id: int
    exam_details: Dict[str, Any]
    student_details: Dict[str, Any]
    performance: Dict[str, Any]
    question_breakdown: List[Dict[str, Any]]
    recommendations: Optional[List[str]]


# =====================================================
# FEEDBACK MANAGEMENT
# =====================================================

class FeedbackRequest(BaseModel):
    """Schema for adding feedback to results"""
    result_id: int
    feedback: str = Field(..., max_length=1000, description="Feedback text")
    is_public: bool = Field(True, description="Whether feedback is visible to student")


class FeedbackResponse(BaseModel):
    """Schema for feedback response"""
    id: int
    result_id: int
    feedback: str
    is_public: bool
    created_by: int
    created_at: datetime

    class Config:
        from_attributes = True

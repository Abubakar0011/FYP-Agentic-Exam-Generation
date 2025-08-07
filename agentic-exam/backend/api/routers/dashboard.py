"""
Dashboard Statistics API Router
FastAPI routes for dashboard statistics and analytics
"""

from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.database.base import get_db
from backend.auth.manager import AuthManager
from backend.database.models import (
    User, QuestionMetadata, Subject, Exam, ExamSession
)
import logging

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Dashboard"])


@router.get("/teacher/stats", response_model=Dict[str, Any])
async def get_teacher_dashboard_stats(
    current_user: User = Depends(AuthManager.get_current_user),
    db: Session = Depends(get_db)
):
    """Get teacher dashboard statistics"""
    try:
        # Only teachers can access teacher stats
        if current_user.role != "teacher":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only teachers can access teacher statistics"
            )
        
        # Get question count for this teacher
        total_questions = db.query(func.count(QuestionMetadata.id)).filter(
            QuestionMetadata.created_by == current_user.id
        ).scalar() or 0
        
        # Get active exams count for this teacher
        active_exams = db.query(func.count(Exam.id)).filter(
            Exam.created_by == current_user.id,
            Exam.is_active.is_(True)
        ).scalar() or 0
        
        # Get total students in teacher's department
        total_students = db.query(func.count(User.id)).filter(
            User.role == "student",
            User.department_id == current_user.department_id
        ).scalar() or 0
        
        # Get total subjects in teacher's department
        total_subjects = db.query(func.count(Subject.id)).filter(
            Subject.department_id == current_user.department_id,
            Subject.is_active.is_(True)
        ).scalar() or 0
        
        return {
            "totalQuestions": total_questions,
            "activeExams": active_exams,
            "totalStudents": total_students,
            "totalSubjects": total_subjects,
        }
        
    except Exception as e:
        logger.error(f"Error fetching teacher dashboard stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch dashboard statistics"
        )


@router.get("/student/stats", response_model=Dict[str, Any])
async def get_student_dashboard_stats(
    current_user: User = Depends(AuthManager.get_current_user),
    db: Session = Depends(get_db)
):
    """Get student dashboard statistics"""
    try:
        # Only students can access student stats
        if current_user.role != "student":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only students can access student statistics"
            )
        
        # Get available exams for this student's department
        available_exams = db.query(func.count(Exam.id)).filter(
            Exam.is_active.is_(True),
            # Add department filtering if needed
        ).scalar() or 0
        
        # Get completed exams for this student
        completed_exams = db.query(func.count(ExamSession.id)).filter(
            ExamSession.student_id == current_user.id,
            ExamSession.status == "completed"
        ).scalar() or 0
        
        # Calculate average score
        avg_score_result = db.query(func.avg(ExamSession.total_score)).filter(
            ExamSession.student_id == current_user.id,
            ExamSession.status == "completed"
        ).scalar()
        
        average_score = (
            round(float(avg_score_result)) if avg_score_result else 0
        )
        
        # Get upcoming exams (scheduled for future)
        upcoming_exams = db.query(func.count(Exam.id)).filter(
            Exam.is_active.is_(True),
            # Add future date filtering if needed
        ).scalar() or 0
        
        return {
            "availableExams": available_exams,
            "completedExams": completed_exams,
            "averageScore": average_score,
            "upcomingExams": upcoming_exams,
        }
        
    except Exception as e:
        logger.error(f"Error fetching student dashboard stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch dashboard statistics"
        )

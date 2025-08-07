"""
Results Management Router
Day 8: Results Management & Grading
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from typing import Dict, Any
from datetime import datetime

from backend.database.base import get_db
from backend.database.models import (
    ExamResult, ExamSession, Exam, User
)
from backend.auth.manager import AuthManager

router = APIRouter(tags=["results"])


# =====================================================
# RESULT SUBMISSION & AUTO-GRADING
# =====================================================

@router.post("/submit/{session_id}")
async def submit_exam_results(
    session_id: int,
    results_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(AuthManager.get_current_user)
):
    """Submit exam results for auto-grading and processing"""
    # Verify the exam session belongs to the current user
    session = db.query(ExamSession).filter(
        and_(
            ExamSession.id == session_id,
            ExamSession.student_id == current_user.id
        )
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=404,
            detail="Exam session not found or not accessible"
        )
    
    # Check if session is completed
    if session.status != "in_progress":
        raise HTTPException(
            status_code=400,
            detail="Cannot submit results for non-active session"
        )
    
    # Process and save results
    answers = results_data.get("answers", {})
    processed_count = 0
    
    for question_id, answer_data in answers.items():
        # Check if result already exists
        existing_result = db.query(ExamResult).filter(
            and_(
                ExamResult.session_id == session_id,
                ExamResult.question_id == question_id
            )
        ).first()
        
        if existing_result:
            continue  # Skip if already submitted
        
        # Create new result
        exam_result = ExamResult(
            session_id=session_id,
            question_id=question_id,
            question_type=answer_data.get("type", "mcq"),
            student_answer=str(answer_data.get("answer", "")),
            correct_answer=answer_data.get("correct_answer"),
            max_marks=float(answer_data.get("max_marks", 1.0)),
            marks_awarded=0,  # Will be calculated by auto-grading
            is_correct=False,  # Will be determined by auto-grading
            created_at=datetime.utcnow()
        )
        
        db.add(exam_result)
        processed_count += 1
    
    # Commit results first
    db.commit()
    
    # Auto-grade MCQ questions immediately
    auto_grade_mcq_questions(session_id, db)
    
    # Update session status
    session.status = "completed"
    session.submitted_at = datetime.utcnow()
    db.commit()
    
    return {
        "message": "Results submitted successfully",
        "session_id": session_id,
        "results_count": processed_count,
        "status": "completed"
    }


def auto_grade_mcq_questions(session_id: int, db: Session):
    """Auto-grade MCQ questions for a session"""
    results = db.query(ExamResult).filter(
        and_(
            ExamResult.session_id == session_id,
            ExamResult.question_type == "mcq"
        )
    ).all()
    
    total_marks = 0
    
    for result in results:
        if result.student_answer and result.correct_answer:
            student_ans = result.student_answer.strip().upper()
            correct_ans = result.correct_answer.strip().upper()
            
            if student_ans == correct_ans:
                result.marks_awarded = result.max_marks
                result.is_correct = True
            else:
                result.marks_awarded = 0
                result.is_correct = False
            
            result.graded_at = datetime.utcnow()
            total_marks += float(result.marks_awarded or 0)
    
    # Update session with auto-graded marks
    session = db.query(ExamSession).filter(ExamSession.id == session_id).first()
    if session:
        # Calculate total from all results (including manually graded ones)
        all_results = db.query(ExamResult).filter(
            ExamResult.session_id == session_id
        ).all()
        session_total = sum(float(r.marks_awarded or 0) for r in all_results)
        session.score = session_total
    
    db.commit()


# =====================================================
# TEACHER GRADING INTERFACE
# =====================================================

@router.get("/pending-grading")
def get_pending_grading(
    exam_id: int = None,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(AuthManager.get_current_user)
):
    """Get exam results that require manual grading"""
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="Only teachers and admins can view grading queue"
        )
    
    query = db.query(ExamResult).join(ExamSession).join(Exam)
    
    # Filter by teacher's exams if not admin
    if current_user.role == "teacher":
        query = query.filter(Exam.created_by == current_user.id)
    
    # Apply filters
    if exam_id:
        query = query.filter(Exam.id == exam_id)
    
    # Filter for manual grading required
    query = query.filter(
        and_(
            ExamResult.question_type.in_(["short_answer", "essay"]),
            or_(
                ExamResult.graded_at.is_(None),
                ExamResult.marks_awarded.is_(None)
            )
        )
    )
    
    results = query.order_by(ExamResult.created_at).offset(offset).limit(limit).all()
    
    grading_data = []
    for result in results:
        grading_data.append({
            "result_id": result.id,
            "session_id": result.session_id,
            "student_name": result.session.student.full_name,
            "exam_title": result.session.exam.title,
            "question_id": result.question_id,
            "question_type": result.question_type,
            "student_answer": result.student_answer,
            "max_marks": float(result.max_marks),
            "current_marks": float(result.marks_awarded or 0),
            "feedback": result.feedback,
            "submitted_at": result.created_at.isoformat()
        })
    
    return {"data": grading_data}


@router.put("/grade/{result_id}")
def grade_result(
    result_id: int,
    grade_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(AuthManager.get_current_user)
):
    """Grade a specific exam result"""
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="Only teachers and admins can grade questions"
        )
    
    result = db.query(ExamResult).join(ExamSession).join(Exam).filter(
        ExamResult.id == result_id
    ).first()
    
    if not result:
        raise HTTPException(status_code=404, detail="Result not found")
    
    # Check if teacher has permission to grade this exam
    if current_user.role == "teacher" and result.session.exam.created_by != current_user.id:
        raise HTTPException(
            status_code=403, 
            detail="Not authorized to grade this exam"
        )
    
    # Extract grading data
    marks_awarded = grade_data.get("marks_awarded")
    feedback = grade_data.get("feedback", "")
    
    if marks_awarded is None:
        raise HTTPException(
            status_code=400,
            detail="marks_awarded is required"
        )
    
    # Validate marks
    if marks_awarded < 0 or marks_awarded > result.max_marks:
        raise HTTPException(
            status_code=400, 
            detail=f"Marks must be between 0 and {result.max_marks}"
        )
    
    # Update the result
    result.marks_awarded = marks_awarded
    result.feedback = feedback
    result.graded_by = current_user.id
    result.graded_at = datetime.utcnow()
    result.is_correct = marks_awarded == result.max_marks
    
    db.commit()
    
    # Recalculate session total
    session_results = db.query(ExamResult).filter(
        ExamResult.session_id == result.session_id
    ).all()
    session_total = sum(float(r.marks_awarded or 0) for r in session_results)
    
    result.session.score = session_total
    db.commit()
    
    return {
        "success": True,
        "message": "Result graded successfully",
        "result_id": result_id,
        "marks_awarded": marks_awarded,
        "session_total": session_total
    }


# =====================================================
# RESULT RELEASE CONTROL
# =====================================================

@router.post("/release/{exam_id}")
def release_exam_results(
    exam_id: int,
    release_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(AuthManager.get_current_user)
):
    """Release or hide exam results"""
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="Only teachers and admins can release results"
        )
    
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="Exam not found")
    
    # Check permission
    if current_user.role == "teacher" and exam.created_by != current_user.id:
        raise HTTPException(
            status_code=403, 
            detail="Not authorized to release results"
        )
    
    release_results = release_data.get("release_results", False)
    
    # Update exam result release status
    exam.results_released = release_results
    exam.results_release_date = datetime.utcnow() if release_results else None
    
    db.commit()
    
    return {
        "message": f"Results {'released' if release_results else 'hidden'} successfully",
        "exam_id": exam_id,
        "results_released": exam.results_released,
        "release_date": exam.results_release_date.isoformat() if exam.results_release_date else None
    }


# =====================================================
# RESULT VIEWING & SUMMARY
# =====================================================

@router.get("/exam/{exam_id}/summary")
def get_exam_result_summary(
    exam_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(AuthManager.get_current_user)
):
    """Get comprehensive result summary for an exam"""
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="Only teachers and admins can view result summaries"
        )
    
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="Exam not found")
    
    # Check permission
    if current_user.role == "teacher" and exam.created_by != current_user.id:
        raise HTTPException(
            status_code=403, 
            detail="Not authorized to view results"
        )
    
    # Get all completed sessions for this exam
    sessions = db.query(ExamSession).filter(
        and_(
            ExamSession.exam_id == exam_id,
            ExamSession.status == "completed"
        )
    ).all()
    
    if not sessions:
        return {
            "exam_id": exam_id,
            "exam_title": exam.title,
            "total_students": 0,
            "completed_students": 0,
            "average_score": 0.0,
            "highest_score": 0.0,
            "lowest_score": 0.0,
            "results_released": exam.results_released or False,
            "grading_complete": True
        }
    
    scores = [float(session.score or 0) for session in sessions]
    
    # Check if grading is complete
    pending_grading = db.query(ExamResult).join(ExamSession).filter(
        and_(
            ExamSession.exam_id == exam_id,
            ExamResult.question_type.in_(["short_answer", "essay"]),
            ExamResult.graded_at.is_(None)
        )
    ).count()
    
    return {
        "exam_id": exam_id,
        "exam_title": exam.title,
        "total_students": len(sessions),
        "completed_students": len(sessions),
        "average_score": sum(scores) / len(scores) if scores else 0.0,
        "highest_score": max(scores) if scores else 0.0,
        "lowest_score": min(scores) if scores else 0.0,
        "results_released": exam.results_released or False,
        "grading_complete": pending_grading == 0
    }


@router.get("/session/{session_id}")
def get_student_results(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(AuthManager.get_current_user)
):
    """Get detailed results for a specific student exam session"""
    session = db.query(ExamSession).filter(ExamSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Check permission - students can only view their own results
    if current_user.role == "student" and session.student_id != current_user.id:
        raise HTTPException(
            status_code=403, 
            detail="Not authorized to view these results"
        )
    
    # Check if results are released (for students)
    if current_user.role == "student" and not session.exam.results_released:
        raise HTTPException(
            status_code=403, 
            detail="Results not yet released"
        )
    
    # Get all results for this session
    results = db.query(ExamResult).filter(
        ExamResult.session_id == session_id
    ).order_by(ExamResult.created_at).all()
    
    total_marks = sum(float(result.marks_awarded or 0) for result in results)
    max_total_marks = sum(float(result.max_marks) for result in results)
    
    result_details = []
    for result in results:
        result_details.append({
            "question_id": result.question_id,
            "question_type": result.question_type,
            "student_answer": result.student_answer,
            "marks_awarded": float(result.marks_awarded or 0),
            "max_marks": float(result.max_marks),
            "is_correct": result.is_correct,
            "feedback": result.feedback
        })
    
    return {
        "session_id": session_id,
        "exam_title": session.exam.title,
        "student_name": session.student.full_name,
        "total_marks": total_marks,
        "max_marks": max_total_marks,
        "percentage": round((total_marks / max_total_marks * 100), 2) if max_total_marks > 0 else 0,
        "completed_at": session.submitted_at.isoformat() if session.submitted_at else None,
        "results": result_details
    }


# =====================================================
# STUDENT RESULTS OVERVIEW
# =====================================================

@router.get("/student/my-results")
def get_my_results(
    db: Session = Depends(get_db),
    current_user: User = Depends(AuthManager.get_current_user)
):
    """Get all exam results for current student"""
    if current_user.role != "student":
        raise HTTPException(
            status_code=403,
            detail="Only students can access this endpoint"
        )
    
    # Get all completed sessions for the student
    sessions = db.query(ExamSession).join(Exam).filter(
        and_(
            ExamSession.student_id == current_user.id,
            ExamSession.status == "completed"
            # TODO: Add results_released filter when database is migrated
            # Exam.results_released == True
        )
    ).order_by(desc(ExamSession.submitted_at)).all()
    
    results_data = []
    for session in sessions:
        # Calculate percentage
        total_marks = float(session.score or 0)
        max_marks = 0
        
        # Get max marks from results
        session_results = db.query(ExamResult).filter(
            ExamResult.session_id == session.id
        ).all()
        max_marks = sum(float(r.max_marks) for r in session_results)
        
        percentage = (total_marks / max_marks * 100) if max_marks > 0 else 0
        
        results_data.append({
            "session_id": session.id,
            "exam_id": session.exam_id,
            "exam_title": session.exam.title,
            "subject": session.exam.subject.name,
            "total_marks": total_marks,
            "max_marks": max_marks,
            "percentage": round(percentage, 2),
            "completed_at": session.submitted_at.isoformat() if session.submitted_at else None,
            "duration_taken": session.duration_taken
        })
    
    return {
        "data": {
            "student_id": current_user.id,
            "student_name": current_user.full_name,
            "total_exams": len(results_data),
            "results": results_data
        }
    }


# =====================================================
# REPORT CARD GENERATION
# =====================================================

@router.get("/report-card/{session_id}")
def generate_report_card(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(AuthManager.get_current_user)
):
    """Generate a detailed report card for a student session"""
    session = db.query(ExamSession).filter(ExamSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Check permission
    if current_user.role == "student" and session.student_id != current_user.id:
        raise HTTPException(
            status_code=403, 
            detail="Not authorized to view this report"
        )
    
    if current_user.role == "student" and not session.exam.results_released:
        raise HTTPException(
            status_code=403, 
            detail="Results not yet released"
        )
    
    # Get detailed results
    results = db.query(ExamResult).filter(
        ExamResult.session_id == session_id
    ).all()
    
    total_marks = sum(float(result.marks_awarded or 0) for result in results)
    max_total_marks = sum(float(result.max_marks) for result in results)
    
    # Calculate grade based on percentage
    percentage = (total_marks / max_total_marks * 100) if max_total_marks > 0 else 0
    
    if percentage >= 90:
        grade = "A+"
    elif percentage >= 80:
        grade = "A"
    elif percentage >= 70:
        grade = "B"
    elif percentage >= 60:
        grade = "C"
    elif percentage >= 50:
        grade = "D"
    else:
        grade = "F"
    
    report_data = {
        "session_id": session_id,
        "exam_details": {
            "title": session.exam.title,
            "subject": session.exam.subject.name,
            "duration": session.exam.duration_minutes,
            "total_questions": len(results)
        },
        "student_details": {
            "name": session.student.full_name,
            "email": session.student.email,
            "student_id": getattr(session.student, 'student_id', None)
        },
        "performance": {
            "total_marks": total_marks,
            "max_marks": max_total_marks,
            "percentage": round(percentage, 2),
            "grade": grade,
            "completed_at": session.submitted_at.isoformat() if session.submitted_at else None
        },
        "question_breakdown": []
    }
    
    for result in results:
        report_data["question_breakdown"].append({
            "question_id": result.question_id,
            "question_type": result.question_type,
            "marks_awarded": float(result.marks_awarded or 0),
            "max_marks": float(result.max_marks),
            "is_correct": result.is_correct,
            "feedback": result.feedback
        })
    
    return report_data

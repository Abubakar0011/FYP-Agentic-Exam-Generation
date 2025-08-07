from datetime import datetime, timedelta
from typing import Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import uuid4

from ...database.base import get_db
from ...auth.manager import AuthManager
from ...database.models import User, Exam, ExamSession

router = APIRouter()


class ExamSessionManager:
    """Manages exam sessions and student attempts"""

    def __init__(self, db: Session):
        self.db = db

    def can_student_start_exam(self, exam_id: str, student_id: str) -> Dict[str, Any]:
        """Check if student can start the exam"""
        exam = self.db.query(Exam).filter(Exam.id == exam_id).first()
        if not exam:
            return {"can_start": False, "reason": "Exam not found"}

        # Check if exam is published and active
        if not exam.is_published or not exam.is_active:
            return {"can_start": False, "reason": "Exam is not available"}

        # Check if student has already completed this exam
        existing_session = self.db.query(ExamSession).filter(
            ExamSession.exam_id == exam_id,
            ExamSession.student_id == student_id,
            ExamSession.status.in_(["submitted", "graded"])
        ).first()

        if existing_session:
            return {
                "can_start": False,
                "reason": "You have already completed this exam"
            }

        # Check time restrictions (if any)
        now = datetime.utcnow()
        if exam.scheduled_start and now < exam.scheduled_start:
            return {
                "can_start": False,
                "reason": "Exam has not started yet",
                "start_time": exam.scheduled_start
            }

        if exam.scheduled_end and now > exam.scheduled_end:
            return {"can_start": False, "reason": "Exam has ended"}

        return {"can_start": True}

    def start_exam_session(self, exam_id: str, student_id: str) -> Dict[str, Any]:
        """Start a new exam session for student"""
        # Check if student can start
        can_start = self.can_student_start_exam(exam_id, student_id)
        if not can_start["can_start"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=can_start["reason"]
            )

        exam = self.db.query(Exam).filter(Exam.id == exam_id).first()

        # Check for existing in-progress session
        existing_session = self.db.query(ExamSession).filter(
            ExamSession.exam_id == exam_id,
            ExamSession.student_id == student_id,
            ExamSession.status == "in_progress"
        ).first()

        if existing_session:
            # Resume existing session
            time_elapsed = (datetime.utcnow() - existing_session.started_at).total_seconds()
            time_remaining = max(0, (exam.duration_minutes * 60) - time_elapsed)

            session_data = existing_session.session_data or {}

            return {
                "id": str(existing_session.id),
                "exam_id": exam_id,
                "exam_title": exam.title,
                "student_id": student_id,
                "start_time": existing_session.started_at.isoformat(),
                "end_time": None,
                "duration_minutes": exam.duration_minutes,
                "time_remaining": int(time_remaining),
                "current_question": session_data.get("current_question", 0),
                "answers": session_data.get("answers", {}),
                "status": existing_session.status,
                "questions": self._get_exam_questions(exam_id)
            }

        # Create new session
        session = ExamSession(
            exam_id=exam_id,
            student_id=student_id,
            started_at=datetime.utcnow(),
            status="in_progress",
            session_data={
                "answers": {},
                "current_question": 0,
                "auto_save_enabled": True
            }
        )

        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)

        return {
            "id": str(session.id),
            "exam_id": exam_id,
            "exam_title": exam.title,
            "student_id": student_id,
            "start_time": session.started_at.isoformat(),
            "end_time": None,
            "duration_minutes": exam.duration_minutes,
            "time_remaining": exam.duration_minutes * 60,
            "current_question": 0,
            "answers": {},
            "status": "in_progress",
            "questions": self._get_exam_questions(exam_id)
        }

    def save_progress(self, session_id: str, progress: Dict[str, Any]) -> bool:
        """Save student's exam progress"""
        session = self.db.query(ExamSession).filter(
            ExamSession.id == session_id,
            ExamSession.status == "in_progress"
        ).first()

        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Exam session not found or already completed"
            )

        # Update session with progress
        session_data = session.session_data or {}
        session_data.update({
            "answers": progress.get("answers", {}),
            "current_question": progress.get("current_question", 0),
            "last_saved": datetime.utcnow().isoformat()
        })
        session.session_data = session_data

        self.db.commit()
        return True

    def submit_exam(self, session_id: str, submission: Dict[str, Any]) -> Dict[str, Any]:
        """Submit the exam"""
        session = self.db.query(ExamSession).filter(
            ExamSession.id == session_id
        ).first()

        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Exam session not found"
            )

        if session.status in ["submitted", "graded"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Exam already submitted"
            )

        # Calculate duration taken
        time_taken = datetime.utcnow() - session.started_at
        duration_minutes = int(time_taken.total_seconds() / 60)

        # Update session with final answers and submission
        session_data = session.session_data or {}
        session_data.update({
            "answers": submission.get("answers", {}),
            "submission_type": submission.get("submission_type", "manual"),
            "submitted_at": datetime.utcnow().isoformat()
        })

        session.session_data = session_data
        session.submitted_at = datetime.utcnow()
        session.status = "submitted"
        session.duration_taken = duration_minutes

        self.db.commit()

        # Trigger auto-grading for MCQ questions
        self._trigger_auto_grading(session_id)

        return {
            "success": True,
            "attempt_id": session_id,
            "submitted_at": session.submitted_at.isoformat()
        }

    def _get_exam_questions(self, exam_id: str) -> List[Dict[str, Any]]:
        """Get questions for the exam"""
        # This is a placeholder - you'll need to implement based on your question storage
        # For now, return mock questions
        return [
            {
                "id": "q1",
                "question_text": "What is the capital of France?",
                "question_type": "mcq",
                "options": ["London", "Berlin", "Paris", "Madrid"],
                "marks": 2
            },
            {
                "id": "q2",
                "question_text": "Explain the concept of object-oriented programming.",
                "question_type": "subjective",
                "marks": 10
            }
        ]

    def _trigger_auto_grading(self, session_id: str):
        """Trigger auto-grading for MCQ questions"""
        # This will be implemented in the grading system
        # For now, just mark that auto-grading is needed
        pass

# API Endpoints


@router.post("/exams/{exam_id}/start", response_model=Dict[str, Any])
async def start_exam(
    exam_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(AuthManager.get_current_user)
):
    """Start an exam session for the current student"""
    if current_user.role not in ["student"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can take exams"
        )

    session_manager = ExamSessionManager(db)
    session_data = session_manager.start_exam_session(
        exam_id, str(current_user.id)
    )

    return {"data": session_data}


@router.put("/exam-sessions/{session_id}/progress")
async def save_exam_progress(
    session_id: str,
    progress: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(AuthManager.get_current_user)
):
    """Save exam progress (auto-save)"""
    session_manager = ExamSessionManager(db)

    # Verify session belongs to current user
    session = db.query(ExamSession).filter(
        ExamSession.id == session_id,
        ExamSession.student_id == str(current_user.id)
    ).first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exam session not found"
        )

    success = session_manager.save_progress(session_id, progress)
    return {"success": success}


@router.post("/exam-sessions/{session_id}/submit")
async def submit_exam(
    session_id: str,
    submission: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(AuthManager.get_current_user)
):
    """Submit the exam"""
    session_manager = ExamSessionManager(db)

    # Verify session belongs to current user
    session = db.query(ExamSession).filter(
        ExamSession.id == session_id,
        ExamSession.student_id == str(current_user.id)
    ).first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exam session not found"
        )

    result = session_manager.submit_exam(session_id, submission)
    return result


@router.get("/exam-sessions/{session_id}/status")
async def get_exam_session_status(
    session_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(AuthManager.get_current_user)
):
    """Get current exam session status and remaining time"""
    session = db.query(ExamSession).filter(
        ExamSession.id == session_id,
        ExamSession.student_id == str(current_user.id)
    ).first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exam session not found"
        )

    exam = db.query(Exam).filter(Exam.id == session.exam_id).first()
    
    # Calculate time remaining
    time_elapsed = (datetime.utcnow() - session.started_at).total_seconds()
    time_remaining = max(0, (exam.duration_minutes * 60) - time_elapsed)
    
    session_data = session.session_data or {}
    
    return {
        "data": {
            "id": str(session.id),
            "exam_id": session.exam_id,
            "exam_title": exam.title,
            "status": session.status,
            "time_remaining": int(time_remaining),
            "duration_minutes": exam.duration_minutes,
            "current_question": session_data.get("current_question", 0),
            "answers": session_data.get("answers", {}),
            "started_at": session.started_at.isoformat(),
            "submitted_at": (
                session.submitted_at.isoformat()
                if session.submitted_at else None
            )
        }
    }


@router.get("/exams/available")
async def get_available_exams(
    db: Session = Depends(get_db),
    current_user: User = Depends(AuthManager.get_current_user)
):
    """Get available exams for the current student"""
    if current_user.role not in ["student"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can view available exams"
        )

    # Get active exams that student hasn't completed
    completed_exam_ids = db.query(ExamSession.exam_id).filter(
        ExamSession.student_id == str(current_user.id),
        ExamSession.status.in_(["submitted", "graded"])
    ).subquery()

    available_exams = db.query(Exam).filter(
        Exam.is_published == True,  # noqa: E712
        Exam.is_active == True,  # noqa: E712
        ~Exam.id.in_(completed_exam_ids)
    ).all()

    exams_data = []
    for exam in available_exams:
        exam_data = {
            "id": str(exam.id),
            "title": exam.title,
            "subject": exam.subject.name if exam.subject else "Unknown",
            "duration_minutes": exam.duration_minutes,
            "total_questions": 10,  # Placeholder - calculate from questions
            "status": "active" if exam.is_active else "inactive",
            "created_at": (
                exam.created_at.isoformat() if exam.created_at else None
            )
        }
        exams_data.append(exam_data)

    return {"data": exams_data}

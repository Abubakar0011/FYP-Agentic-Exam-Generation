from typing import Dict, Any, Optional, List
from pydantic import BaseModel
from datetime import datetime

class ExamSessionCreate(BaseModel):
    exam_id: str

class ExamProgressUpdate(BaseModel):
    answers: Dict[str, Any]
    current_question: int
    time_remaining: int

class ExamSubmission(BaseModel):
    answers: Dict[str, Any]
    submission_type: str = "manual"  # "manual" or "auto"
    time_remaining: int

class ExamSessionResponse(BaseModel):
    id: str
    exam_id: str
    exam_title: str
    student_id: str
    start_time: datetime
    end_time: Optional[datetime]
    duration_minutes: int
    time_remaining: int
    current_question: int
    answers: Dict[str, Any]
    status: str
    questions: List[Dict[str, Any]]

class ExamSessionStatus(BaseModel):
    status: str
    time_remaining: int
    total_questions: int
    answered_questions: int

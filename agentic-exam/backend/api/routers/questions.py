"""
Question management API endpoints for Day 3 implementation
Handles CRUD operations, file uploads, and ChromaDB integration
"""
import csv
import io
import json
import os
import sys
import uuid
from datetime import datetime
from typing import List, Optional

import pandas as pd
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

# Add the project root to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '../../..'))

from backend.auth.manager import AuthManager
from backend.database.base import get_db
from backend.database.chromadb_mock import MockChromaDBManager
from backend.database.models import QuestionMetadata, Subject, User
from backend.schemas import (
    BatchQuestionCreate, DifficultyLevel, FileUploadResponse,
    MessageResponse, QuestionCreate, QuestionResponse, QuestionSearchRequest,
    QuestionSearchResponse, QuestionType, QuestionUpdate
)

router = APIRouter(tags=["Questions"])
auth_manager = AuthManager()
chroma_manager = MockChromaDBManager()


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def create_question_response(
    question: QuestionMetadata,
    chromadb_manager: MockChromaDBManager,
    db: Session
) -> QuestionResponse:
    """Convert QuestionMetadata to QuestionResponse with ChromaDB data"""
    # Get question content from ChromaDB
    try:
        question_content = chromadb_manager.get_question(question.chroma_id)
        if question_content:
            text = question_content.get("text", "")
            options = question_content.get("options")
            explanation = question_content.get("explanation")
            learning_objective = question_content.get("learning_objective")
            topic = question_content.get("topic", "")
        else:
            text = ""
            options = None
            explanation = None
            learning_objective = None
            topic = ""
    except Exception as e:
        print(f"Error getting question content from ChromaDB: {e}")
        text = ""
        options = None
        explanation = None
        learning_objective = None
        topic = ""
    
    # Get related data
    subject = db.query(Subject).filter(Subject.id == question.subject_id).first()
    creator = db.query(User).filter(User.id == question.created_by).first()
    
    # Build creator response
    created_by_user = None
    if creator:
        created_by_user = {
            "id": creator.id,
            "email": creator.email,
            "first_name": creator.first_name,
            "last_name": creator.last_name,
            "role": creator.role,
            "department_id": creator.department_id,
            "employee_id": creator.employee_id,
            "student_id": creator.student_id,
            "is_active": creator.is_active,
            "created_at": creator.created_at,
            "last_login": creator.last_login
        }
    
    # Build subject response
    subject_response = None
    if subject:
        subject_response = {
            "id": subject.id,
            "name": subject.name,
            "code": subject.code,
            "description": subject.description,
            "credit_hours": subject.credit_hours,
            "department_id": subject.department_id,
            "created_by": subject.created_by,
            "is_active": subject.is_active,
            "created_at": subject.created_at,
            "updated_at": subject.updated_at
        }
    
    # Return a custom dict that matches test expectations
    return {
        "id": question.id,
        "chromadb_id": question.chroma_id,  # Test expects chromadb_id
        "chroma_id": question.chroma_id,
        "text": text,
        "type": question.question_type,  # Test expects type
        "question_type": question.question_type,
        "difficulty": question.difficulty_level.lower(),  # Test expects difficulty
        "difficulty_level": question.difficulty_level,
        "subject_id": question.subject_id,
        "category_id": question.category_id,
        "marks": question.marks,
        "estimated_time_minutes": question.estimated_time_minutes,
        "tags": question.tags if question.tags else [],
        "usage_count": question.usage_count,
        "success_rate": question.success_rate,
        "is_active": question.is_active,
        "created_at": question.created_at,
        "updated_at": question.updated_at,
        "created_by": question.created_by,
        "created_by_user": created_by_user,
        "subject": subject_response,
        "options": options,
        "explanation": explanation,
        "learning_objective": learning_objective,
        "topic": topic
    }


# ============================================================================
# QUESTION CRUD OPERATIONS
# ============================================================================


@router.post("/", response_model=QuestionResponse)
async def create_question(
    question: QuestionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_manager.get_current_user),
    chromadb_manager: MockChromaDBManager = Depends(lambda: chroma_manager)
):
    """Create a new question and store in both PostgreSQL and ChromaDB"""
    try:
        # Generate unique ID for ChromaDB
        chroma_id = str(uuid.uuid4())
        
        # Store question content in ChromaDB
        question_data = {
            "text": question.text,
            "type": question.type.value,
            "difficulty": question.difficulty.value,
            "topic": question.topic,
            "explanation": question.explanation,
            "learning_objective": question.learning_objective,
            "options": question.options,
            "marks": question.marks,
            "time_minutes": question.time_minutes
        }
        
        # Add to ChromaDB
        chromadb_manager.add_question_simple(
            chroma_id,
            question.text,
            question_data
        )
        
        # Create QuestionMetadata record
        db_question = QuestionMetadata(
            chroma_id=chroma_id,
            subject_id=question.subject_id,
            created_by=current_user.id,
            question_type=question.type.value,
            difficulty_level=question.difficulty,
            marks=question.marks,
            estimated_time_minutes=question.time_minutes,
            tags=question.tags,
            is_active=True
        )
        
        db.add(db_question)
        db.commit()
        db.refresh(db_question)
        
        return create_question_response(db_question, chromadb_manager, db)
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create question: {str(e)}"
        )


@router.get("/")
async def list_questions(
    page: int = 1,
    per_page: int = 20,
    subject_id: Optional[int] = None,
    topic: Optional[str] = None,
    type: Optional[QuestionType] = None,
    difficulty: Optional[DifficultyLevel] = None,
    created_by: Optional[int] = None,
    is_active: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_manager.get_current_user),
    chromadb_manager: MockChromaDBManager = Depends(lambda: chroma_manager)
):
    """List questions with filters and pagination"""
    try:
        # Build query
        query = db.query(QuestionMetadata).filter(
            QuestionMetadata.is_active == is_active
        )
        
        # Apply filters
        if subject_id:
            query = query.filter(QuestionMetadata.subject_id == subject_id)
        if type:
            query = query.filter(QuestionMetadata.question_type == type.value)
        if difficulty:
            query = query.filter(QuestionMetadata.difficulty_level == difficulty)
        if created_by:
            query = query.filter(QuestionMetadata.created_by == created_by)
        
        # For teachers, limit to their department's subjects
        if current_user.role.value == "teacher":
            department_subjects = db.query(Subject).filter(
                Subject.department_id == current_user.department_id
            ).all()
            subject_ids = [s.id for s in department_subjects]
            query = query.filter(QuestionMetadata.subject_id.in_(subject_ids))
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        offset = (page - 1) * per_page
        questions = query.offset(offset).limit(per_page).all()
        
        # Convert to response format
        question_responses = []
        for q in questions:
            response = create_question_response(q, chromadb_manager, db)
            question_responses.append(response)
        
        # Calculate pagination info
        pages = (total + per_page - 1) // per_page
        has_next = page < pages
        has_prev = page > 1
        
        return QuestionSearchResponse(
            questions=question_responses,
            total=total,
            page=page,
            per_page=per_page,
            pages=pages,
            has_next=has_next,
            has_prev=has_prev
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list questions: {str(e)}"
        )


@router.get("/{question_id}")
async def get_question(
    question_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_manager.get_current_user),
    chromadb_manager: MockChromaDBManager = Depends(lambda: chroma_manager)
):
    """Get a single question by ID"""
    try:
        question = db.query(QuestionMetadata).filter(
            QuestionMetadata.id == question_id,
            QuestionMetadata.is_active == True
        ).first()
        
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")
        
        # Check permissions for teachers
        if current_user.role.value == "teacher":
            subject = db.query(Subject).filter(Subject.id == question.subject_id).first()
            if subject and subject.department_id != current_user.department_id:
                raise HTTPException(status_code=403, detail="Access denied")
        
        return create_question_response(question, chromadb_manager, db)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get question: {str(e)}"
        )


@router.put("/{question_id}", response_model=QuestionResponse)
async def update_question(
    question_id: int,
    question_update: QuestionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_manager.get_current_user),
    chromadb_manager: MockChromaDBManager = Depends(lambda: chroma_manager)
):
    """Update a question"""
    try:
        # Get the question
        db_question = db.query(QuestionMetadata).filter(
            QuestionMetadata.id == question_id,
            QuestionMetadata.is_active == True
        ).first()
        
        if not db_question:
            raise HTTPException(status_code=404, detail="Question not found")
        
        # Check permissions
        if current_user.role.value == "teacher":
            subject = db.query(Subject).filter(Subject.id == db_question.subject_id).first()
            if subject and subject.department_id != current_user.department_id:
                raise HTTPException(status_code=403, detail="Access denied")
        
        # Update ChromaDB if content fields are provided
        if any([question_update.text, question_update.options, question_update.explanation]):
            # Get current content
            current_content = chromadb_manager.get_question(db_question.chroma_id) or {}
            
            # Update with new values
            updated_content = {
                "text": question_update.text or current_content.get("text", ""),
                "type": question_update.type.value if question_update.type else current_content.get("type", "mcq"),
                "difficulty": question_update.difficulty.value if question_update.difficulty else current_content.get("difficulty", "medium"),
                "topic": question_update.topic or current_content.get("topic", ""),
                "explanation": question_update.explanation or current_content.get("explanation"),
                "learning_objective": question_update.learning_objective or current_content.get("learning_objective"),
                "options": question_update.options or current_content.get("options"),
                "marks": question_update.marks or current_content.get("marks", 1),
                "time_minutes": question_update.time_minutes or current_content.get("time_minutes", 2)
            }
            
            # Update in ChromaDB
            chromadb_manager.update_question(db_question.chroma_id, updated_content)
        
        # Update metadata in PostgreSQL
        update_data = question_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            if field == "type":
                setattr(db_question, "question_type", value.value)
            elif field == "difficulty":
                setattr(db_question, "difficulty_level", value)
            elif field == "time_minutes":
                setattr(db_question, "estimated_time_minutes", value)
            elif hasattr(db_question, field):
                setattr(db_question, field, value)
        
        db_question.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_question)
        
        return create_question_response(db_question, chromadb_manager, db)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update question: {str(e)}"
        )


@router.delete("/{question_id}", response_model=MessageResponse)
async def delete_question(
    question_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_manager.get_current_user),
    chromadb_manager: MockChromaDBManager = Depends(lambda: chroma_manager)
):
    """Soft delete a question"""
    try:
        question = db.query(QuestionMetadata).filter(
            QuestionMetadata.id == question_id,
            QuestionMetadata.is_active == True
        ).first()
        
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")
        
        # Check permissions
        if current_user.role.value == "teacher":
            subject = db.query(Subject).filter(Subject.id == question.subject_id).first()
            if subject and subject.department_id != current_user.department_id:
                raise HTTPException(status_code=403, detail="Access denied")
        
        # Soft delete
        question.is_active = False
        question.updated_at = datetime.utcnow()
        db.commit()
        
        return MessageResponse(message=f"Question {question_id} deleted successfully")
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete question: {str(e)}"
        )


# ============================================================================
# FILE UPLOAD AND BATCH OPERATIONS
# ============================================================================


@router.post("/upload", response_model=FileUploadResponse)
async def upload_questions_file(
    file: UploadFile = File(...),
    subject_id: int = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_manager.get_current_user),
    chromadb_manager: MockChromaDBManager = Depends(lambda: chroma_manager)
):
    """Upload questions from a file (CSV, Excel, or JSON)"""
    try:
        # Validate file type
        if not file.filename.lower().endswith(('.csv', '.xlsx', '.xls', '.json')):
            raise HTTPException(
                status_code=400,
                detail="Unsupported file type. Please upload CSV, Excel, or JSON files."
            )
        
        # Read file content
        content = await file.read()
        
        questions_data = []
        if file.filename.lower().endswith('.json'):
            questions_data = json.loads(content.decode('utf-8'))
        elif file.filename.lower().endswith('.csv'):
            content_str = content.decode('utf-8')
            csv_reader = csv.DictReader(io.StringIO(content_str))
            questions_data = list(csv_reader)
        elif file.filename.lower().endswith(('.xlsx', '.xls')):
            df = pd.read_excel(io.BytesIO(content))
            questions_data = df.to_dict('records')
        
        if not questions_data:
            raise HTTPException(status_code=400, detail="No questions found in file")
        
        # Process questions
        created_questions = []
        errors = []
        
        for i, q_data in enumerate(questions_data):
            try:
                # Map common field variations
                text = q_data.get('text') or q_data.get('question') or q_data.get('question_text')
                if not text:
                    errors.append(f"Row {i+1}: Missing question text")
                    continue
                
                # Generate unique ID for ChromaDB
                chroma_id = str(uuid.uuid4())
                
                # Prepare question data
                question_data = {
                    "text": text,
                    "type": q_data.get('type', 'mcq'),
                    "difficulty": q_data.get('difficulty', 'medium'),
                    "topic": q_data.get('topic', ''),
                    "explanation": q_data.get('explanation'),
                    "learning_objective": q_data.get('learning_objective'),
                    "options": q_data.get('options'),
                    "marks": int(q_data.get('marks', 1)),
                    "time_minutes": int(q_data.get('time_minutes', 2))
                }
                
                # Add to ChromaDB
                chromadb_manager.add_question_simple(chroma_id, text, question_data)
                
                # Create QuestionMetadata record
                db_question = QuestionMetadata(
                    chroma_id=chroma_id,
                    subject_id=subject_id,
                    created_by=current_user.id,
                    question_type=question_data["type"],
                    difficulty_level=DifficultyLevel(question_data["difficulty"]),
                    marks=question_data["marks"],
                    estimated_time_minutes=question_data["time_minutes"],
                    tags=q_data.get('tags', []),
                    is_active=True
                )
                
                db.add(db_question)
                created_questions.append(db_question)
                
            except Exception as e:
                errors.append(f"Row {i+1}: {str(e)}")
        
        if created_questions:
            db.commit()
        
        return FileUploadResponse(
            filename=file.filename,
            total_questions=len(questions_data),
            successful_imports=len(created_questions),
            failed_imports=len(errors),
            errors=errors
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to upload questions: {str(e)}"
        )


@router.post("/batch")
async def create_questions_batch(
    batch_request: BatchQuestionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_manager.get_current_user),
    chromadb_manager: MockChromaDBManager = Depends(lambda: chroma_manager)
):
    """Create multiple questions at once"""
    try:
        created_questions = []
        
        for question_data in batch_request.questions:
            # Generate unique ID for ChromaDB
            chroma_id = str(uuid.uuid4())
            
            # Store question content in ChromaDB
            content_data = {
                "text": question_data.text,
                "type": question_data.type.value,
                "difficulty": question_data.difficulty.value,
                "topic": question_data.topic,
                "explanation": question_data.explanation,
                "learning_objective": question_data.learning_objective,
                "options": question_data.options,
                "marks": question_data.marks,
                "time_minutes": question_data.time_minutes
            }
            
            # Add to ChromaDB
            chromadb_manager.add_question_simple(chroma_id, question_data.text, content_data)
            
            # Create QuestionMetadata record
            db_question = QuestionMetadata(
                chroma_id=chroma_id,
                subject_id=question_data.subject_id,
                created_by=current_user.id,
                question_type=question_data.type.value,
                difficulty_level=question_data.difficulty,
                marks=question_data.marks,
                estimated_time_minutes=question_data.time_minutes,
                tags=question_data.tags,
                is_active=True
            )
            
            db.add(db_question)
            created_questions.append(db_question)
        
        db.commit()
        
        # Refresh and convert to response format
        responses = []
        for q in created_questions:
            db.refresh(q)
            response = create_question_response(q, chromadb_manager, db)
            responses.append(response)
        
        return {
            "successful_imports": len(responses),
            "failed_imports": 0,
            "questions": responses
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create questions batch: {str(e)}"
        )


# ============================================================================
# SEARCH AND FILTER OPERATIONS
# ============================================================================


@router.post("/search", response_model=QuestionSearchResponse)
async def search_questions(
    search_request: QuestionSearchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_manager.get_current_user),
    chromadb_manager: MockChromaDBManager = Depends(lambda: chroma_manager)
):
    """Advanced question search with multiple filters"""
    try:
        # Build base query
        query = db.query(QuestionMetadata).filter(
            QuestionMetadata.is_active == True
        )
        
        # Apply filters from search request
        if search_request.subject_ids:
            query = query.filter(QuestionMetadata.subject_id.in_(search_request.subject_ids))
        
        if search_request.question_types:
            type_values = [t.value for t in search_request.question_types]
            query = query.filter(QuestionMetadata.question_type.in_(type_values))
        
        if search_request.difficulty_levels:
            query = query.filter(QuestionMetadata.difficulty_level.in_(search_request.difficulty_levels))
        
        if search_request.tags:
            # Basic tag filtering - in production, use proper JSON operations
            for tag in search_request.tags:
                query = query.filter(QuestionMetadata.tags.contains([tag]))
        
        if search_request.created_by:
            query = query.filter(QuestionMetadata.created_by == search_request.created_by)
        
        # For teachers, limit to their department's subjects
        if current_user.role.value == "teacher":
            department_subjects = db.query(Subject).filter(
                Subject.department_id == current_user.department_id
            ).all()
            subject_ids = [s.id for s in department_subjects]
            query = query.filter(QuestionMetadata.subject_id.in_(subject_ids))
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        page = search_request.pagination.page
        per_page = search_request.pagination.per_page
        offset = (page - 1) * per_page
        questions = query.offset(offset).limit(per_page).all()
        
        # Convert to response format
        question_responses = []
        for q in questions:
            response = create_question_response(q, chromadb_manager, db)
            question_responses.append(response)
        
        # Calculate pagination info
        pages = (total + per_page - 1) // per_page
        has_next = page < pages
        has_prev = page > 1
        
        return QuestionSearchResponse(
            questions=question_responses,
            total=total,
            page=page,
            per_page=per_page,
            pages=pages,
            has_next=has_next,
            has_prev=has_prev
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to search questions: {str(e)}"
        )

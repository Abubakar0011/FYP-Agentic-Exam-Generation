"""
Question management API endpoints for Day 3 implementation
Handles CRUD operations, file uploads, and ChromaDB integration
"""
import sys
import os
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import json
import csv
import io
import pandas as pd
import uuid
from datetime import datetime

# Add the project root to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '../../..'))

from backend.database.connection import DatabaseManager
from backend.database.base import get_db
from backend.database.models import User, QuestionMetadata, Subject
from backend.database.chromadb_mock import MockChromaDBManager
from backend.auth.manager import AuthManager
from backend.schemas import (
    QuestionCreate, QuestionUpdate, QuestionResponse, QuestionSearchRequest,
    QuestionSearchResponse, FileUploadResponse, BatchQuestionCreate,
    QuestionImportResult, PaginationParams, MessageResponse,
    QuestionType, DifficultyLevel
)

router = APIRouter(tags=["Questions"])
auth_manager = AuthManager()
chroma_manager = MockChromaDBManager()


# ============================================================================
# QUESTION CRUD OPERATIONS
# ============================================================================


@router.post("/", response_model=QuestionResponse)
async def create_question(
    question: QuestionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_manager.get_current_user)
):
    """Create a new question and store in both PostgreSQL and ChromaDB"""
    try:
        # Validate subject exists and user has access
        subject = db.query(Subject).filter(
            Subject.id == question.subject_id,
            Subject.is_active == True
        ).first()
        
        if not subject:
            raise HTTPException(
                status_code=404,
                detail="Subject not found or inactive"
            )
        
        # Check user permissions (teachers can only create for their dept)
        if (current_user.role.value == "teacher" and 
            current_user.department_id != subject.department_id):
            raise HTTPException(
                status_code=403,
                detail="Cannot create questions for other departments"
            )
        
        # Generate unique ChromaDB ID
        chroma_id = str(uuid.uuid4())
        
        # Prepare question data for ChromaDB (ChromaDB metadata must be simple types)
        chroma_metadata = {
            "type": question.type.value,
            "difficulty": question.difficulty.value,
            "subject_id": str(question.subject_id),
            "topic": question.topic,
            "marks": question.marks,
            "time_minutes": question.time_minutes,
            "learning_objective": question.learning_objective,
            "created_by": str(current_user.id),
            "created_at": datetime.utcnow().isoformat()
        }
        
        # Store in ChromaDB
        chroma_manager.add_question_simple(
            question_id=chroma_id,
            question_text=question.text,
            metadata=chroma_metadata
        )
        
        # Store metadata in PostgreSQL
        db_question = QuestionMetadata(
            chroma_id=chroma_id,
            subject_id=question.subject_id,
            question_type=question.type.value,
            difficulty_level=question.difficulty,
            marks=question.marks,
            estimated_time_minutes=question.time_minutes,
            tags=question.tags,
            created_by=current_user.id
        )
        
        db.add(db_question)
        db.commit()
        db.refresh(db_question)
        
        # Prepare response
        response_data = QuestionResponse(
            id=db_question.id,
            chroma_id=chroma_id,
            text=question.text,
            type=question.type,
            difficulty=question.difficulty,
            subject_id=question.subject_id,
            topic=question.topic,
            marks=question.marks,
            time_minutes=question.time_minutes,
            learning_objective=question.learning_objective,
            explanation=question.explanation,
            options=question.options,
            tags=question.tags,
            correct_answer=question.correct_answer,
            created_by=current_user.id,
            is_active=True,
            created_at=db_question.created_at,
            updated_at=db_question.updated_at,
            subject_name=subject.name,
            creator_name=f"{current_user.first_name} {current_user.last_name}"
        )
        
        return response_data
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create question: {str(e)}"
        )


@router.get("/", response_model=QuestionSearchResponse)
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
            query = query.filter(QuestionMetadata.type == type.value)
        if difficulty:
            query = query.filter(QuestionMetadata.difficulty == difficulty.value)
        if created_by:
            query = query.filter(QuestionMetadata.created_by == created_by)
        
        # For teachers, limit to their department's subjects
        if current_user.role.value == "teacher":
            query = query.join(Subject).filter(
                Subject.department_id == current_user.department_id
            )
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        offset = (page - 1) * per_page
        questions = query.offset(offset).limit(per_page).all()
        
        # Convert to response format
        question_responses = []
        for q in questions:
            subject = db.query(Subject).filter(Subject.id == q.subject_id).first()
            creator = db.query(User).filter(User.id == q.created_by).first()
            
            # Get question content from ChromaDB
            try:
                question_content = chromadb_manager.get_question(q.chroma_id)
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
            
            response = QuestionResponse(
                id=q.id,
                chroma_id=q.chroma_id,
                text=text,
                type=QuestionType(q.question_type),
                difficulty=DifficultyLevel(q.difficulty_level),
                subject_id=q.subject_id,
                topic=topic,
                marks=q.marks,
                time_minutes=q.estimated_time_minutes,
                learning_objective=learning_objective,
                explanation=explanation,
                options=options,
                tags=q.tags if q.tags else [],
                created_by=q.created_by,
                is_active=q.is_active,
                created_at=q.created_at,
                updated_at=q.updated_at,
                subject_name=subject.name if subject else "Unknown",
                creator_name=f"{creator.first_name} {creator.last_name}" if creator else "Unknown"
            )
            question_responses.append(response)
        
        # Calculate pagination info
        pages = (total + per_page - 1) // per_page
        has_next = page < pages
        has_prev = page > 1
        
        return QuestionSearchResponse(
            questions=question_responses,
            total=total,
            page=page,
            pages=pages,
            has_next=has_next,
            has_prev=has_prev
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch questions: {str(e)}"
        )


@router.get("/{question_id}", response_model=QuestionResponse)
async def get_question(
    question_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_manager.get_current_user)
):
    """Get a specific question by ID"""
    try:
        question = db.query(QuestionMetadata).filter(
            QuestionMetadata.id == question_id,
            QuestionMetadata.is_active == True
        ).first()
        
        if not question:
            raise HTTPException(
                status_code=404,
                detail="Question not found"
            )
        
        # Check permissions for teachers
        if current_user.role.value == "teacher":
            subject = db.query(Subject).filter(Subject.id == question.subject_id).first()
            if subject and subject.department_id != current_user.department_id:
                raise HTTPException(
                    status_code=403,
                    detail="Access denied to this question"
                )
        
        # Get additional data
        subject = db.query(Subject).filter(Subject.id == question.subject_id).first()
        creator = db.query(User).filter(User.id == question.created_by).first()
        
        metadata = question.metadata
        response = QuestionResponse(
            id=question.id,
            chroma_id=question.chroma_id,
            text=metadata.get("text", ""),
            type=QuestionType(metadata.get("type", "mcq")),
            difficulty=DifficultyLevel(metadata.get("difficulty", "medium")),
            subject_id=question.subject_id,
            topic=metadata.get("topic", ""),
            marks=metadata.get("marks", 1),
            time_minutes=metadata.get("time_minutes"),
            learning_objective=metadata.get("learning_objective"),
            explanation=metadata.get("explanation"),
            options=metadata.get("options"),
            tags=metadata.get("tags", []),
            created_by=question.created_by,
            is_active=question.is_active,
            created_at=question.created_at,
            updated_at=question.updated_at,
            subject_name=subject.name if subject else "Unknown",
            creator_name=f"{creator.first_name} {creator.last_name}" if creator else "Unknown"
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch question: {str(e)}"
        )


@router.put("/{question_id}", response_model=QuestionResponse)
async def update_question(
    question_id: int,
    question_update: QuestionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_manager.get_current_user)
):
    """Update a question"""
    try:
        # Get existing question
        db_question = db.query(QuestionMetadata).filter(
            QuestionMetadata.id == question_id,
            QuestionMetadata.is_active == True
        ).first()
        
        if not db_question:
            raise HTTPException(
                status_code=404,
                detail="Question not found"
            )
        
        # Check permissions
        if (current_user.role.value == "teacher" and 
            db_question.created_by != current_user.id):
            raise HTTPException(
                status_code=403,
                detail="Can only update your own questions"
            )
        
        # Update metadata
        updated_metadata = db_question.metadata.copy()
        
        # Update fields if provided
        update_data = question_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            if field == "type" and value:
                updated_metadata[field] = value.value
            elif field == "difficulty" and value:
                updated_metadata[field] = value.value
            elif value is not None:
                updated_metadata[field] = value
        
        # Update ChromaDB
        chroma_manager.update_question_simple(
            question_id=db_question.chroma_id,
            question_text=updated_metadata.get("text", ""),
            metadata=updated_metadata
        )
        
        # Update PostgreSQL
        db_question.metadata = updated_metadata
        db_question.updated_at = datetime.utcnow()
        
        if question_update.subject_id:
            db_question.subject_id = question_update.subject_id
        if question_update.type:
            db_question.type = question_update.type.value
        if question_update.difficulty:
            db_question.difficulty = question_update.difficulty.value
        if question_update.is_active is not None:
            db_question.is_active = question_update.is_active
        
        db.commit()
        db.refresh(db_question)
        
        # Prepare response
        subject = db.query(Subject).filter(Subject.id == db_question.subject_id).first()
        creator = db.query(User).filter(User.id == db_question.created_by).first()
        
        response = QuestionResponse(
            id=db_question.id,
            chroma_id=db_question.chroma_id,
            text=updated_metadata.get("text", ""),
            type=QuestionType(updated_metadata.get("type", "mcq")),
            difficulty=DifficultyLevel(updated_metadata.get("difficulty", "medium")),
            subject_id=db_question.subject_id,
            topic=updated_metadata.get("topic", ""),
            marks=updated_metadata.get("marks", 1),
            time_minutes=updated_metadata.get("time_minutes"),
            learning_objective=updated_metadata.get("learning_objective"),
            explanation=updated_metadata.get("explanation"),
            options=updated_metadata.get("options"),
            tags=updated_metadata.get("tags", []),
            created_by=db_question.created_by,
            is_active=db_question.is_active,
            created_at=db_question.created_at,
            updated_at=db_question.updated_at,
            subject_name=subject.name if subject else "Unknown",
            creator_name=f"{creator.first_name} {creator.last_name}" if creator else "Unknown"
        )
        
        return response
        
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
    current_user: User = Depends(auth_manager.get_current_user)
):
    """Soft delete a question"""
    try:
        # Get question
        db_question = db.query(QuestionMetadata).filter(
            QuestionMetadata.id == question_id,
            QuestionMetadata.is_active == True
        ).first()
        
        if not db_question:
            raise HTTPException(
                status_code=404,
                detail="Question not found"
            )
        
        # Check permissions
        if (current_user.role.value == "teacher" and 
            db_question.created_by != current_user.id):
            raise HTTPException(
                status_code=403,
                detail="Can only delete your own questions"
            )
        
        # Soft delete in PostgreSQL
        db_question.is_active = False
        db_question.updated_at = datetime.utcnow()
        
        # Remove from ChromaDB
        chroma_manager.delete_question_simple(db_question.chroma_id)
        
        db.commit()
        
        return MessageResponse(
            message="Question deleted successfully",
            success=True
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete question: {str(e)}"
        )


# ============================================================================
# QUESTION SEARCH AND RETRIEVAL
# ============================================================================


@router.post("/search", response_model=QuestionSearchResponse)
async def search_questions(
    search_request: QuestionSearchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_manager.get_current_user)
):
    """Advanced question search using ChromaDB semantic search"""
    try:
        # Use ChromaDB for semantic search if query provided
        if search_request.query:
            chroma_results = chroma_manager.search_questions(
                query=search_request.query,
                limit=search_request.limit
            )
            
            # Get question IDs from ChromaDB results
            chroma_ids = [result["id"] for result in chroma_results]
            
            # Get corresponding PostgreSQL records
            query = db.query(QuestionMetadata).filter(
                QuestionMetadata.chroma_id.in_(chroma_ids),
                QuestionMetadata.is_active == search_request.is_active
            )
        else:
            # Use PostgreSQL query for non-semantic search
            query = db.query(QuestionMetadata).filter(
                QuestionMetadata.is_active == search_request.is_active
            )
            
            # Apply filters
            if search_request.subject_id:
                query = query.filter(QuestionMetadata.subject_id == search_request.subject_id)
            if search_request.type:
                query = query.filter(QuestionMetadata.type == search_request.type.value)
            if search_request.difficulty:
                query = query.filter(QuestionMetadata.difficulty == search_request.difficulty.value)
            if search_request.created_by:
                query = query.filter(QuestionMetadata.created_by == search_request.created_by)
        
        # For teachers, limit to their department
        if current_user.role.value == "teacher":
            query = query.join(Subject).filter(
                Subject.department_id == current_user.department_id
            )
        
        # Get total count and apply pagination
        total = query.count()
        questions = query.offset(search_request.offset).limit(search_request.limit).all()
        
        # Convert to response format
        question_responses = []
        for q in questions:
            metadata = q.metadata
            subject = db.query(Subject).filter(Subject.id == q.subject_id).first()
            creator = db.query(User).filter(User.id == q.created_by).first()
            
            response = QuestionResponse(
                id=q.id,
                chroma_id=q.chroma_id,
                text=metadata.get("text", ""),
                type=QuestionType(metadata.get("type", "mcq")),
                difficulty=DifficultyLevel(metadata.get("difficulty", "medium")),
                subject_id=q.subject_id,
                topic=metadata.get("topic", ""),
                marks=metadata.get("marks", 1),
                time_minutes=metadata.get("time_minutes"),
                learning_objective=metadata.get("learning_objective"),
                explanation=metadata.get("explanation"),
                options=metadata.get("options"),
                tags=metadata.get("tags", []),
                created_by=q.created_by,
                is_active=q.is_active,
                created_at=q.created_at,
                updated_at=q.updated_at,
                subject_name=subject.name if subject else "Unknown",
                creator_name=f"{creator.first_name} {creator.last_name}" if creator else "Unknown"
            )
            question_responses.append(response)
        
        # Calculate pagination
        page = (search_request.offset // search_request.limit) + 1
        pages = (total + search_request.limit - 1) // search_request.limit
        has_next = search_request.offset + search_request.limit < total
        has_prev = search_request.offset > 0
        
        return QuestionSearchResponse(
            questions=question_responses,
            total=total,
            page=page,
            pages=pages,
            has_next=has_next,
            has_prev=has_prev
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )


# ============================================================================
# FILE UPLOAD AND BATCH PROCESSING
# ============================================================================


@router.post("/upload", response_model=FileUploadResponse)
async def upload_questions_file(
    file: UploadFile = File(...),
    subject_id: int = Form(...),
    overwrite_subject: bool = Form(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_manager.get_current_user)
):
    """Upload questions from CSV, Excel, or JSON file"""
    try:
        # Validate file type
        allowed_extensions = ['.csv', '.xlsx', '.xls', '.json']
        file_extension = '.' + file.filename.split('.')[-1].lower()
        
        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"File type not supported. Allowed: {allowed_extensions}"
            )
        
        # Validate subject exists and access
        subject = db.query(Subject).filter(
            Subject.id == subject_id,
            Subject.is_active == True
        ).first()
        
        if not subject:
            raise HTTPException(
                status_code=404,
                detail="Subject not found or inactive"
            )
        
        # Check permissions
        if (current_user.role.value == "teacher" and 
            current_user.department_id != subject.department_id):
            raise HTTPException(
                status_code=403,
                detail="Cannot upload questions for other departments"
            )
        
        # Read file content
        content = await file.read()
        file_size = len(content)
        
        # Parse file based on type
        questions_data = []
        errors = []
        
        if file_extension == '.json':
            try:
                data = json.loads(content.decode('utf-8'))
                if isinstance(data, list):
                    questions_data = data
                else:
                    questions_data = [data]
            except json.JSONDecodeError as e:
                errors.append(f"Invalid JSON format: {str(e)}")
        
        elif file_extension == '.csv':
            try:
                csv_data = content.decode('utf-8')
                reader = csv.DictReader(io.StringIO(csv_data))
                questions_data = list(reader)
            except Exception as e:
                errors.append(f"CSV parsing error: {str(e)}")
        
        else:  # Excel files
            try:
                df = pd.read_excel(io.BytesIO(content))
                questions_data = df.to_dict('records')
            except Exception as e:
                errors.append(f"Excel parsing error: {str(e)}")
        
        if errors:
            return FileUploadResponse(
                filename=file.filename,
                file_size=file_size,
                processed_questions=0,
                successful_imports=0,
                failed_imports=len(questions_data),
                errors=errors,
                success=False
            )
        
        # Process questions
        successful_imports = 0
        failed_imports = 0
        
        for i, question_data in enumerate(questions_data):
            try:
                # Validate required fields
                required_fields = ['text', 'type', 'difficulty', 'topic', 'correct_answer']
                missing_fields = [field for field in required_fields if field not in question_data or not question_data[field]]
                
                if missing_fields:
                    errors.append(f"Row {i+1}: Missing required fields: {missing_fields}")
                    failed_imports += 1
                    continue
                
                # Create question object
                question_create = QuestionCreate(
                    text=question_data['text'],
                    type=QuestionType(question_data['type']),
                    difficulty=DifficultyLevel(question_data['difficulty']),
                    subject_id=subject_id if not overwrite_subject else question_data.get('subject_id', subject_id),
                    topic=question_data['topic'],
                    marks=int(question_data.get('marks', 1)),
                    time_minutes=int(question_data['time_minutes']) if question_data.get('time_minutes') else None,
                    learning_objective=question_data.get('learning_objective'),
                    explanation=question_data.get('explanation'),
                    options=question_data.get('options', '').split(',') if question_data.get('options') else None,
                    correct_answer=question_data['correct_answer'],
                    tags=question_data.get('tags', '').split(',') if question_data.get('tags') else None
                )
                
                # Create question (reuse existing endpoint logic)
                chroma_id = str(uuid.uuid4())
                
                question_metadata = {
                    "text": question_create.text,
                    "type": question_create.type.value,
                    "difficulty": question_create.difficulty.value,
                    "subject_id": question_create.subject_id,
                    "topic": question_create.topic,
                    "marks": question_create.marks,
                    "time_minutes": question_create.time_minutes,
                    "learning_objective": question_create.learning_objective,
                    "explanation": question_create.explanation,
                    "options": ",".join(question_create.options) if question_create.options else "",
                    "correct_answer": question_create.correct_answer,
                    "tags": ",".join(question_create.tags) if question_create.tags else "",
                    "created_by": current_user.id,
                    "created_at": datetime.utcnow().isoformat()
                }
                
                # Store in ChromaDB
                chroma_manager.add_question_simple(
                    question_id=chroma_id,
                    question_text=question_create.text,
                    metadata=question_metadata
                )
                
                # Store in PostgreSQL
                db_question = QuestionMetadata(
                    chroma_id=chroma_id,
                    subject_id=question_create.subject_id,
                    type=question_create.type.value,
                    difficulty=question_create.difficulty.value,
                    created_by=current_user.id,
                    metadata=question_metadata
                )
                
                db.add(db_question)
                successful_imports += 1
                
            except Exception as e:
                errors.append(f"Row {i+1}: {str(e)}")
                failed_imports += 1
                db.rollback()
        
        # Commit all successful imports
        if successful_imports > 0:
            db.commit()
        
        return FileUploadResponse(
            filename=file.filename,
            file_size=file_size,
            processed_questions=len(questions_data),
            successful_imports=successful_imports,
            failed_imports=failed_imports,
            errors=errors,
            success=successful_imports > 0
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"File upload failed: {str(e)}"
        )


@router.post("/batch", response_model=QuestionImportResult)
async def create_questions_batch(
    batch_request: BatchQuestionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_manager.get_current_user)
):
    """Create multiple questions in batch"""
    try:
        # Validate subject
        subject = db.query(Subject).filter(
            Subject.id == batch_request.subject_id,
            Subject.is_active == True
        ).first()
        
        if not subject:
            raise HTTPException(
                status_code=404,
                detail="Subject not found"
            )
        
        # Check permissions
        if (current_user.role.value == "teacher" and 
            current_user.department_id != subject.department_id):
            raise HTTPException(
                status_code=403,
                detail="Cannot create questions for other departments"
            )
        
        successful_imports = 0
        failed_imports = 0
        errors = []
        imported_questions = []
        
        for i, question_data in enumerate(batch_request.questions):
            try:
                # Override subject_id if requested
                if batch_request.overwrite_subject:
                    question_data.subject_id = batch_request.subject_id
                
                # Create question using existing logic
                chroma_id = str(uuid.uuid4())
                
                question_metadata = {
                    "text": question_data.text,
                    "type": question_data.type.value,
                    "difficulty": question_data.difficulty.value,
                    "subject_id": question_data.subject_id,
                    "topic": question_data.topic,
                    "marks": question_data.marks,
                    "time_minutes": question_data.time_minutes,
                    "learning_objective": question_data.learning_objective,
                    "explanation": question_data.explanation,
                    "options": ",".join(question_data.options) if question_data.options else "",
                    "correct_answer": question_data.correct_answer,
                    "tags": ",".join(question_data.tags) if question_data.tags else "",
                    "created_by": current_user.id,
                    "created_at": datetime.utcnow().isoformat()
                }
                
                # Store in ChromaDB
                chroma_manager.add_question_simple(
                    question_id=chroma_id,
                    question_text=question_data.text,
                    metadata=question_metadata
                )
                
                # Store in PostgreSQL
                db_question = QuestionMetadata(
                    chroma_id=chroma_id,
                    subject_id=question_data.subject_id,
                    type=question_data.type.value,
                    difficulty=question_data.difficulty.value,
                    created_by=current_user.id,
                    metadata=question_metadata
                )
                
                db.add(db_question)
                db.flush()  # Get the ID without committing
                
                # Create response object
                question_response = QuestionResponse(
                    id=db_question.id,
                    chroma_id=chroma_id,
                    text=question_data.text,
                    type=question_data.type,
                    difficulty=question_data.difficulty,
                    subject_id=question_data.subject_id,
                    topic=question_data.topic,
                    marks=question_data.marks,
                    time_minutes=question_data.time_minutes,
                    learning_objective=question_data.learning_objective,
                    explanation=question_data.explanation,
                    options=question_data.options,
                    tags=question_data.tags,
                    created_by=current_user.id,
                    is_active=True,
                    created_at=db_question.created_at,
                    updated_at=db_question.updated_at,
                    subject_name=subject.name,
                    creator_name=f"{current_user.first_name} {current_user.last_name}"
                )
                
                imported_questions.append(question_response)
                successful_imports += 1
                
            except Exception as e:
                failed_imports += 1
                errors.append({
                    "question_index": i,
                    "error": str(e),
                    "question_text": question_data.text[:50] + "..." if len(question_data.text) > 50 else question_data.text
                })
                db.rollback()
        
        # Commit all successful imports
        if successful_imports > 0:
            db.commit()
        
        return QuestionImportResult(
            total_processed=len(batch_request.questions),
            successful_imports=successful_imports,
            failed_imports=failed_imports,
            errors=errors,
            imported_questions=imported_questions
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Batch import failed: {str(e)}"
        )


# ============================================================================
# QUESTION STATISTICS AND ANALYTICS
# ============================================================================


@router.get("/stats/overview")
async def get_question_stats(
    subject_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_manager.get_current_user)
):
    """Get question statistics overview"""
    try:
        query = db.query(QuestionMetadata).filter(
            QuestionMetadata.is_active == True
        )
        
        # Filter by subject if provided
        if subject_id:
            query = query.filter(QuestionMetadata.subject_id == subject_id)
        
        # For teachers, limit to their department
        if current_user.role.value == "teacher":
            query = query.join(Subject).filter(
                Subject.department_id == current_user.department_id
            )
        
        # Get statistics
        total_questions = query.count()
        
        # Questions by type
        type_stats = {}
        for qtype in QuestionType:
            count = query.filter(QuestionMetadata.type == qtype.value).count()
            type_stats[qtype.value] = count
        
        # Questions by difficulty
        difficulty_stats = {}
        for difficulty in DifficultyLevel:
            count = query.filter(QuestionMetadata.difficulty == difficulty.value).count()
            difficulty_stats[difficulty.value] = count
        
        # Questions by subject (if not filtered)
        subject_stats = {}
        if not subject_id:
            subjects = db.query(Subject).filter(Subject.is_active == True).all()
            for subject in subjects:
                count = query.filter(QuestionMetadata.subject_id == subject.id).count()
                if count > 0:
                    subject_stats[subject.name] = count
        
        # Recent activity (last 7 days)
        from datetime import timedelta
        recent_date = datetime.utcnow() - timedelta(days=7)
        recent_questions = query.filter(
            QuestionMetadata.created_at >= recent_date
        ).count()
        
        return {
            "total_questions": total_questions,
            "questions_by_type": type_stats,
            "questions_by_difficulty": difficulty_stats,
            "questions_by_subject": subject_stats,
            "recent_questions": recent_questions,
            "subject_filter": subject_id
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get statistics: {str(e)}"
        )

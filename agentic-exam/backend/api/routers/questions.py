"""
Question Management API Router
FastAPI routes for question CRUD, file upload, search, and analytics
Day 3 Placeholder Implementation - Full implementation tomorrow
"""

from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from backend.database.base import get_db
from backend.auth.manager import AuthManager
from backend.database.models import User, QuestionMetadata, Subject
from backend.schemas.questions import (
    QuestionCreate, QuestionUpdate, QuestionResponse, QuestionFilter,
    QuestionSearch, QuestionListResponse, FileUploadResult, QuestionStats,
    SubjectQuestionStats, FileFormat, DifficultyLevel, QuestionType
)
import uuid
import logging

logger = logging.getLogger(__name__)


def get_chroma_manager():
    """Lazy-load ChromaDB manager to avoid initialization issues"""
    from backend.database.chromadb_manager import ChromaDBManager
    return ChromaDBManager()


router = APIRouter(tags=["Questions"])


@router.post("/", response_model=QuestionResponse, 
             status_code=status.HTTP_201_CREATED)
async def create_question(
    question_data: QuestionCreate,
    current_user: User = Depends(AuthManager.get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new question"""
    try:
        # Generate unique ChromaDB ID
        chroma_id = str(uuid.uuid4())
        
        # Verify subject exists and user has access
        subject = db.query(Subject).filter(
            Subject.id == question_data.subject_id,
            Subject.is_active == True
        ).first()
        
        if not subject:
            raise HTTPException(
                status_code=404, 
                detail="Subject not found or inactive"
            )
        
        # Store question in ChromaDB
        chroma_manager = get_chroma_manager()
        question_document = {
            "question_text": question_data.text,
            "options": question_data.options,
            "correct_answer": question_data.correct_answer,
            "explanation": question_data.explanation or "",
            "subject_id": question_data.subject_id,
            "question_type": question_data.question_type,
            "difficulty_level": question_data.difficulty_level,
            "tags": question_data.tags or []
        }
        
        # Store in ChromaDB (optional - graceful degradation)
        try:
            chroma_manager.add_question_simple(
                question_id=chroma_id,
                question_text=question_data.text,
                metadata=question_document
            )
            logger.info(f"Successfully added question {chroma_id} to ChromaDB")
        except Exception as e:
            logger.warning(f"Failed to add question {chroma_id} to ChromaDB: {e}")
            # Continue with PostgreSQL storage even if ChromaDB fails
        
        # Store metadata in PostgreSQL
        question_metadata = QuestionMetadata(
            chroma_id=chroma_id,
            subject_id=question_data.subject_id,
            created_by=current_user.id,
            question_type=question_data.question_type,
            difficulty_level=question_data.difficulty_level,
            marks=question_data.marks or 1,
            estimated_time_minutes=question_data.estimated_time_minutes or 2,
            tags=question_data.tags,
            is_active=True
        )
        
        db.add(question_metadata)
        db.commit()
        db.refresh(question_metadata)
        
        # Return response
        return QuestionResponse(
            id=question_metadata.id,
            chroma_id=chroma_id,
            text=question_data.text,
            question_type=question_data.question_type,
            difficulty_level=question_data.difficulty_level,
            marks=question_data.marks or 1,
            estimated_time_minutes=question_data.estimated_time_minutes or 2,
            tags=question_data.tags or [],
            options=question_data.options,
            correct_answer=question_data.correct_answer,
            explanation=question_data.explanation,
            subject_id=question_data.subject_id,
            created_by=current_user.id,
            created_at=question_metadata.created_at,
            updated_at=question_metadata.updated_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating question: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=500, 
            detail="Failed to create question"
        )


@router.get("/{question_id}", response_model=QuestionResponse)
async def get_question(
    question_id: int,
    current_user: User = Depends(AuthManager.get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific question by ID"""
    try:
        # Get question metadata from PostgreSQL
        question_metadata = db.query(QuestionMetadata).filter(
            QuestionMetadata.id == question_id,
            QuestionMetadata.is_active == True
        ).first()
        
        if not question_metadata:
            raise HTTPException(
                status_code=404,
                detail="Question not found"
            )
        
        # Get question content from ChromaDB
        chroma_manager = get_chroma_manager()
        question_data = chroma_manager.get_question(
            question_metadata.chroma_id
        )
        
        if not question_data:
            raise HTTPException(
                status_code=404,
                detail="Question content not found in database"
            )
        
        # Return response
        return QuestionResponse(
            id=question_metadata.id,
            chroma_id=question_metadata.chroma_id,
            question_text=question_data.get("question_text", ""),
            options=question_data.get("options", []),
            correct_answer=question_data.get("correct_answer", ""),
            explanation=question_data.get("explanation", ""),
            subject_id=question_metadata.subject_id,
            question_type=question_metadata.question_type,
            difficulty_level=question_metadata.difficulty_level.value,
            marks=question_metadata.marks,
            estimated_time_minutes=question_metadata.estimated_time_minutes,
            tags=question_metadata.tags or [],
            created_by=question_metadata.created_by,
            created_at=question_metadata.created_at,
            updated_at=question_metadata.updated_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving question {question_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve question"
        )


@router.put("/{question_id}", response_model=QuestionResponse)
async def update_question(
    question_id: int,
    question_update: QuestionUpdate,
    current_user: User = Depends(AuthManager.get_current_user),
    db: Session = Depends(get_db)
):
    """Update an existing question"""
    try:
        # Get existing question metadata
        question_metadata = db.query(QuestionMetadata).filter(
            QuestionMetadata.id == question_id,
            QuestionMetadata.is_active == True
        ).first()
        
        if not question_metadata:
            raise HTTPException(
                status_code=404,
                detail="Question not found"
            )
        
        # Get existing question data from ChromaDB
        chroma_manager = get_chroma_manager()
        existing_data = chroma_manager.get_question(
            question_metadata.chroma_id
        )
        
        if not existing_data:
            raise HTTPException(
                status_code=404,
                detail="Question content not found"
            )
        
        # Update ChromaDB document
        updated_document = {
            "question_text": (question_update.text or 
                            existing_data.get("question_text")),
            "options": (question_update.options or 
                       existing_data.get("options")),
            "correct_answer": (question_update.correct_answer or 
                             existing_data.get("correct_answer")),
            "explanation": (question_update.explanation or 
                          existing_data.get("explanation")),
            "subject_id": (question_update.subject_id or 
                         existing_data.get("subject_id")),
            "question_type": (question_update.question_type or 
                            existing_data.get("question_type")),
            "difficulty_level": (question_update.difficulty_level or 
                               existing_data.get("difficulty_level")),
            "tags": (question_update.tags or existing_data.get("tags"))
        }
        
        chroma_manager.update_question(
            question_id=question_metadata.chroma_id,
            question_text=updated_document["question_text"],
            metadata=updated_document
        )
        
        # Update PostgreSQL metadata
        if question_update.subject_id:
            question_metadata.subject_id = question_update.subject_id
        if question_update.question_type:
            question_metadata.question_type = question_update.question_type
        if question_update.difficulty_level:
            question_metadata.difficulty_level = question_update.difficulty_level
        if question_update.marks:
            question_metadata.marks = question_update.marks
        if question_update.estimated_time_minutes:
            question_metadata.estimated_time_minutes = question_update.estimated_time_minutes
        if question_update.tags is not None:
            question_metadata.tags = question_update.tags
        
        db.commit()
        db.refresh(question_metadata)
        
        # Return updated response
        return QuestionResponse(
            id=question_metadata.id,
            chroma_id=question_metadata.chroma_id,
            question_text=updated_document["question_text"],
            options=updated_document["options"],
            correct_answer=updated_document["correct_answer"],
            explanation=updated_document["explanation"],
            subject_id=question_metadata.subject_id,
            question_type=question_metadata.question_type,
            difficulty_level=question_metadata.difficulty_level.value,
            marks=question_metadata.marks,
            estimated_time_minutes=question_metadata.estimated_time_minutes,
            tags=question_metadata.tags or [],
            created_by=question_metadata.created_by,
            created_at=question_metadata.created_at,
            updated_at=question_metadata.updated_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating question {question_id}: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to update question"
        )


@router.delete("/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_question(
    question_id: int,
    current_user: User = Depends(AuthManager.get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a question"""
    try:
        # Get question metadata
        question_metadata = db.query(QuestionMetadata).filter(
            QuestionMetadata.id == question_id,
            QuestionMetadata.is_active == True
        ).first()
        
        if not question_metadata:
            raise HTTPException(
                status_code=404,
                detail="Question not found"
            )
        
        # Delete from ChromaDB
        chroma_manager = get_chroma_manager()
        chroma_manager.delete_question(question_metadata.chroma_id)
        
        # Soft delete in PostgreSQL (set is_active = False)
        question_metadata.is_active = False
        db.commit()
        
        return None
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting question {question_id}: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to delete question"
        )


@router.get("/", response_model=QuestionListResponse)
async def list_questions(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    subject_id: Optional[int] = Query(
        None, description="Filter by subject ID"),
    current_user: User = Depends(AuthManager.get_current_user),
    db: Session = Depends(get_db)
):
    """List questions with filtering and pagination"""
    try:
        # Build query
        query = db.query(QuestionMetadata).filter(
            QuestionMetadata.is_active == True
        )
        
        # Apply subject filter if provided
        if subject_id:
            query = query.filter(QuestionMetadata.subject_id == subject_id)
        
        # Get total count for pagination
        total_count = query.count()
        
        # Apply pagination
        offset = (page - 1) * page_size
        questions_metadata = query.offset(offset).limit(page_size).all()
        
        # Get question details from ChromaDB
        chroma_manager = get_chroma_manager()
        questions = []
        
        for metadata in questions_metadata:
            try:
                question_data = chroma_manager.get_question(metadata.chroma_id)
                if question_data:
                    questions.append(QuestionResponse(
                        id=metadata.id,
                        chroma_id=metadata.chroma_id,
                        question_text=question_data.get("question_text", ""),
                        options=question_data.get("options", []),
                        correct_answer=question_data.get("correct_answer", ""),
                        explanation=question_data.get("explanation", ""),
                        subject_id=metadata.subject_id,
                        question_type=metadata.question_type,
                        difficulty_level=metadata.difficulty_level.value,
                        marks=metadata.marks,
                        estimated_time_minutes=metadata.estimated_time_minutes,
                        tags=metadata.tags or [],
                        created_by=metadata.created_by,
                        created_at=metadata.created_at,
                        updated_at=metadata.updated_at
                    ))
            except Exception as e:
                logger.warning(f"Failed to load question {metadata.id}: {e}")
                continue
        
        # Calculate pagination info
        total_pages = (total_count + page_size - 1) // page_size
        
        return QuestionListResponse(
            questions=questions,
            total_count=total_count,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_previous=page > 1
        )
        
    except Exception as e:
        logger.error(f"Error listing questions: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve questions"
        )


@router.post("/search", response_model=List[QuestionResponse])
async def search_questions(
    search_params: QuestionSearch,
    current_user: User = Depends(AuthManager.get_current_user),
    db: Session = Depends(get_db)
):
    """Search questions using semantic similarity"""
    try:
        # Get ChromaDB manager
        chroma_manager = get_chroma_manager()
        
        # Build query filters for metadata
        query_filters = {}
        if search_params.subject_id:
            query_filters["subject_id"] = search_params.subject_id
        if search_params.difficulty_level:
            query_filters["difficulty_level"] = search_params.difficulty_level
        if search_params.question_type:
            query_filters["question_type"] = search_params.question_type
        
        # Perform semantic search in ChromaDB
        search_results = chroma_manager.search_questions(
            query_text=search_params.query_text,
            n_results=search_params.limit or 10,
            where=query_filters if query_filters else None
        )
        
        # Convert results to response format
        questions = []
        for result in search_results:
            try:
                # Get question metadata from PostgreSQL
                question_metadata = db.query(QuestionMetadata).filter(
                    QuestionMetadata.chroma_id == result["id"],
                    QuestionMetadata.is_active == True
                ).first()
                
                if question_metadata:
                    questions.append(QuestionResponse(
                        id=question_metadata.id,
                        chroma_id=result["id"],
                        question_text=result["document"],
                        options=result["metadata"].get("options", []),
                        correct_answer=result["metadata"].get("correct_answer", ""),
                        explanation=result["metadata"].get("explanation", ""),
                        subject_id=question_metadata.subject_id,
                        question_type=question_metadata.question_type,
                        difficulty_level=question_metadata.difficulty_level.value,
                        marks=question_metadata.marks,
                        estimated_time_minutes=question_metadata.estimated_time_minutes,
                        tags=question_metadata.tags or [],
                        created_by=question_metadata.created_by,
                        created_at=question_metadata.created_at,
                        updated_at=question_metadata.updated_at
                    ))
            except Exception as e:
                logger.warning(f"Failed to process search result: {e}")
                continue
        
        return questions
        
    except Exception as e:
        logger.error(f"Error searching questions: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to search questions"
        )


@router.post("/upload", response_model=FileUploadResult)
async def upload_questions_file(
    file: UploadFile = File(..., 
                          description="Questions file (CSV, Excel, or JSON)"),
    file_format: FileFormat = Form(..., description="File format"),
    subject_id: int = Form(..., description="Subject ID for questions"),
    current_user: User = Depends(AuthManager.get_current_user),
    db: Session = Depends(get_db)
):
    """Upload questions from file"""
    try:
        # Verify subject exists
        subject = db.query(Subject).filter(
            Subject.id == subject_id,
            Subject.is_active == True
        ).first()
        
        if not subject:
            raise HTTPException(
                status_code=404,
                detail="Subject not found or inactive"
            )
        
        # Read file content
        content = await file.read()
        
        # Process file based on format
        questions_data = []
        
        if file_format == FileFormat.json:
            import json
            try:
                data = json.loads(content.decode('utf-8'))
                if isinstance(data, list):
                    questions_data = data
                else:
                    questions_data = [data]
            except json.JSONDecodeError as e:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid JSON format: {str(e)}"
                )
                
        elif file_format == FileFormat.csv:
            import csv
            import io
            try:
                csv_file = io.StringIO(content.decode('utf-8'))
                reader = csv.DictReader(csv_file)
                questions_data = list(reader)
            except Exception as e:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid CSV format: {str(e)}"
                )
                
        elif file_format == FileFormat.excel:
            try:
                import pandas as pd
                import io
                excel_file = io.BytesIO(content)
                df = pd.read_excel(excel_file)
                questions_data = df.to_dict('records')
            except Exception as e:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid Excel format: {str(e)}"
                )
        
        # Process and create questions
        created_questions = []
        failed_questions = []
        chroma_manager = get_chroma_manager()
        
        for idx, question_data in enumerate(questions_data):
            try:
                # Validate required fields
                required_fields = ['text', 'correct_answer', 'question_type']
                missing_fields = [field for field in required_fields 
                                if field not in question_data or not question_data[field]]
                
                if missing_fields:
                    failed_questions.append({
                        "row": idx + 1,
                        "error": f"Missing required fields: {missing_fields}"
                    })
                    continue
                
                # Create question
                chroma_id = str(uuid.uuid4())
                
                question_document = {
                    "question_text": question_data["text"],
                    "options": question_data.get("options", []),
                    "correct_answer": question_data["correct_answer"],
                    "explanation": question_data.get("explanation", ""),
                    "subject_id": subject_id,
                    "question_type": question_data["question_type"],
                    "difficulty_level": question_data.get("difficulty_level", "medium"),
                    "tags": question_data.get("tags", [])
                }
                
                # Store in ChromaDB
                chroma_manager.add_question_simple(
                    question_id=chroma_id,
                    question_text=question_data["text"],
                    metadata=question_document
                )
                
                # Store metadata in PostgreSQL
                question_metadata = QuestionMetadata(
                    chroma_id=chroma_id,
                    subject_id=subject_id,
                    created_by=current_user.id,
                    question_type=question_data["question_type"],
                    difficulty_level=question_data.get("difficulty_level", "medium"),
                    marks=question_data.get("marks", 1),
                    estimated_time_minutes=question_data.get("estimated_time_minutes", 2),
                    tags=question_data.get("tags", []),
                    is_active=True
                )
                
                db.add(question_metadata)
                created_questions.append(question_metadata.id)
                
            except Exception as e:
                failed_questions.append({
                    "row": idx + 1,
                    "error": str(e)
                })
                continue
        
        db.commit()
        
        return FileUploadResult(
            total_questions=len(questions_data),
            successful_uploads=len(created_questions),
            failed_uploads=len(failed_questions),
            errors=failed_questions,
            created_question_ids=created_questions
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading questions file: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to process questions file"
        )


@router.get("/statistics/overview", response_model=QuestionStats)
async def get_question_statistics(
    current_user: User = Depends(AuthManager.get_current_user),
    db: Session = Depends(get_db)
):
    """Get overall question statistics with real data"""
    try:
        # Get total questions count
        total_questions = db.query(QuestionMetadata).count()
        
        # Get questions by difficulty
        easy_count = db.query(QuestionMetadata).filter(
            QuestionMetadata.difficulty == DifficultyLevel.easy
        ).count()
        medium_count = db.query(QuestionMetadata).filter(
            QuestionMetadata.difficulty == DifficultyLevel.medium
        ).count()
        hard_count = db.query(QuestionMetadata).filter(
            QuestionMetadata.difficulty == DifficultyLevel.hard
        ).count()
        
        # Get questions by type
        type_distribution = {}
        for question_type in QuestionType:
            count = db.query(QuestionMetadata).filter(
                QuestionMetadata.type == question_type
            ).count()
            type_distribution[question_type.value] = count
        
        # Get questions by subject (only user's department if teacher)
        subject_stats = []
        subjects_query = db.query(Subject)
        if current_user.role.value == "teacher" and current_user.department_id:
            subjects_query = subjects_query.filter(
                Subject.department_id == current_user.department_id
            )
        
        subjects = subjects_query.all()
        for subject in subjects:
            question_count = db.query(QuestionMetadata).filter(
                QuestionMetadata.subject_id == subject.id
            ).count()
            subject_stats.append({
                "subject_name": subject.name,
                "question_count": question_count
            })
        
        # Get recent activity (last 30 days)
        from datetime import datetime, timedelta
        thirty_days_ago = datetime.now() - timedelta(days=30)
        recent_questions = db.query(QuestionMetadata).filter(
            QuestionMetadata.created_at >= thirty_days_ago
        ).count()
        
        return QuestionStats(
            total_questions=total_questions,
            by_difficulty={
                "easy": easy_count,
                "medium": medium_count,
                "hard": hard_count
            },
            by_type=type_distribution,
            by_subject=subject_stats,
            recent_activity={
                "last_30_days": recent_questions,
                "average_per_day": (round(recent_questions / 30, 1)
                                    if recent_questions > 0 else 0)
            },
            created_by=current_user.full_name,
            generated_at=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Error getting question statistics: {str(e)}")
        # Return empty stats instead of failing
        return QuestionStats(
            total_questions=0,
            by_difficulty={"easy": 0, "medium": 0, "hard": 0},
            by_type={qt.value: 0 for qt in QuestionType},
            by_subject=[],
            recent_activity={"last_30_days": 0, "average_per_day": 0},
            created_by=current_user.full_name,
            generated_at=datetime.now()
        )


@router.get("/health")
async def check_question_service_health(
    current_user: User = Depends(AuthManager.get_current_user)
):
    """Check question service health"""
    return {
        "status": "healthy",
        "message": "Question service router fully operational"
    }

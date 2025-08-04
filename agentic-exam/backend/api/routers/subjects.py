"""
Subjects API Router
Handles subject management operations
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from ...database.connection import DatabaseManager
from ...database.base import get_db
from ...database.models import User, UserRole, Subject, Department
from ...auth.manager import AuthManager, require_teacher
from ...schemas import (
    SubjectResponse,
    SubjectCreate,
    SubjectUpdate,
    SubjectWithDetailsResponse,
    MessageResponse
)


router = APIRouter()


@router.get("/", response_model=list[SubjectResponse])
async def get_subjects(
    department_id: Optional[int] = Query(None),
    is_active: Optional[bool] = Query(None),
    created_by: Optional[int] = Query(None),
    current_user: User = Depends(AuthManager.get_current_user),
    db: Session = Depends(get_db)
):
    """Get list of subjects"""
    
    query = db.query(Subject)
    
    if department_id:
        query = query.filter(Subject.department_id == department_id)
    
    if is_active is not None:
        query = query.filter(Subject.is_active == is_active)
    
    if created_by:
        query = query.filter(Subject.created_by == created_by)
    
    # Students can only see active subjects from their department
    if current_user.role == UserRole.STUDENT:
        query = query.filter(Subject.is_active == True)
        if current_user.department_id:
            query = query.filter(Subject.department_id == current_user.department_id)
    
    subjects = query.all()
    return [SubjectResponse.from_orm(subject) for subject in subjects]


@router.post("/", response_model=SubjectResponse)
async def create_subject(
    subject_data: SubjectCreate,
    current_user: User = Depends(require_teacher),
    db: Session = Depends(get_db)
):
    """Create a new subject (teacher/admin only)"""
    
    # Check if department exists
    department = db.query(Department).filter(
        Department.id == subject_data.department_id
    ).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )
    
    # Check if subject code already exists in this department
    existing_subject = db.query(Subject).filter(
        Subject.department_id == subject_data.department_id,
        Subject.code == subject_data.code
    ).first()
    if existing_subject:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Subject code already exists in this department"
        )
    
    # Teachers can only create subjects in their own department
    if (current_user.role == UserRole.TEACHER and 
        current_user.department_id != subject_data.department_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only create subjects in your own department"
        )
    
    # Create subject
    new_subject = Subject(
        name=subject_data.name,
        code=subject_data.code,
        description=subject_data.description,
        credit_hours=subject_data.credit_hours,
        department_id=subject_data.department_id,
        created_by=current_user.id,
        is_active=True
    )
    
    db.add(new_subject)
    db.commit()
    db.refresh(new_subject)
    
    return SubjectResponse.from_orm(new_subject)


@router.get("/{subject_id}", response_model=SubjectWithDetailsResponse)
async def get_subject(
    subject_id: int,
    current_user: User = Depends(AuthManager.get_current_user),
    db: Session = Depends(get_db)
):
    """Get subject by ID with details"""
    
    subject = db.query(Subject).filter(Subject.id == subject_id).first()
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found"
        )
    
    # Students can only view active subjects from their department
    if current_user.role == UserRole.STUDENT:
        if not subject.is_active:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Subject not found"
            )
        if (current_user.department_id and 
            subject.department_id != current_user.department_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot access subjects from other departments"
            )
    
    # Get additional details
    from ...schemas import UserResponse, DepartmentResponse
    
    creator = None
    if subject.created_by:
        creator_user = db.query(User).filter(User.id == subject.created_by).first()
        if creator_user:
            creator = UserResponse.from_orm(creator_user)
    
    department = None
    if subject.department_id:
        dept = db.query(Department).filter(Department.id == subject.department_id).first()
        if dept:
            department = DepartmentResponse.from_orm(dept)
    
    # Get enrollment count from exam sessions or user-subject relationships
    try:
        from ...database.models import ExamSession, Exam
        # Count unique students who have taken exams in this subject
        enrollment_count = db.query(ExamSession).join(Exam).filter(
            Exam.subject_id == subject_id
        ).distinct(ExamSession.student_id).count()
    except Exception:
        enrollment_count = 0  # Fallback if enrollment data not available
    
    # Create response
    subject_dict = SubjectResponse.from_orm(subject).dict()
    subject_dict.update({
        "creator": creator,
        "department": department,
        "enrollment_count": enrollment_count
    })
    
    return SubjectWithDetailsResponse(**subject_dict)


@router.put("/{subject_id}", response_model=SubjectResponse)
async def update_subject(
    subject_id: int,
    subject_data: SubjectUpdate,
    current_user: User = Depends(require_teacher),
    db: Session = Depends(get_db)
):
    """Update subject (creator/admin only)"""
    
    subject = db.query(Subject).filter(Subject.id == subject_id).first()
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found"
        )
    
    # Only admin or creator can update
    if (current_user.role != UserRole.ADMIN and 
        subject.created_by != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this subject"
        )
    
    # Update fields
    update_data = subject_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(subject, field, value)
    
    db.commit()
    db.refresh(subject)
    
    return SubjectResponse.from_orm(subject)


@router.delete("/{subject_id}", response_model=MessageResponse)
async def delete_subject(
    subject_id: int,
    current_user: User = Depends(require_teacher),
    db: Session = Depends(get_db)
):
    """Delete subject (creator/admin only)"""
    
    subject = db.query(Subject).filter(Subject.id == subject_id).first()
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found"
        )
    
    # Only admin or creator can delete
    if (current_user.role != UserRole.ADMIN and 
        subject.created_by != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this subject"
        )
    
    # Soft delete by deactivating
    subject.is_active = False
    db.commit()
    
    return MessageResponse(message="Subject successfully deactivated")


@router.post("/{subject_id}/activate", response_model=MessageResponse)
async def activate_subject(
    subject_id: int,
    current_user: User = Depends(require_teacher),
    db: Session = Depends(get_db)
):
    """Activate subject (creator/admin only)"""
    
    subject = db.query(Subject).filter(Subject.id == subject_id).first()
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found"
        )
    
    # Only admin or creator can activate
    if (current_user.role != UserRole.ADMIN and 
        subject.created_by != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to activate this subject"
        )
    
    subject.is_active = True
    db.commit()
    
    return MessageResponse(message="Subject successfully activated")


@router.get("/department/{department_id}", response_model=list[SubjectResponse])
async def get_subjects_by_department(
    department_id: int,
    is_active: Optional[bool] = Query(None),
    current_user: User = Depends(AuthManager.get_current_user),
    db: Session = Depends(get_db)
):
    """Get subjects by department"""
    
    # Check if department exists
    department = db.query(Department).filter(Department.id == department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )
    
    query = db.query(Subject).filter(Subject.department_id == department_id)
    
    if is_active is not None:
        query = query.filter(Subject.is_active == is_active)
    
    # Students can only see active subjects from their own department
    if current_user.role == UserRole.STUDENT:
        query = query.filter(Subject.is_active == True)
        if (current_user.department_id and 
            department_id != current_user.department_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot access subjects from other departments"
            )
    
    subjects = query.all()
    return [SubjectResponse.from_orm(subject) for subject in subjects]

"""
Departments API Router
Handles department management operations
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from ...database.connection import DatabaseManager
from ...database.models import User, UserRole, Department, Institution
from ...auth.manager import require_admin, require_department_head
from ...schemas import (
    DepartmentResponse,
    DepartmentCreate,
    DepartmentUpdate,
    DepartmentWithUsersResponse,
    MessageResponse
)


router = APIRouter()


@router.get("/", response_model=list[DepartmentResponse])
async def get_departments(
    institution_id: Optional[int] = Query(None),
    is_active: Optional[bool] = Query(None),
    db: Session = Depends(DatabaseManager.get_session)
):
    """Get list of departments"""
    
    query = db.query(Department)
    
    if institution_id:
        query = query.filter(Department.institution_id == institution_id)
    
    if is_active is not None:
        query = query.filter(Department.is_active == is_active)
    
    departments = query.all()
    return [DepartmentResponse.from_orm(dept) for dept in departments]


@router.post("/", response_model=DepartmentResponse)
async def create_department(
    department_data: DepartmentCreate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(DatabaseManager.get_session)
):
    """Create a new department (admin only)"""
    
    # Check if institution exists
    institution = db.query(Institution).filter(
        Institution.id == department_data.institution_id
    ).first()
    if not institution:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Institution not found"
        )
    
    # Check if department code already exists in this institution
    existing_dept = db.query(Department).filter(
        Department.institution_id == department_data.institution_id,
        Department.code == department_data.code
    ).first()
    if existing_dept:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Department code already exists in this institution"
        )
    
    # Check if head of department exists and is eligible
    if department_data.head_of_department:
        head = db.query(User).filter(
            User.id == department_data.head_of_department
        ).first()
        if not head:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Head of department not found"
            )
        if head.role not in [UserRole.DEPARTMENT_HEAD, UserRole.ADMIN]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User is not eligible to be department head"
            )
    
    # Create department
    new_department = Department(
        name=department_data.name,
        code=department_data.code,
        description=department_data.description,
        institution_id=department_data.institution_id,
        head_of_department=department_data.head_of_department,
        is_active=True
    )
    
    db.add(new_department)
    db.commit()
    db.refresh(new_department)
    
    return DepartmentResponse.from_orm(new_department)


@router.get("/{department_id}", response_model=DepartmentWithUsersResponse)
async def get_department(
    department_id: int,
    db: Session = Depends(DatabaseManager.get_session)
):
    """Get department by ID with user count"""
    
    department = db.query(Department).filter(
        Department.id == department_id
    ).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )
    
    # Get user count
    user_count = db.query(User).filter(
        User.department_id == department_id
    ).count()
    
    # Get head details
    head = None
    if department.head_of_department:
        head_user = db.query(User).filter(
            User.id == department.head_of_department
        ).first()
        if head_user:
            from ...schemas import UserResponse
            head = UserResponse.from_orm(head_user)
    
    # Create response
    dept_dict = DepartmentResponse.from_orm(department).dict()
    dept_dict.update({
        "user_count": user_count,
        "head": head
    })
    
    return DepartmentWithUsersResponse(**dept_dict)


@router.put("/{department_id}", response_model=DepartmentResponse)
async def update_department(
    department_id: int,
    department_data: DepartmentUpdate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(DatabaseManager.get_session)
):
    """Update department (admin only)"""
    
    department = db.query(Department).filter(
        Department.id == department_id
    ).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )
    
    # Check if new head of department exists and is eligible
    if department_data.head_of_department:
        head = db.query(User).filter(
            User.id == department_data.head_of_department
        ).first()
        if not head:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Head of department not found"
            )
        if head.role not in [UserRole.DEPARTMENT_HEAD, UserRole.ADMIN]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User is not eligible to be department head"
            )
    
    # Update fields
    update_data = department_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(department, field, value)
    
    db.commit()
    db.refresh(department)
    
    return DepartmentResponse.from_orm(department)


@router.delete("/{department_id}", response_model=MessageResponse)
async def delete_department(
    department_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(DatabaseManager.get_session)
):
    """Delete department (admin only)"""
    
    department = db.query(Department).filter(
        Department.id == department_id
    ).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )
    
    # Check if department has users
    user_count = db.query(User).filter(
        User.department_id == department_id
    ).count()
    if user_count > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete department with {user_count} users. "
                   "Please reassign or remove users first."
        )
    
    # Soft delete by deactivating
    department.is_active = False
    db.commit()
    
    return MessageResponse(message="Department successfully deactivated")


@router.post("/{department_id}/activate", response_model=MessageResponse)
async def activate_department(
    department_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(DatabaseManager.get_session)
):
    """Activate department (admin only)"""
    
    department = db.query(Department).filter(
        Department.id == department_id
    ).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )
    
    department.is_active = True
    db.commit()
    
    return MessageResponse(message="Department successfully activated")


@router.get("/{department_id}/stats")
async def get_department_stats(
    department_id: int,
    current_user: User = Depends(require_department_head),
    db: Session = Depends(DatabaseManager.get_session)
):
    """Get department statistics"""
    
    department = db.query(Department).filter(
        Department.id == department_id
    ).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )
    
    # Check if user is head of this department or admin
    if (current_user.role != UserRole.ADMIN and 
        department.head_of_department != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view department statistics"
        )
    
    # Get user counts by role
    role_counts = db.query(
        User.role, 
        func.count(User.id)
    ).filter(
        User.department_id == department_id
    ).group_by(User.role).all()
    
    total_users = db.query(User).filter(
        User.department_id == department_id
    ).count()
    
    active_users = db.query(User).filter(
        User.department_id == department_id,
        User.is_active == True
    ).count()
    
    return {
        "department_id": department_id,
        "department_name": department.name,
        "total_users": total_users,
        "active_users": active_users,
        "inactive_users": total_users - active_users,
        "role_distribution": {role: count for role, count in role_counts}
    }

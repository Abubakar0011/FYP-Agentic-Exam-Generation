"""
Authentication API Router
Handles login, registration, token refresh, and logout
"""
import sys
import os
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
import hashlib

# Add the project root to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '../../..'))

from backend.database.connection import DatabaseManager
from backend.database.models import User, UserRole
from backend.database.base import get_db
from backend.auth.manager import AuthManager
from backend.schemas import (
    UserLoginRequest,
    UserRegisterRequest,
    TokenResponse,
    RefreshTokenRequest,
    PasswordChangeRequest,
    MessageResponse,
    UserResponse
)
from ...core.settings import settings


router = APIRouter()
security = HTTPBearer()


@router.post("/register", response_model=TokenResponse)
async def register(
    user_data: UserRegisterRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """Register a new user"""
    
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Check if employee_id or student_id already exists
    if user_data.employee_id:
        existing_employee = db.query(User).filter(
            User.employee_id == user_data.employee_id
        ).first()
        if existing_employee:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Employee ID already exists"
            )
    
    if user_data.student_id:
        existing_student = db.query(User).filter(
            User.student_id == user_data.student_id
        ).first()
        if existing_student:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Student ID already exists"
            )
    
    # Create new user
    hashed_password = AuthManager.hash_password(user_data.password)
    
    new_user = User(
        email=user_data.email,
        password_hash=hashed_password,
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        role=user_data.role,
        department_id=user_data.department_id,
        employee_id=user_data.employee_id,
        student_id=user_data.student_id,
        phone=getattr(user_data, 'phone', None),
        address=getattr(user_data, 'address', None),
        date_of_birth=getattr(user_data, 'date_of_birth', None),
        is_active=True,
        email_verified=False  # Email verification can be added later
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Create tokens
    access_token = AuthManager.create_access_token(
        data={"sub": str(new_user.id)}
    )
    refresh_token = AuthManager.create_refresh_token(new_user.id)
    
    # Create session
    token_hash = hashlib.sha256(access_token.encode()).hexdigest()
    AuthManager.create_user_session(
        db=db,
        user_id=new_user.id,
        token_hash=token_hash,
        device_info=request.headers.get("User-Agent"),
        ip_address=request.client.host
    )
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.access_token_expire_minutes * 60,
        user=UserResponse.from_orm(new_user)
    )


@router.post("/login", response_model=TokenResponse)
async def login(
    credentials: UserLoginRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """Authenticate user and return JWT tokens"""
    
    user = AuthManager.authenticate_user(
        db, credentials.email, credentials.password
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Update last login
    user.last_login = datetime.utcnow()
    db.commit()
    
    # Create tokens
    access_token = AuthManager.create_access_token(
        data={"sub": str(user.id)}
    )
    refresh_token = AuthManager.create_refresh_token(user.id)
    
    # Create session
    token_hash = hashlib.sha256(access_token.encode()).hexdigest()
    AuthManager.create_user_session(
        db=db,
        user_id=user.id,
        token_hash=token_hash,
        device_info=request.headers.get("User-Agent"),
        ip_address=request.client.host
    )
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.access_token_expire_minutes * 60,
        user=UserResponse.from_orm(user)
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    token_data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    """Refresh access token using refresh token"""
    
    try:
        payload = AuthManager.verify_token(token_data.refresh_token)
        
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type"
            )
        
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        user = db.query(User).filter(User.id == int(user_id)).first()
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive"
            )
        
        # Create new access token
        access_token = AuthManager.create_access_token(
            data={"sub": str(user.id)}
        )
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=token_data.refresh_token,  # Keep same refresh token
            expires_in=settings.access_token_expire_minutes * 60,
            user=UserResponse.from_orm(user)
        )
        
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )


@router.post("/logout", response_model=MessageResponse)
async def logout(
    current_user: User = Depends(AuthManager.get_current_user),
    db: Session = Depends(get_db)
):
    """Logout current user (invalidate current session)"""
    
    # For now, we'll invalidate all sessions for simplicity
    # In a more sophisticated system, we'd track individual sessions
    AuthManager.invalidate_user_sessions(db, current_user.id)
    
    return MessageResponse(message="Successfully logged out")


@router.post("/logout-all", response_model=MessageResponse)
async def logout_all_devices(
    current_user: User = Depends(AuthManager.get_current_user),
    db: Session = Depends(get_db)
):
    """Logout from all devices (invalidate all sessions)"""
    
    AuthManager.invalidate_user_sessions(db, current_user.id)
    
    return MessageResponse(message="Successfully logged out from all devices")


@router.post("/change-password", response_model=MessageResponse)
async def change_password(
    password_data: PasswordChangeRequest,
    current_user: User = Depends(AuthManager.get_current_user),
    db: Session = Depends(get_db)
):
    """Change user password"""
    
    # Verify current password
    if not AuthManager.verify_password(
        password_data.current_password, 
        current_user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    # Hash new password
    new_password_hash = AuthManager.hash_password(password_data.new_password)
    
    # Update password
    current_user.password_hash = new_password_hash
    current_user.updated_at = datetime.utcnow()
    db.commit()
    
    # Invalidate all sessions (force re-login)
    AuthManager.invalidate_user_sessions(db, current_user.id)
    
    return MessageResponse(message="Password changed successfully. Please log in again.")


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: User = Depends(AuthManager.get_current_user)
):
    """Get current user profile"""
    return UserResponse.from_orm(current_user)


@router.get("/verify-token")
async def verify_token(
    current_user: User = Depends(AuthManager.get_current_user)
):
    """Verify if current token is valid"""
    return {
        "valid": True,
        "user_id": current_user.id,
        "email": current_user.email,
        "role": current_user.role
    }

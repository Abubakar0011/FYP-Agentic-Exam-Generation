"""
Database Connection and Session Management
"""
import logging
from contextlib import contextmanager
from typing import Generator

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .base import SessionLocal, engine, get_db
from .models import *  # Import all models
from backend.core.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class DatabaseManager:
    """Database connection and operation manager"""
    
    @staticmethod
    def test_connection() -> bool:
        """Test database connectivity"""
        try:
            with engine.connect() as connection:
                result = connection.execute(text("SELECT 1"))
                return result.fetchone()[0] == 1
        except SQLAlchemyError as e:
            logger.error(f"Database connection test failed: {e}")
            return False
    
    @classmethod
    def get_database_info(cls) -> dict:
        """Get database connection and metadata information"""
        try:
            with engine.connect() as conn:
                # Check database type
                db_url = settings.database_url.lower()
                
                if "postgresql" in db_url:
                    # PostgreSQL queries
                    version_result = conn.execute(text("SELECT version()"))
                    version = version_result.fetchone()[0]
                    
                    db_name_result = conn.execute(text("SELECT current_database()"))
                    db_name = db_name_result.fetchone()[0]
                    
                    table_count_result = conn.execute(text("""
                        SELECT COUNT(*) 
                        FROM information_schema.tables 
                        WHERE table_schema = 'public'
                    """))
                    table_count = table_count_result.fetchone()[0]
                    
                elif "sqlite" in db_url:
                    # SQLite queries
                    version_result = conn.execute(text("SELECT sqlite_version()"))
                    version = f"SQLite {version_result.fetchone()[0]}"
                    
                    # Extract database name from file path
                    import os
                    db_path = db_url.replace("sqlite:///", "").replace("sqlite://", "")
                    db_name = os.path.basename(db_path)
                    
                    table_count_result = conn.execute(text("""
                        SELECT COUNT(*) 
                        FROM sqlite_master 
                        WHERE type='table' AND name NOT LIKE 'sqlite_%'
                    """))
                    table_count = table_count_result.fetchone()[0]
                    
                else:
                    # Unknown database type
                    version = "Unknown"
                    db_name = "Unknown"
                    table_count = 0
                
                return {
                    "status": "connected",
                    "database_name": db_name,
                    "version": version,
                    "table_count": table_count,
                    "url": settings.database_url.split("@")[-1] if "@" in settings.database_url else settings.database_url
                }
        except SQLAlchemyError as e:
            logger.error(f"Failed to get database info: {e}")
            return {"status": "error", "error": str(e)}
    
    @staticmethod
    @contextmanager
    def get_session() -> Generator[Session, None, None]:
        """Context manager for database sessions"""
        session = SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Database session error: {e}")
            raise
        finally:
            session.close()
    
    @staticmethod
    def create_all_tables():
        """Create all database tables"""
        try:
            from .models import Base
            Base.metadata.create_all(bind=engine)
            logger.info("All database tables created successfully")
            return True
        except SQLAlchemyError as e:
            logger.error(f"Failed to create tables: {e}")
            return False
    
    @staticmethod
    def drop_all_tables():
        """Drop all database tables (use with caution!)"""
        try:
            from .models import Base
            Base.metadata.drop_all(bind=engine)
            logger.warning("All database tables dropped")
            return True
        except SQLAlchemyError as e:
            logger.error(f"Failed to drop tables: {e}")
            return False
    
    @staticmethod
    def execute_sql_file(file_path: str) -> bool:
        """Execute SQL commands from a file"""
        try:
            with open(file_path, 'r') as file:
                sql_content = file.read()
            
            # Split by semicolon and execute each statement
            statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]
            
            with engine.connect() as connection:
                for statement in statements:
                    if statement:
                        connection.execute(text(statement))
                connection.commit()
            
            logger.info(f"Successfully executed SQL file: {file_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to execute SQL file {file_path}: {e}")
            return False


class DatabaseInitializer:
    """Initialize database with default data"""
    
    @staticmethod
    def initialize_database():
        """Initialize database with schema and default data"""
        try:
            # First, create tables using SQLAlchemy
            DatabaseManager.create_all_tables()
            
            # Then execute the schema SQL for additional setup
            schema_path = settings.project_root / "database" / "schema.sql"
            if schema_path.exists():
                DatabaseManager.execute_sql_file(str(schema_path))
            
            # Execute initial migration
            migration_path = settings.project_root / "database" / "migrations" / "001_initial_schema.sql"
            if migration_path.exists():
                DatabaseManager.execute_sql_file(str(migration_path))
            
            logger.info("Database initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            return False
    
    @staticmethod
    def seed_test_data():
        """Seed database with test data for development"""
        with DatabaseManager.get_session() as session:
            try:
                # Check if we already have data
                existing_institutions = session.query(Institution).count()
                if existing_institutions > 0:
                    logger.info("Database already has data, skipping seed")
                    return True
                
                # Create test institution
                institution = Institution(
                    name="University of Peshawar",
                    code="UOP",
                    email="admin@uop.edu.pk",
                    website="https://uop.edu.pk"
                )
                session.add(institution)
                session.flush()  # Get the ID
                
                # Create test departments
                departments_data = [
                    {"name": "Computer Science", "code": "CS", "description": "Department of Computer Science and Engineering"},
                    {"name": "Information Technology", "code": "IT", "description": "Department of Information Technology"},
                    {"name": "Software Engineering", "code": "SE", "description": "Department of Software Engineering"},
                    {"name": "Data Science", "code": "DS", "description": "Department of Data Science and Analytics"},
                    {"name": "Cybersecurity", "code": "CYB", "description": "Department of Cybersecurity"},
                    {"name": "Mathematics", "code": "MATH", "description": "Department of Mathematics"},
                ]
                
                departments = []
                for dept_data in departments_data:
                    dept = Department(
                        institution_id=institution.id,
                        **dept_data
                    )
                    session.add(dept)
                    departments.append(dept)
                
                session.flush()  # Get department IDs
                
                # Create default admin user
                from passlib.hash import bcrypt
                admin_user = User(
                    email="admin@uop.edu.pk",
                    password_hash=bcrypt.hash("admin123"),  # Change in production!
                    first_name="System",
                    last_name="Administrator",
                    role=UserRole.ADMIN,
                    employee_id="ADM001",
                    is_active=True,
                    email_verified=True
                )
                session.add(admin_user)
                
                session.commit()
                logger.info("Test data seeded successfully")
                return True
                
            except Exception as e:
                logger.error(f"Failed to seed test data: {e}")
                session.rollback()
                return False


# Utility functions for easy access
def get_db_session():
    """Get a database session"""
    return DatabaseManager.get_session()


def test_database():
    """Test database connection and return status"""
    return DatabaseManager.test_connection()


def init_database():
    """Initialize the complete database"""
    return DatabaseInitializer.initialize_database()


def seed_database():
    """Seed database with test data"""
    return DatabaseInitializer.seed_test_data()

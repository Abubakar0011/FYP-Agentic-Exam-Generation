"""
Core Configuration Settings for Agentic Exam System
"""
from pathlib import Path
from typing import List, Dict, Any
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings with environment variable support"""
    
    # Application
    app_name: str = Field(default="Agentic Exam System", env="APP_NAME")
    debug: bool = Field(default=False, env="DEBUG")
    environment: str = Field(default="development", env="ENVIRONMENT")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # Database
    database_url: str = Field(
        default="sqlite:///./database/agentic_exam.db",
        env="DATABASE_URL"
    )
    
    # ChromaDB
    chroma_persist_directory: str = Field(
        default="./backend/data/chromadb",
        env="CHROMA_PERSIST_DIRECTORY"
    )
    chroma_collection_name: str = Field(
        default="question_bank",
        env="CHROMA_COLLECTION_NAME"
    )
    
    # Security
    secret_key: str = Field(
        default="dev-secret-key-change-in-production",
        env="SECRET_KEY"
    )
    algorithm: str = Field(default="HS256", env="ALGORITHM")
    access_token_expire_minutes: int = Field(
        default=30,
        env="ACCESS_TOKEN_EXPIRE_MINUTES"
    )
    refresh_token_expire_days: int = Field(
        default=7,
        env="REFRESH_TOKEN_EXPIRE_DAYS"
    )
    
    # Institution Configuration (Generic - Configurable)
    institution_name: str = Field(
        default="Your University Name",
        env="INSTITUTION_NAME"
    )
    institution_code: str = Field(default="UNIV", env="INSTITUTION_CODE")
    institution_address: str = Field(
        default="Your University Address",
        env="INSTITUTION_ADDRESS"
    )
    institution_website: str = Field(
        default="https://www.youruniversity.edu",
        env="INSTITUTION_WEBSITE"
    )
    
    # Multi-Institution Support
    multi_institution_mode: bool = Field(
        default=True,
        env="MULTI_INSTITUTION_MODE"
    )
    
    # CS Domain Optimization (110% performance for CS, AI, DS, SE, CyberSec)
    cs_domain_optimization: bool = Field(
        default=True,
        env="CS_DOMAIN_OPTIMIZATION"
    )
    enable_cs_optimization: bool = Field(
        default=True,
        env="ENABLE_CS_OPTIMIZATION"
    )
    
    # Priority Departments (Configurable - CS domains auto-optimized)
    priority_departments: list = Field(
        default=[
            "Computer Science",
            "Artificial Intelligence", 
            "Data Science",
            "Software Engineering",
            "Cyber Security",
            "Mathematics",
            "Physics",
            "Chemistry"
        ],
        env="PRIORITY_DEPARTMENTS"
    )
    
    # Subject Configuration (Generic with CS Domain Optimization)
    default_subject_priority: dict = Field(
        default={
            # CS Domains (110% Performance Optimization)
            "Computer Science": {
                "code": "CS", "priority": 1, "active": True, "cs_domain": True
            },
            "Artificial Intelligence": {
                "code": "AI", "priority": 1, "active": True, "cs_domain": True
            },
            "Data Science": {
                "code": "DS", "priority": 1, "active": True, "cs_domain": True
            },
            "Software Engineering": {
                "code": "SE", "priority": 1, "active": True, "cs_domain": True
            },
            "Cyber Security": {
                "code": "CYS", "priority": 1, "active": True, "cs_domain": True
            },
            # Other Subjects (100% Performance)
            "Mathematics": {
                "code": "MATH", "priority": 2, "active": True, "cs_domain": False
            },
            "Physics": {
                "code": "PHY", "priority": 2, "active": True, "cs_domain": False
            },
            "Chemistry": {
                "code": "CHEM", "priority": 2, "active": True, "cs_domain": False
            },
            "Engineering": {
                "code": "ENG", "priority": 2, "active": True, "cs_domain": False
            }
        }
    )
    
    # Dynamic Priority Subjects (derived from priority departments)
    @property
    def priority_subjects(self) -> List[str]:
        """Get priority subjects from priority departments"""
        return [dept for dept in self.priority_departments
                if self.default_subject_priority.get(dept, {}).get("active", False)]
    
    # File Upload
    max_file_size: int = Field(default=10485760, env="MAX_FILE_SIZE")  # 10MB
    upload_directory: str = Field(
        default="./backend/data/uploads",
        env="UPLOAD_DIRECTORY"
    )
    
    # Exam Settings
    default_exam_duration: int = Field(
        default=120,
        env="DEFAULT_EXAM_DURATION"
    )  # minutes
    max_questions_per_exam: int = Field(
        default=50,
        env="MAX_QUESTIONS_PER_EXAM"
    )
    min_questions_per_exam: int = Field(
        default=5,
        env="MIN_QUESTIONS_PER_EXAM"
    )
    
    # AI API Keys
    openai_api_key: str = Field(default="", env="OPENAI_API_KEY")
    groq_api_key: str = Field(default="", env="GROQ_API_KEY")
    langchain_api_key: str = Field(default="", env="LANGCHAIN_API_KEY")
    hugging_face_token: str = Field(default="", env="HUGGING_FACE_TOKEN")
    
    # External Services
    redis_url: str = Field(default="redis://localhost:6379", env="REDIS_URL")
    chroma_db_url: str = Field(default="http://localhost:8000", env="CHROMA_DB_URL")
    
    # Additional Exam Settings
    max_questions: int = Field(default=50, env="MAX_QUESTIONS")
    
    # Paths
    @property
    def project_root(self) -> Path:
        """Get project root directory"""
        return Path(__file__).parent.parent.parent
    
    @property
    def backend_root(self) -> Path:
        """Get backend root directory"""
        return self.project_root / "backend"
    
    @property
    def database_root(self) -> Path:
        """Get database root directory"""
        return self.project_root / "database"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get application settings"""
    return settings

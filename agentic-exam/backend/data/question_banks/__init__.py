"""
Subject-Specific Question Banks for Agentic Exam System

This module provides access to curated question banks for different subjects.

OPTIMIZED FOR CS DOMAINS (110% Performance):
- Computer Science (Priority 1)
- Artificial Intelligence (Priority 2)
- Data Science (Priority 3)
- Software Engineering (Priority 4)
- Cyber Security (Priority 5)

ADDITIONAL SUBJECTS:
- Mathematics (Priority 6)

The system is designed to be institution-agnostic and fully generic,
with special optimizations for CS, AI, DS, SE, and Cyber Security domains.
"""

# Import all subject banks
from .computer_science import (
    COMPUTER_SCIENCE_BANK,
    get_cs_questions_by_topic,
    get_all_cs_topics,
    create_cs_question
)
from .artificial_intelligence import AI_BANK, create_ai_question
from .data_science import DATA_SCIENCE_BANK, create_ds_question
from .software_engineering import SOFTWARE_ENGINEERING_BANK, create_se_question
from .cyber_security import CYBER_SECURITY_BANK, create_cyber_question
from .mathematics import MATHEMATICS_BANK, create_math_question


class GenericSubjectManager:
    """Generic subject manager that adapts to different institutions"""
    
    def __init__(self):
        from ...core.settings import get_settings
        settings = get_settings()
        
        self.cs_optimized_subjects = [
            "Computer Science",
            "Artificial Intelligence", 
            "Data Science",
            "Software Engineering",
            "Cyber Security"
        ]
        self.all_subjects = self.cs_optimized_subjects + ["Mathematics"]
        self.priority_subjects = settings.priority_subjects
    
    def get_priority_subjects(self, institution_code: str = None):
        """Get priority subjects based on settings (institution-agnostic)"""
        return self.priority_subjects
    
    def is_priority_subject(self, subject: str, institution_code: str = None):
        """Check if subject is priority based on settings"""
        return subject in self.priority_subjects
    
    def is_cs_optimized(self, subject: str):
        """Check if subject gets CS domain optimization (110% performance)"""
        return subject in self.cs_optimized_subjects


# Subject configuration (Generic, CS-optimized)
from ...core.settings import get_settings
_settings = get_settings()
SUBJECT_PRIORITY = _settings.priority_subjects[0] if _settings.priority_subjects else "Computer Science"

# Available subjects with priority ordering (CS-optimized)
AVAILABLE_SUBJECTS = [
    "Computer Science",
    "Artificial Intelligence",
    "Data Science", 
    "Software Engineering",
    "Cyber Security",
    "Mathematics"
]

# Subject bank mapping
SUBJECT_BANKS = {
    "Computer Science": COMPUTER_SCIENCE_BANK,
    "Artificial Intelligence": AI_BANK,
    "Data Science": DATA_SCIENCE_BANK,
    "Software Engineering": SOFTWARE_ENGINEERING_BANK, 
    "Cyber Security": CYBER_SECURITY_BANK,
    "Mathematics": MATHEMATICS_BANK
}

# Subject creators mapping
SUBJECT_CREATORS = {
    "Computer Science": create_cs_question,
    "Artificial Intelligence": create_ai_question,
    "Data Science": create_ds_question,
    "Software Engineering": create_se_question,
    "Cyber Security": create_cyber_question,
    "Mathematics": create_math_question
}


def get_subject_priority():
    """Get the priority subject (CS)"""
    return SUBJECT_PRIORITY


# Global subject manager
subject_manager = GenericSubjectManager()


def get_subject_priority():
    """Get the priority subject (CS)"""
    return SUBJECT_PRIORITY


def get_available_subjects():
    """Get list of all available subjects"""
    return AVAILABLE_SUBJECTS


def get_subject_bank(subject: str):
    """Get question bank for a specific subject"""
    return SUBJECT_BANKS.get(subject, {})


def get_subject_creator(subject: str):
    """Get question creator function for a specific subject"""
    return SUBJECT_CREATORS.get(subject, create_cs_question)


def get_all_subjects_info():
    """Get comprehensive info about all subjects"""
    manager = GenericSubjectManager()
    return [
        {
            "name": subject,
            "priority": get_subject_priority_level(subject),
            "questions_count": len(SUBJECT_BANKS.get(subject, {})),
            "is_cs_optimized": manager.is_cs_optimized(subject)
        }
        for subject in AVAILABLE_SUBJECTS
    ]


def get_subject_priority_level(subject: str):
    """Get priority level for subject (1=highest for CS domains)"""
    priority_map = {
        "Computer Science": 1,
        "Artificial Intelligence": 2,
        "Data Science": 3,
        "Software Engineering": 4,
        "Cyber Security": 5,
        "Mathematics": 6
    }
    return priority_map.get(subject, 99)


def is_cs_optimized_subject(subject: str):
    """Check if subject gets CS domain optimization (110% performance)"""
    cs_subjects = [
        "Computer Science", "Artificial Intelligence", "Data Science",
        "Software Engineering", "Cyber Security"
    ]
    return subject in cs_subjects


# Legacy support functions
def get_question_bank(subject: str):
    """Legacy support for get_question_bank"""
    return get_subject_bank(subject)


def get_all_subjects():
    """Legacy support for get_all_subjects"""
    return AVAILABLE_SUBJECTS


# Export everything - Clean version without duplicates
__all__ = [
    'SUBJECT_PRIORITY',
    'AVAILABLE_SUBJECTS',
    'SUBJECT_BANKS',
    'SUBJECT_CREATORS',
    'subject_manager',
    'get_subject_priority',
    'get_available_subjects',
    'get_subject_bank',
    'get_subject_creator',
    'get_all_subjects_info',
    'get_subject_priority_level',
    'is_cs_optimized_subject',
    'COMPUTER_SCIENCE_BANK',
    'AI_BANK',
    'DATA_SCIENCE_BANK',
    'SOFTWARE_ENGINEERING_BANK',
    'CYBER_SECURITY_BANK',
    'MATHEMATICS_BANK',
    'get_cs_questions_by_topic',
    'get_all_cs_topics',
    'create_cs_question',
    'create_ai_question',
    'create_ds_question',
    'create_se_question',
    'create_cyber_question',
    'create_math_question',
    # Legacy support
    'get_question_bank',
    'get_all_subjects'
]

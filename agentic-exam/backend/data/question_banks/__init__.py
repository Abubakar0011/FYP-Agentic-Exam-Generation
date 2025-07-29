"""
Subject-Specific Question Banks for Agentic Exam System

This module provides access to curated question banks for different subjects:
- Computer Science (priority subject)
- Artificial Intelligence  
- Data Science
- Software Engineering
- Cyber Security
- Mathematics

CS is maintained as the parent priority subject with the most comprehensive
question coverage.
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

# Subject configuration
SUBJECT_PRIORITY = "Computer Science"
AVAILABLE_SUBJECTS = [
    "Computer Science",  # Priority subject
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


def get_available_subjects():
    """Get list of all available subjects"""
    return AVAILABLE_SUBJECTS.copy()


def get_subject_bank(subject: str):
    """Get question bank for a specific subject"""
    return SUBJECT_BANKS.get(subject)


def get_subject_creator(subject: str):
    """Get question creator function for a specific subject"""
    return SUBJECT_CREATORS.get(subject)


def get_all_subjects_info():
    """Get comprehensive info about all subjects"""
    return {
        "priority_subject": SUBJECT_PRIORITY,
        "available_subjects": AVAILABLE_SUBJECTS,
        "subject_banks": {
            subject: len(bank) for subject, bank in SUBJECT_BANKS.items()
        }
    }


# Legacy support functions
def get_question_bank(subject):
    """Get question bank for specific subject (legacy support)"""
    return SUBJECT_BANKS.get(subject.lower().replace(" ", "_"), None)


def get_all_subjects():
    """Get list of all supported subjects (legacy support)"""
    return list(SUBJECT_BANKS.keys())


# Export key functions and constants
__all__ = [
    'SUBJECT_PRIORITY',
    'AVAILABLE_SUBJECTS', 
    'SUBJECT_BANKS',
    'SUBJECT_CREATORS',
    'get_subject_priority',
    'get_available_subjects',
    'get_subject_bank',
    'get_subject_creator',
    'get_all_subjects_info',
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

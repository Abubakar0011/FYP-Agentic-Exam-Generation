"""
Institution Configuration Manager
Provides generic configuration for different institutions with CS domain optimization.
This module is deprecated - use settings.py for new configurations.
"""
from typing import Dict, List, Any
from dataclasses import dataclass
from .settings import settings


@dataclass
class InstitutionConfig:
    """Institution-specific configuration"""
    name: str
    code: str
    address: str
    website: str
    departments: List[str]
    exam_format: str
    header_style: str
    branding: Dict[str, Any]


class InstitutionManager:
    """Manages institution-specific configurations"""
    
    def __init__(self):
        self.configs = self._load_institution_configs()
        self.current_institution = settings.institution_code
    
    def _load_institution_configs(self) -> Dict[str, InstitutionConfig]:
        """Load predefined institution configurations"""
        return {
            "UOP": InstitutionConfig(
                name="University of Peshawar",
                code="UOP",
                address="Peshawar, Khyber Pakhtunkhwa, Pakistan",
                website="https://www.uop.edu.pk",
                departments=settings.priority_departments,
                exam_format="uop_standard",
                header_style="uop_formal",
                branding={
                    "logo_url": "/assets/uop-logo.png",
                    "colors": {
                        "primary": "#1e40af",
                        "secondary": "#059669"
                    },
                    "motto": "Excellence in Education"
                }
            ),
            "GENERIC": InstitutionConfig(
                name="Generic University",
                code="GEN",
                address="Generic Location",
                website="https://example.edu",
                departments=["Computer Science", "Engineering"],
                exam_format="standard",
                header_style="generic",
                branding={
                    "logo_url": "/assets/generic-logo.png",
                    "colors": {
                        "primary": "#374151",
                        "secondary": "#6b7280"
                    },
                    "motto": "Knowledge and Innovation"
                }
            )
        }
    
    def get_current_config(self) -> InstitutionConfig:
        """Get current institution configuration"""
        return self.configs.get(
            self.current_institution, 
            self.configs["GENERIC"]
        )
    
    def get_departments(self) -> List[str]:
        """Get departments for current institution"""
        return self.get_current_config().departments
    
    def get_subject_priorities(self) -> Dict[str, Dict]:
        """Get subject priorities for current institution"""
        if self.current_institution == "UOP":
            return settings.default_subject_priority
        else:
            # Generic priorities for other institutions
            return {
                "Computer Science": {"code": "CS", "priority": 1, "active": True},
                "Mathematics": {"code": "MATH", "priority": 2, "active": True},
                "Engineering": {"code": "ENG", "priority": 3, "active": True}
            }
    
    def is_priority_subject(self, subject: str) -> bool:
        """Check if subject is in priority list"""
        priorities = self.get_subject_priorities()
        return subject in priorities
    
    def get_exam_template_params(self) -> Dict[str, Any]:
        """Get exam template parameters for current institution"""
        config = self.get_current_config()
        return {
            "institution": config.name,
            "institution_code": config.code,
            "address": config.address,
            "website": config.website,
            "logo_url": config.branding.get("logo_url"),
            "colors": config.branding.get("colors"),
            "header_style": config.header_style
        }
    
    def add_custom_institution(self, code: str, config: InstitutionConfig):
        """Add a custom institution configuration"""
        self.configs[code] = config
    
    def switch_institution(self, institution_code: str):
        """Switch to a different institution"""
        if institution_code in self.configs:
            self.current_institution = institution_code
            return True
        return False


# Global institution manager instance
institution_manager = InstitutionManager()


def get_institution_manager() -> InstitutionManager:
    """Get the global institution manager"""
    return institution_manager


def get_current_institution_config() -> InstitutionConfig:
    """Get current institution configuration"""
    return institution_manager.get_current_config()


# UOP-optimized helper functions
def is_uop_mode() -> bool:
    """Check if running in UOP mode"""
    return institution_manager.current_institution == "UOP"


def get_priority_subjects() -> List[str]:
    """Get priority subjects (UOP: CS, AI, DS, SE, CYS)"""
    if is_uop_mode():
        return list(settings.default_subject_priority.keys())
    else:
        return list(institution_manager.get_subject_priorities().keys())


def get_department_focus() -> str:
    """Get the primary department focus"""
    if is_uop_mode():
        return "Computer Science"  # UOP CS focus
    else:
        departments = institution_manager.get_departments()
        return departments[0] if departments else "General Studies"

"""
Agentic Exam System - Backend
============================

This is the main backend module for the Agentic Exam Generation and Management System.

Structure:
- core/: Core workflow and state management
- agents/: AI agents for exam generation
- data/: Question banks and data management
- api/: FastAPI endpoints (to be created)
- database/: Database models and utilities (to be created)

Main Components:
1. Enhanced Workflow Manager - orchestrates exam generation
2. AI Agents - planning, generation, retrieval, balancing, composition
3. Question Banks - subject-specific question storage
4. University Composer - professional exam formatting
"""

from backend.enhanced_workflow import EnhancedWorkflowManager
from backend.core.workflow import WorkflowManager
from backend.university_composer import UniversityExamComposer

__all__ = [
    'EnhancedWorkflowManager',    # Simple workflow manager
    'WorkflowManager',            # LangGraph workflow manager
    'UniversityExamComposer'
]

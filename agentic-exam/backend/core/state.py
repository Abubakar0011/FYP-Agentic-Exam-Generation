from pydantic import BaseModel, Field, field_validator
from pydantic import validator
from typing import Any, List, Literal, Dict, Optional, Annotated
from enum import Enum
import uuid
from langgraph.graph import add_messages


class QuestionType(str, Enum):
    MULTIPLE_CHOICE = "Multiple Choice"
    SHORT_ANSWER = "Short Answer"
    LONG_ANSWER = "Long Answer"
    NUMERICAL = "Numerical"
    DIAGRAMMATIC = "Diagrammatic"
    TRUE_FALSE = "True/False"
    
    # Add this to handle variations
    @classmethod
    def normalize(cls, value: str) -> "QuestionType":
        value = value.lower().strip()
        mappings = {
            "mcq": cls.MULTIPLE_CHOICE,
            "multiple choice": cls.MULTIPLE_CHOICE,
            "numerical": cls.NUMERICAL,
            "diagram": cls.DIAGRAMMATIC,
            "true false": cls.TRUE_FALSE,
            "true/false": cls.TRUE_FALSE
        }
        return mappings.get(value, cls.SHORT_ANSWER)  # Default to Short Answer


class Difficulty(str, Enum):
    EASY = "Easy"
    MEDIUM = "Medium"
    HARD = "Hard"


class ExamSpec(BaseModel):
    subject: str = Field(..., min_length=3)
    topics: List[str] = Field(..., min_length=1)
    question_types: List[QuestionType] = Field(default=[QuestionType.MULTIPLE_CHOICE])
    difficulty_distribution: Dict[Difficulty, float] = Field(
        default={Difficulty.EASY: 0.3, Difficulty.MEDIUM: 0.5}
    )
    total_questions: int = Field(20, ge=1, le=50)

    @field_validator('question_types', mode='before')
    @classmethod
    def normalize_question_types(cls, v):
        if isinstance(v, str):
            v = [v]
        return [QuestionType.normalize(qt) for qt in v]

# class ExamSpec(BaseModel):
#     subject: str = Field(..., min_length=3)
#     topics: List[str] = Field(..., min_length=1)  # Updated
#     question_types: List[QuestionType] = Field(default=[QuestionType.MULTIPLE_CHOICE])
#     difficulty_distribution: Dict[Difficulty, float] = Field(
#         default={Difficulty.EASY: 0.3, Difficulty.MEDIUM: 0.5}
#     )
#     total_questions: int = Field(20, ge=5, le=50)

#     @validator('question_types', pre=True)
#     def normalize_question_types(cls, v):
#         if isinstance(v, str):
#             v = [v]
#         return [QuestionType.normalize(qt) for qt in v]


class Question(BaseModel):
    id: str = Field(default_factory=lambda: f"q_{uuid.uuid4().hex[:6]}")
    text: str
    type: QuestionType
    difficulty: Difficulty
    answer: str
    marks: int = Field(default=5, ge=1, le=50)  # Added marks field
    options: Optional[List[str]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

    @field_validator('options')  # Updated validator decorator
    @classmethod
    def validate_mcq_options(cls, v: Optional[List[str]], values) -> Optional[List[str]]:
        if values.data.get('type') == QuestionType.MULTIPLE_CHOICE and not v:
            raise ValueError("MCQs require options")
        return v


class AgentState(BaseModel):
    # Core exam generation
    exam_spec: Optional[ExamSpec] = None
    generated_questions: List[Question] = []
    retrieved_questions: List[Question] = []
    balanced_questions: List[Question] = []
    composed_exam: Optional[Dict] = None
    
    # Assessment and feedback
    student_answers: Dict[str, str] = {}
    grading_results: Dict[str, float] = {}
    feedback: Dict[str, str] = {}
    
    # Enhanced workflow state tracking
    stage: Optional[str] = None
    generation_complete: bool = False
    retrieval_complete: bool = False
    balance_complete: bool = False
    composition_complete: bool = False
    grading_complete: bool = False
    workflow_complete: bool = False
    
    # Input parameters for customization
    subject: Optional[str] = None
    topics: Optional[List[str]] = None
    difficulty: Optional[Difficulty] = None
    
    # Exam metadata for professional output
    institution: Optional[str] = None
    department: Optional[str] = None
    course_code: Optional[str] = None
    exam_type: Optional[str] = None
    duration: Optional[int] = None  # minutes
    instructions: Optional[List[str]] = None
    
    # Memory and context
    conversation_history: Optional[List[Dict[str, str]]] = None
    learning_context: Optional[str] = None
    
    # Error handling and recovery
    last_error: Optional[str] = None
    retry_count: int = 0
    
    # Performance metrics
    execution_time: Optional[float] = None
    checkpoint_count: int = 0

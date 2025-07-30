"""Mathematics Question Bank"""
from backend.core.state import Question, QuestionType, Difficulty
import uuid

MATHEMATICS_BANK = {
    "calculus": {
        "mcq": [
            {
                "text": "What is the derivative of x^2?",
                "options": ["2x", "x", "2", "x^2"],
                "answer": "2x",
                "difficulty": Difficulty.EASY,
                "quality_score": 8
            }
        ],
        "subjective": [
            {
                "text": "Explain the fundamental theorem of calculus.",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 9,
                "marks": 10
            }
        ]
    }
}

def create_math_question(topic, question_data, q_type):
    return Question(
        id=f"math_{uuid.uuid4().hex[:6]}",
        text=question_data["text"],
        type=q_type,
        difficulty=question_data["difficulty"],
        answer=question_data.get("answer", ""),
        marks=question_data.get("marks", 2 if q_type == QuestionType.MULTIPLE_CHOICE else 10),
        options=question_data.get("options"),
        metadata={
            'part': 'A' if q_type == QuestionType.MULTIPLE_CHOICE else 'B',
            'topic': topic,
            'subject': 'mathematics',
            'quality_score': question_data.get("quality_score", 8)
        }
    )

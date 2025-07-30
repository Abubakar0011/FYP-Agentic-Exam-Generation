"""Software Engineering Question Bank"""
from backend.core.state import Question, QuestionType, Difficulty
import uuid

SOFTWARE_ENGINEERING_BANK = {
    "sdlc": {
        "mcq": [
            {
                "text": "Which SDLC model allows for iterative development?",
                "options": ["Waterfall", "Agile", "V-Model", "Spiral"],
                "answer": "Agile",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 8
            }
        ],
        "subjective": [
            {
                "text": "Compare Agile and Waterfall methodologies in software development.",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 9,
                "marks": 10
            }
        ]
    }
}

def create_se_question(topic, question_data, q_type):
    return Question(
        id=f"se_{uuid.uuid4().hex[:6]}",
        text=question_data["text"],
        type=q_type,
        difficulty=question_data["difficulty"],
        answer=question_data.get("answer", ""),
        marks=question_data.get("marks", 2 if q_type == QuestionType.MULTIPLE_CHOICE else 10),
        options=question_data.get("options"),
        metadata={
            'part': 'A' if q_type == QuestionType.MULTIPLE_CHOICE else 'B',
            'topic': topic,
            'subject': 'software_engineering',
            'quality_score': question_data.get("quality_score", 8)
        }
    )

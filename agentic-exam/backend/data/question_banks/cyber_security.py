"""Cyber Security Question Bank"""
from backend.core.state import Question, QuestionType, Difficulty
import uuid

CYBER_SECURITY_BANK = {
    "network_security": {
        "mcq": [
            {
                "text": "What is a firewall used for?",
                "options": ["Data encryption", "Network traffic filtering", 
                           "Password management", "File compression"],
                "answer": "Network traffic filtering",
                "difficulty": Difficulty.EASY,
                "quality_score": 8
            }
        ],
        "subjective": [
            {
                "text": "Explain different types of cyber attacks and prevention methods.",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 9,
                "marks": 10
            }
        ]
    }
}

def create_cyber_question(topic, question_data, q_type):
    return Question(
        id=f"cyber_{uuid.uuid4().hex[:6]}",
        text=question_data["text"],
        type=q_type,
        difficulty=question_data["difficulty"],
        answer=question_data.get("answer", ""),
        marks=question_data.get("marks", 2 if q_type == QuestionType.MULTIPLE_CHOICE else 10),
        options=question_data.get("options"),
        metadata={
            'part': 'A' if q_type == QuestionType.MULTIPLE_CHOICE else 'B',
            'topic': topic,
            'subject': 'cyber_security',
            'quality_score': question_data.get("quality_score", 8)
        }
    )

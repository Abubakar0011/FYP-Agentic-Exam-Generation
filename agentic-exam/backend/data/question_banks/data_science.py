"""Data Science Question Bank"""
from backend.core.state import Question, QuestionType, Difficulty
import uuid

DATA_SCIENCE_BANK = {
    "statistics": {
        "mcq": [
            {
                "text": "What is the difference between population and sample?",
                "options": ["No difference", "Population is subset of sample", 
                           "Sample is subset of population", "Both are same size"],
                "answer": "Sample is subset of population",
                "difficulty": Difficulty.EASY,
                "quality_score": 8
            }
        ],
        "subjective": [
            {
                "text": "Explain hypothesis testing and its importance in data science.",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 9,
                "marks": 10
            }
        ]
    }
}

def create_ds_question(topic, question_data, q_type):
    return Question(
        id=f"ds_{uuid.uuid4().hex[:6]}",
        text=question_data["text"],
        type=q_type,
        difficulty=question_data["difficulty"], 
        answer=question_data.get("answer", ""),
        marks=question_data.get("marks", 2 if q_type == QuestionType.MULTIPLE_CHOICE else 10),
        options=question_data.get("options"),
        metadata={
            'part': 'A' if q_type == QuestionType.MULTIPLE_CHOICE else 'B',
            'topic': topic,
            'subject': 'data_science',
            'quality_score': question_data.get("quality_score", 8)
        }
    )

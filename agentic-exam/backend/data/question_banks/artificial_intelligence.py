"""
Artificial Intelligence Question Bank
Comprehensive AI questions covering machine learning, neural networks, and AI algorithms
"""

from backend.core.state import Question, QuestionType, Difficulty
import uuid

AI_BANK = {
    "machine_learning": {
        "mcq": [
            {
                "text": "Which algorithm is used for classification problems?",
                "options": ["Linear Regression", "Decision Tree", "K-means", "PCA"],
                "answer": "Decision Tree",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 8
            },
            {
                "text": "What is overfitting in machine learning?",
                "options": ["Model performs well on training data but poorly on test data", 
                           "Model performs poorly on all data", 
                           "Model is too simple", 
                           "Model trains too slowly"],
                "answer": "Model performs well on training data but poorly on test data",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 9
            }
        ],
        "subjective": [
            {
                "text": "Explain supervised vs unsupervised learning with examples.",
                "difficulty": Difficulty.MEDIUM,
                "quality_score": 9,
                "marks": 10
            }
        ]
    },
    "neural_networks": {
        "mcq": [
            {
                "text": "What is a neuron in artificial neural networks?",
                "options": ["A processing unit", "A data point", "An algorithm", "A layer"],
                "answer": "A processing unit",
                "difficulty": Difficulty.EASY,
                "quality_score": 8
            }
        ],
        "subjective": [
            {
                "text": "Describe the backpropagation algorithm in neural networks.",
                "difficulty": Difficulty.HARD,
                "quality_score": 9,
                "marks": 10
            }
        ]
    }
}

def create_ai_question(topic, question_data, q_type):
    """Create an AI Question object"""
    return Question(
        id=f"ai_{uuid.uuid4().hex[:6]}",
        text=question_data["text"],
        type=q_type,
        difficulty=question_data["difficulty"],
        answer=question_data.get("answer", ""),
        marks=question_data.get("marks", 2 if q_type == QuestionType.MULTIPLE_CHOICE else 10),
        options=question_data.get("options"),
        metadata={
            'part': 'A' if q_type == QuestionType.MULTIPLE_CHOICE else 'B',
            'topic': topic,
            'subject': 'artificial_intelligence',
            'quality_score': question_data.get("quality_score", 8)
        }
    )

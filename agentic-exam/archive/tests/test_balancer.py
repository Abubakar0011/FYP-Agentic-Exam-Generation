import pytest
from agents.balancer import Balancer
from core.state import ExamSpec, Question, QuestionType, Difficulty


@pytest.fixture
def balancer():
    return Balancer()


@pytest.fixture
def mock_questions():
    # Generated questions (no metadata needed)
    generated = [
        Question(
            text=f"Generated Q{i}",
            type=QuestionType.MULTIPLE_CHOICE,
            difficulty=Difficulty.MEDIUM,
            answer="A",
            options=["A", "B", "C", "D"]
        ) for i in range(10)
    ]
    
    # Retrieved questions with metadata
    retrieved = [
        Question(
            text=f"Retrieved Q{i}",
            type=QuestionType.SHORT_ANSWER,
            difficulty=Difficulty.EASY,
            answer="Ans",
            metadata={"similarity_score": 0.8 if i < 5 else 0.6}  # First 5 high quality
        ) for i in range(10)
    ]
    
    return generated + retrieved


def test_balancer_prioritizes_high_quality_retrieved(balancer, mock_questions):
    spec = ExamSpec(
        subject="Physics",
        topics=["Optics"],
        question_types=[QuestionType.MULTIPLE_CHOICE, QuestionType.SHORT_ANSWER],
        difficulty_distribution={
            Difficulty.EASY: 0.3,
            Difficulty.MEDIUM: 0.7
        },
        total_questions=8
    )
    
    generated = [q for q in mock_questions if "Generated" in q.text]
    retrieved = [q for q in mock_questions if "Retrieved" in q.text]
    
    balanced = balancer.balance(spec, generated, retrieved)
    
    # Verify counts (70% new questions -> ~5-6 generated, 2-3 retrieved)
    generated_count = len([q for q in balanced if "Generated" in q.text])
    retrieved_count = len([q for q in balanced if "Retrieved" in q.text])
    
    assert 5 <= generated_count <= 6
    assert 2 <= retrieved_count <= 3
    assert len(balanced) == spec.total_questions
    
    # Verify only high-quality retrieved questions are included
    retrieved_in_balanced = [q for q in balanced if "Retrieved" in q.text]
    assert all(q.metadata.get("similarity_score", 0) >= 0.7 for q in retrieved_in_balanced)


def test_balancer_falls_back_to_generated_when_needed(balancer, mock_questions):
    spec = ExamSpec(
        subject="Physics",
        topics=["Optics"],
        question_types=[QuestionType.MULTIPLE_CHOICE],
        difficulty_distribution={Difficulty.MEDIUM: 1.0},
        total_questions=15
    )
    
    # Only provide 3 high-quality retrieved questions
    retrieved = [q for q in mock_questions
               if "Retrieved" in q.text and q.metadata.get("similarity_score", 0) >= 0.7][:3]
    
    # Get generated questions (only 10 available in mock data)
    generated = [q for q in mock_questions if "Generated" in q.text]
    
    balanced = balancer.balance(spec, generated, retrieved)
    
    # Should use all available high-quality retrieved first
    assert len([q for q in balanced if "Retrieved" in q.text]) == 3
    
    # Should use all available generated questions (10)
    assert len([q for q in balanced if "Generated" in q.text]) == 10
    
    # Total should be 13 (10 generated + 3 retrieved)
    assert len(balanced) == 13



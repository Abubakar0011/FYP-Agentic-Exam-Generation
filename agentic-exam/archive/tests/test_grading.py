import pytest
from unittest.mock import patch, MagicMock
from agents.grading import GradingAgent
from core.state import Question
import os


@pytest.fixture
def grading_agent():
    return GradingAgent()


@pytest.fixture
def mock_grading_agent():
    agent = GradingAgent()
    mock_llm = MagicMock()
    mock_response = MagicMock()
    mock_response.content = "1.0"
    mock_llm.invoke.return_value = mock_response
    agent.llm = mock_llm
    return agent


def test_grading_accuracy(mock_grading_agent):
    question = Question(
        id="q1",
        text="What is the capital of France?",
        type="Short Answer",
        difficulty="Easy",
        answer="Paris"
    )
    assert mock_grading_agent._grade_single(question, "Paris") == 1.0


# Add this new test
def test_grading_accuracy_with_patch():
    with patch('agents.grading.ChatGroq') as mock_chat:
        mock_instance = mock_chat.return_value
        mock_response = MagicMock()
        mock_response.content = "1.0"
        mock_instance.invoke.return_value = mock_response
        
        agent = GradingAgent()
        question = Question(
            id="q1",
            text="What is the capital of France?",
            type="Short Answer",  # Required field
            difficulty="Easy",    # Required field
            answer="Paris"
        )
        assert agent._grade_single(question, "Paris") == 1.0


# Mark this as skipped if no API key
@pytest.mark.skipif(
    not os.getenv("GROQ_API_KEY"),
    reason="GROQ_API_KEY not available"
)
def test_real_grading(grading_agent):
    """Only runs if GROQ_API_KEY is set"""
    question = Question(
        id="q1",
        text="What is the capital of France?",
        type="Short Answer",
        difficulty="Easy",
        answer="Paris"
    )
    score = grading_agent._grade_single(question, "Paris")
    assert 0.9 <= score <= 1.0
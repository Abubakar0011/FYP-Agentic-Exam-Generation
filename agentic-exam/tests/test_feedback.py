import pytest
from agents.feedback import FeedbackAgent
from core.state import Question


@pytest.fixture
def feedback_agent():
    return FeedbackAgent()


def test_feedback_generation(feedback_agent):
    question = Question(
        id="q1",
        text="What is photosynthesis?",
        type="Short Answer",
        difficulty="Medium",
        answer="Process by which plants convert sunlight into energy"
    )
    
    feedback = feedback_agent._generate_single_feedback(question, 0.5)
    assert len(feedback.split()) >= 5  # Minimum feedback length
    assert "photosynthesis" in feedback.lower()








# import pytest
# from unittest.mock import patch, MagicMock
# from agents.feedback import FeedbackAgent
# from core.state import Question
# import os

# @pytest.fixture
# def mock_feedback_agent():
#     with patch('agents.feedback.ChatOpenAI') as mock_chat:
#         mock_instance = mock_chat.return_value
#         mock_response = MagicMock()
#         mock_response.content = "Focus more on the energy conversion aspect of photosynthesis."
#         mock_instance.invoke.return_value = mock_response
        
#         agent = FeedbackAgent()
#         yield agent

# def test_feedback_generation_with_mock(mock_feedback_agent):
#     question = Question(
#         id="q1",
#         text="What is photosynthesis?",
#         type="Short Answer",
#         difficulty="Medium",
#         answer="Process by which plants convert sunlight into energy"
#     )
    
#     feedback = mock_feedback_agent._generate_single_feedback(question, 0.5)
#     assert len(feedback.split()) >= 5
#     assert "photosynthesis" in feedback.lower()

# @pytest.mark.skipif(
#     not os.getenv("OPENAI_API_KEY"),
#     reason="OPENAI_API_KEY not available"
# )
# def test_feedback_generation_with_real_api():
#     agent = FeedbackAgent()
#     question = Question(
#         id="q1",
#         text="What is photosynthesis?",
#         type="Short Answer",
#         difficulty="Medium",
#         answer="Process by which plants convert sunlight into energy"
#     )
    
#     feedback = agent._generate_single_feedback(question, 0.5)
#     assert len(feedback) > 0
#     assert "photosynthesis" in feedback.lower()

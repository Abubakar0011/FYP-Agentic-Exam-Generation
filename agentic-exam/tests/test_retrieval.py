import sys
from pathlib import Path
import pytest
# Add project root to Python path
sys.path.append(str(Path(__file__).parent.parent))

from agents.retrieval import RetrievalAgent
from core.state import Question


@pytest.fixture
def retrieval_agent():
    return RetrievalAgent()


def test_add_and_retrieve_questions(retrieval_agent):
    # Setup
    questions = [
        Question(text="What is the speed of light?", type="Short Answer", difficulty="Easy", answer="3e8 m/s"),
        Question(text="Define Newton's First Law", type="Long Answer", difficulty="Medium", answer="Inertia")
    ]
    
    # Test adding
    retrieval_agent.add_questions(questions)
    
    # Test retrieval
    similar = retrieval_agent.find_similar("How fast does light travel?")
    assert len(similar) > 0
    assert "speed of light" in similar[0].text.lower()

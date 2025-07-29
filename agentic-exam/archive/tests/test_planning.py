import sys
from pathlib import Path

# Add project root to Python path
sys.path.append(str(Path(__file__).parent.parent))

from agents.planning import PlanningAgent
from core.state import ExamSpec, QuestionType


def test_planning_agent_success():
    agent = PlanningAgent()
    spec = agent.run("Physics", ["Optics"])
    
    assert spec is not None, "Agent should return ExamSpec"
    assert all(isinstance(qt, QuestionType) for qt in spec.question_types)
    assert abs(sum(spec.difficulty_distribution.values()) - 1.0) < 0.001

import sys
from pathlib import Path

# Add project root to Python path
sys.path.append(str(Path(__file__).parent.parent))


import pytest
from unittest.mock import MagicMock, patch
from core.state import AgentState, ExamSpec, Question, QuestionType, Difficulty
from core.workflow import build_workflow


def test_complete_workflow_with_mocks():
    # Setup test data
    mock_question = Question(
        id="q1",
        text="What is the capital of France?",
        type=QuestionType.SHORT_ANSWER,
        difficulty=Difficulty.EASY,
        answer="Paris"
    )
    
    # Mock all agents
    with patch('agents.planning.PlanningAgent.run') as mock_plan, \
         patch('agents.question_gen.QuestionGenerator.generate') as mock_gen, \
         patch('agents.retrieval.RetrievalAgent.find_similar') as mock_retrieve, \
         patch('agents.balancer.Balancer.balance') as mock_balance, \
         patch('agents.composer.ExamComposer.to_pdf') as mock_pdf, \
         patch('agents.composer.ExamComposer.to_json') as mock_json, \
         patch('agents.grading.GradingAgent.grade_answers') as mock_grade, \
         patch('agents.feedback.FeedbackAgent.generate_feedback') as mock_feedback:
        
        # Configure mock behaviors
        mock_plan.return_value = ExamSpec(
            subject="Geography",
            topics=["Capitals"],
            question_types=[QuestionType.SHORT_ANSWER],
            difficulty_distribution={
                Difficulty.EASY: 0.3,
                Difficulty.MEDIUM: 0.5,
                Difficulty.HARD: 0.2
            },
            total_questions=5
        )
        mock_gen.return_value = mock_question
        mock_retrieve.return_value = [mock_question]
        mock_balance.return_value = [mock_question]
        mock_pdf.return_value = Path("/tmp/exam.pdf")
        mock_json.return_value = Path("/tmp/exam.json")
        mock_grade.return_value = {"q1": 1.0}
        mock_feedback.return_value = {"q1": "Good job!"}
        
        # Execute workflow
        workflow = build_workflow()
        initial_state = AgentState(student_answers={"q1": "Paris"})
        result = workflow.invoke(initial_state)
        
        # Verify final state
        assert AgentState.model_validate(result)  # Validate dictionary can convert to AgentState
        assert result["grading_results"] == {"q1": 1.0}  # Dictionary access
        assert result["composed_exam"]["pdf"] == "/tmp/exam.pdf"
        assert result["feedback"] == {"q1": "Good job!"}
        assert len(result["balanced_questions"]) == 1  # Changed to dictionary access
        assert result["balanced_questions"][0].text == "What is the capital of France?"


# pytest tests/test_report.py -v


# from core.workflow import build_workflow

# workflow = build_workflow()
# result = workflow.invoke({
#     "exam_spec": None,
#     "generated_questions": [],
#     # ... other initial state fields
# })

# print("Final state keys:", result.keys())

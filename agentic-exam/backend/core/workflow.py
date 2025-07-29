import sys
from pathlib import Path
from typing import Annotated, List
import asyncio

# Add project root to Python path
sys.path.append(str(Path(__file__).parent.parent))

from langgraph.graph import StateGraph, END, START
from langgraph.prebuilt import ToolNode
from langchain_core.messages import BaseMessage
from backend.core.state import AgentState, Difficulty
from backend.agents.planning import PlanningAgent
from backend.agents.question_gen import QuestionGenerator
from backend.agents.retrieval import RetrievalAgent
from backend.agents.balancer import Balancer
from backend.university_composer import UniversityExamComposer
from backend.agents.grading import GradingAgent
from backend.agents.feedback import FeedbackAgent


def build_workflow(checkpoint_db_path: str = "checkpoints.db"):
    """Build enhanced workflow with checkpointing enabled"""
    
    # For now, disable checkpointing to focus on core functionality
    print("🔧 Building LangGraph workflow without checkpointing...")
    checkpointer = None
    
    workflow = StateGraph(AgentState)
    
    # Enhanced planning node with memory
    def plan_node(state: AgentState):
        """Enhanced planning with subject-specific support"""
        try:
            # Load subject-specific question banks
            from backend.data.question_banks import get_subject_priority, get_available_subjects
            
            # Get available subjects with CS as priority
            available_subjects = get_available_subjects()
            priority_subject = get_subject_priority()
            
            # Use specified subject or default to CS
            subject = state.subject or priority_subject
            if subject not in available_subjects:
                subject = priority_subject
                print(f"Subject not available, defaulting to {priority_subject}")
            
            # Use provided topics or get subject-specific defaults
            topics = state.topics or [
                "Data Structures", "Algorithms", "Object-Oriented Programming",
                "Operating Systems", "Computer Networks", "Database Systems"
            ]
            
            planning_agent = PlanningAgent()
            
            exam_spec = planning_agent.run(
                subject=subject,
                topics=topics
            )
            
            # Add subject information to exam spec
            if exam_spec:
                exam_spec["subject"] = subject
                exam_spec["available_subjects"] = available_subjects
                
            return state.model_copy(update={
                "exam_spec": exam_spec,
                "stage": "planning_complete",
                "subject": subject
            })
            
        except Exception as e:
            print(f"Planning error: {e}")
            # Fallback to basic planning
            planning_agent = PlanningAgent()
            exam_spec = planning_agent.run(
                subject=state.subject or "Computer Science",
                topics=state.topics or ["General"]
            )
            return state.model_copy(update={
                "exam_spec": exam_spec,
                "stage": "planning_complete"
            })
    
    # Parallel question generation and retrieval
    def generate_node(state: AgentState):
        """Enhanced question generation with context awareness"""
        generator = QuestionGenerator()
        
        questions = []
        # Limit to 3 topics for performance
        for topic in state.exam_spec.topics[:3]:
            # Limit to 2 types
            for q_type in state.exam_spec.question_types[:2]:
                # Get difficulty from distribution (use most common)
                difficulty = max(state.exam_spec.difficulty_distribution.keys(),
                               key=lambda k: state.exam_spec.difficulty_distribution[k])
                
                question = generator.generate(
                    topic=topic,
                    q_type=q_type,
                    difficulty=difficulty
                )
                if question:
                    questions.append(question)
        
        return state.model_copy(update={
            "generated_questions": questions,
            "generation_complete": True
        })
    
    def retrieve_node(state: AgentState):
        """Enhanced retrieval with semantic search"""
        retrieval_agent = RetrievalAgent()
        
        all_retrieved = []
        # Parallel retrieval for topics
        for topic in state.exam_spec.topics[:3]:
            questions = retrieval_agent.find_similar(
                topic,
                k=5
            )
            all_retrieved.extend(questions)
        
        return state.model_copy(update={
            "retrieved_questions": all_retrieved,
            "retrieval_complete": True
        })
    
    # Conditional routing for parallel execution
    def should_continue_to_balance(state: AgentState):
        """Check if both generation and retrieval are complete"""
        return (getattr(state, 'generation_complete', False) and
                getattr(state, 'retrieval_complete', False))
    
    def balance_node(state: AgentState):
        """Enhanced balancing with quality metrics"""
        balancer = Balancer()
        
        questions = balancer.balance(
            state.exam_spec,
            state.generated_questions or [],
            state.retrieved_questions or []
        )
        
        return state.model_copy(update={
            "balanced_questions": questions,
            "balance_complete": True
        })
    
    def compose_node(state: AgentState):
        """Enhanced composition with templates and metadata"""
        composer = UniversityExamComposer()
        
        # Enhanced metadata for university format
        exam_params = {
            "institution": getattr(state, 'institution', "University of Engineering and Technology"),
            "department": getattr(state, 'department', "Department of Computer Science"),
            "course_code": getattr(state, 'course_code', "CS-101"),
            "course_title": getattr(state, 'course_title', "Computer Science"),
            "exam_type": getattr(state, 'exam_type', "Final Term"),
            "semester": getattr(state, 'semester', "Fall 2024"),
            "duration": getattr(state, 'duration', 180),
            "total_marks": 100,
            "part_a_marks": 20,
            "part_b_marks": 80,
            "instructions": getattr(state, 'instructions', [
                "Read all questions carefully before answering.",
                "Answer all questions in Part A.",
                "Answer any EIGHT questions from Part B.",
                "All questions carry equal marks.",
                "Time allowed: 3 hours"
            ]),
            "special_instructions": {
                "part_a": "Choose the most appropriate answer for each question. Each question carries 2 marks.",
                "part_b": "Answer any EIGHT questions. All questions carry equal marks (10 marks each)."
            }
        }
        
        # Convert questions to proper format with Part A/B classification
        formatted_questions = []
        for i, question in enumerate(state.balanced_questions):
            # Copy the question and add part classification
            formatted_question = question.model_copy() if hasattr(question, 'model_copy') else question
            
            # Assign parts based on question type or index
            if hasattr(question, 'type') and 'MULTIPLE_CHOICE' in str(question.type):
                formatted_question.metadata = getattr(formatted_question, 'metadata', {})
                formatted_question.metadata['part'] = 'A'
            else:
                formatted_question.metadata = getattr(formatted_question, 'metadata', {})
                formatted_question.metadata['part'] = 'B'
            
            formatted_questions.append(formatted_question)
        
        # Generate university-style exam
        result = composer.compose_university_exam(formatted_questions, exam_params)
        
        if result['success']:
            return state.model_copy(update={
                "composed_exam": {
                    "pdf": result['pdf_path'],
                    "json": result['json_path'], 
                    "answer_key": result['answer_key_path'],
                    "questions": formatted_questions,
                    "metadata": exam_params
                },
                "composition_complete": True
            })
        else:
            # Fallback to basic composition if university composer fails
            fallback_metadata = {
                "institution": exam_params["institution"],
                "course": exam_params["course_code"],
                "exam_type": exam_params["exam_type"]
            }
            
            return state.model_copy(update={
                "composed_exam": {
                    "pdf": "fallback_exam.pdf",
                    "json": "fallback_exam.json",
                    "questions": state.balanced_questions,
                    "metadata": fallback_metadata,
                    "error": result.get('error', 'Unknown composition error')
                },
                "composition_complete": True
            })
    
    # Assessment nodes (optional path)
    def grade_node(state: AgentState):
        """Enhanced grading with detailed feedback"""
        if not state.student_answers:
            return state  # Skip if no answers to grade
        
        grading_agent = GradingAgent()
        results = grading_agent.grade_answers(
            state.balanced_questions,
            state.student_answers,
            partial_credit=True,
            detailed_feedback=True
        )
        
        return state.model_copy(update={
            "grading_results": results,
            "grading_complete": True
        })
    
    def feedback_node(state: AgentState):
        """Enhanced feedback with learning recommendations"""
        if not state.grading_results:
            return state  # Skip if no grading results
        
        feedback_agent = FeedbackAgent()
        feedback = feedback_agent.generate_feedback(
            state.balanced_questions,
            state.grading_results,
            include_recommendations=True,
            learning_path=True
        )
        
        return state.model_copy(update={
            "feedback": feedback,
            "workflow_complete": True
        })
    
    # Add all nodes
    workflow.add_node("plan", plan_node)
    workflow.add_node("generate", generate_node)
    workflow.add_node("retrieve", retrieve_node)
    workflow.add_node("balance", balance_node)
    workflow.add_node("compose", compose_node)
    workflow.add_node("grade", grade_node)
    workflow.add_node("feedback", feedback_node)
    
    # Enhanced workflow with SEQUENTIAL execution (avoiding parallel state conflicts)
    workflow.set_entry_point("plan")
    workflow.add_edge("plan", "generate")
    workflow.add_edge("generate", "retrieve")  # Sequential to avoid state conflicts
    workflow.add_edge("retrieve", "balance")
    workflow.add_edge("balance", "compose")
    
    # Optional assessment path
    workflow.add_conditional_edges(
        "compose",
        lambda state: bool(getattr(state, 'student_answers', None)),
        {
            True: "grade",
            False: END  # End if no assessment needed
        }
    )
    
    workflow.add_edge("grade", "feedback")
    workflow.add_edge("feedback", END)
    
    # Compile with checkpointing if available
    if checkpointer:
        return workflow.compile(checkpointer=checkpointer, debug=True)
    else:
        return workflow.compile(debug=True)


# Workflow execution utilities
class WorkflowManager:
    """Manages workflow execution with checkpointing and recovery"""
    
    def __init__(self, checkpoint_db_path: str = "checkpoints.db"):
        self.workflow = build_workflow(checkpoint_db_path)
        self.checkpoint_db_path = checkpoint_db_path
    
    def run_workflow(
        self,
        initial_state: AgentState,
        thread_id: str = "default"
    ):
        """Run workflow with checkpointing support"""
        config = {"configurable": {"thread_id": thread_id}}
        
        try:
            # Try with checkpointing if available
            if hasattr(self.workflow, 'checkpointer') and self.workflow.checkpointer:
                result = self.workflow.invoke(initial_state, config=config)
                print(f"✅ Workflow completed with checkpointing enabled")
            else:
                result = self.workflow.invoke(initial_state)
                print(f"✅ Workflow completed without checkpointing")
            return result
        except Exception as e:
            print(f"❌ Workflow execution failed: {e}")
            # Try to get checkpoint if available
            if hasattr(self.workflow, 'checkpointer') and self.workflow.checkpointer:
                try:
                    checkpoint = self.workflow.get_state(config)
                    print(f"📄 Retrieved checkpoint for recovery")
                    return checkpoint
                except:
                    pass
            return None
    
    def stream_workflow(
        self,
        initial_state: AgentState,
        thread_id: str = "default"
    ):
        """Stream workflow execution with real-time updates"""
        config = {"configurable": {"thread_id": thread_id}}
        
        try:
            if hasattr(self.workflow, 'checkpointer') and self.workflow.checkpointer:
                for chunk in self.workflow.stream(initial_state, config=config):
                    yield chunk
            else:
                for chunk in self.workflow.stream(initial_state):
                    yield chunk
        except Exception as e:
            print(f"❌ Workflow streaming failed: {e}")
            yield {"error": str(e)}
    
    def get_last_checkpoint(self, thread_id: str = "default"):
        """Get the last checkpoint for recovery"""
        if hasattr(self.workflow, 'checkpointer') and self.workflow.checkpointer:
            config = {"configurable": {"thread_id": thread_id}}
            try:
                return self.workflow.get_state(config)
            except Exception as e:
                print(f"⚠️ Failed to get checkpoint: {e}")
        return None
    
    def resume_from_checkpoint(
        self,
        thread_id: str = "default",
        update_state: dict = None
    ):
        """Resume workflow from last checkpoint"""
        if not hasattr(self.workflow, 'checkpointer') or not self.workflow.checkpointer:
            print("⚠️ No checkpointer available for resume")
            return None
            
        config = {"configurable": {"thread_id": thread_id}}
        
        try:
            if update_state:
                # Update state before resuming
                current_state = self.workflow.get_state(config)
                if current_state and hasattr(current_state, 'values'):
                    updated_state = current_state.values.model_copy(
                        update=update_state
                    )
                    return self.workflow.invoke(updated_state, config=config)
            else:
                # Resume from current state
                return self.workflow.invoke(None, config=config)
        except Exception as e:
            print(f"❌ Resume from checkpoint failed: {e}")
            return None


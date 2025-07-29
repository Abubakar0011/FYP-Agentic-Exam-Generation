import sys
from pathlib import Path
from typing import Annotated, List
import asyncio

# Add project root to Python path
sys.path.append(str(Path(__file__).parent.parent))

from langgraph.graph import StateGraph, END, START
from langgraph.prebuilt import ToolNode
from langchain_core.messages import BaseMessage
from core.state import AgentState, Difficulty
from agents.planning import PlanningAgent
from agents.question_gen import QuestionGenerator
from agents.retrieval import RetrievalAgent
from agents.balancer import Balancer
from agents.composer import ExamComposer
from agents.grading import GradingAgent
from agents.feedback import FeedbackAgent


def build_workflow(checkpoint_db_path: str = "checkpoints.db"):
    """Build enhanced workflow with checkpointing enabled"""
    
    # Initialize SQLite checkpointer with proper connection
    try:
        # For newer LangGraph versions, try different import approaches
        try:
            from langgraph.checkpoint.sqlite import SqliteSaver
        except ImportError:
            try:
                from langgraph_checkpoint_sqlite import SqliteSaver
            except ImportError:
                # Try async version
                from langgraph_checkpoint_sqlite.aio import AsyncSqliteSaver as SqliteSaver
        
        import sqlite3
        from pathlib import Path
        
        # Ensure the database directory exists
        db_path = Path(checkpoint_db_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Create connection and initialize checkpointer
        conn = sqlite3.connect(checkpoint_db_path, check_same_thread=False)
        checkpointer = SqliteSaver(conn)
        print(f"✅ Checkpointer initialized with: {checkpoint_db_path}")
    except Exception as e:
        print(f"⚠️ Checkpointer failed, running without persistence: {e}")
        checkpointer = None
    
    workflow = StateGraph(AgentState)
    
    # Enhanced planning node with memory
    def plan_node(state: AgentState):
        """Enhanced planning with conversation memory"""
        planning_agent = PlanningAgent()
        
        exam_spec = planning_agent.run(
            subject=state.subject or "General Knowledge",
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
        composer = ExamComposer()
        
        # Enhanced metadata
        metadata = {
            "institution": getattr(state, 'institution', "Institution Name"),
            "department": getattr(state, 'department', "Department"),
            "course_code": getattr(state, 'course_code', "COURSE-101"),
            "exam_type": getattr(state, 'exam_type', "Midterm"),
            "duration": getattr(state, 'duration', 120),
            "total_marks": (
                sum(q.marks for q in state.balanced_questions)
                if state.balanced_questions else 100
            ),
            "instructions": getattr(state, 'instructions', [
                "Read all questions carefully before answering.",
                "Answer all questions.",
                "Time allowed: 2 hours"
            ])
        }
        
        # Generate both formats
        pdf_path = composer.to_pdf(state.balanced_questions, "exam", metadata)
        json_path = composer.to_json(
            state.balanced_questions, "exam"
        )
        
        return state.model_copy(update={
            "composed_exam": {
                "pdf": str(pdf_path),
                "json": str(json_path),
                "questions": state.balanced_questions,
                "metadata": metadata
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


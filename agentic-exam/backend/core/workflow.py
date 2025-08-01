import sys
from pathlib import Path
from typing import Annotated, List, Dict, Any, Optional
import asyncio
import threading
import queue
import time
import uuid
import json
import pickle
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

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



# Enhanced LangGraph workflow with memory, checkpointing, and parallel processing
def build_workflow(checkpoint_db_path: str = None):
    
    def save_checkpoint(self, thread_id: str, state: AgentState, stage: str):
        """Save workflow checkpoint"""
        checkpoint_file = self.checkpoint_dir / f"{thread_id}_{stage}.json"
        checkpoint_data = {
            "thread_id": thread_id,
            "stage": stage,
            "timestamp": time.time(),
            "state": state.model_dump() if hasattr(state, 'model_dump') else state.__dict__
        }
        
        with open(checkpoint_file, 'w') as f:
            json.dump(checkpoint_data, f, indent=2, default=str)
        
        print(f"💾 Checkpoint saved: {stage}")
    
    def load_checkpoint(self, thread_id: str) -> Optional[Dict[str, Any]]:
        """Load latest checkpoint for thread"""
        checkpoint_files = list(self.checkpoint_dir.glob(f"{thread_id}_*.json"))
        if not checkpoint_files:
            return None
        
        # Get most recent checkpoint
        latest_file = max(checkpoint_files, key=lambda f: f.stat().st_mtime)
        
        try:
            with open(latest_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️ Failed to load checkpoint: {e}")
            return None
    
    def run_planning_stage(self, state: AgentState) -> AgentState:
        """Enhanced planning with memory and context"""
        print("🎯 Planning Stage: Analyzing requirements...")
        
        try:
            # Load subject-specific question banks
            from backend.data.question_banks import get_subject_priority, get_available_subjects
            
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
            
            exam_spec = self.planning_agent.run(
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
            exam_spec = self.planning_agent.run(
                subject=state.subject or "Computer Science",
                topics=state.topics or ["General"]
            )
            return state.model_copy(update={
                "exam_spec": exam_spec,
                "stage": "planning_complete"
            })
    
    def run_parallel_generation_retrieval(self, state: AgentState) -> AgentState:
        """Enhanced parallel generation and retrieval with threading"""
        print("⚡ Parallel Stage: Generating and retrieving questions...")
        
        # Queues for thread communication
        generation_queue = queue.Queue()
        retrieval_queue = queue.Queue()
        
        def generate_questions():
            try:
                questions = []
                # Limit to 3 topics for performance
                for topic in state.exam_spec.topics[:3]:
                    # Limit to 2 types
                    for q_type in state.exam_spec.question_types[:2]:
                        question = self.question_generator.generate(
                            topic=topic,
                            q_type=q_type,
                            difficulty=(state.difficulty or Difficulty.MEDIUM)
                        )
                        questions.append(question)
                        print(f"  ✅ Generated {q_type.value} for {topic}")
                
                generation_queue.put(("success", questions))
            except Exception as e:
                generation_queue.put(("error", str(e)))
        
        def retrieve_questions():
            try:
                all_retrieved = []
                # Parallel retrieval for topics
                for topic in state.exam_spec.topics[:3]:
                    questions = self.retrieval_agent.find_similar(topic, k=5)
                    all_retrieved.extend(questions)
                    print(f"  ✅ Retrieved {len(questions)} for {topic}")
                
                retrieval_queue.put(("success", all_retrieved))
            except Exception as e:
                retrieval_queue.put(("error", str(e)))
        
        # Start parallel threads
        gen_thread = threading.Thread(target=generate_questions)
        ret_thread = threading.Thread(target=retrieve_questions)
        
        gen_thread.start()
        ret_thread.start()
        
        # Wait for completion
        gen_thread.join()
        ret_thread.join()
        
        # Get results
        gen_status, gen_result = generation_queue.get()
        ret_status, ret_result = retrieval_queue.get()
        
        if gen_status == "error":
            raise Exception(f"Generation failed: {gen_result}")
        if ret_status == "error":
            raise Exception(f"Retrieval failed: {ret_result}")
        
        return state.model_copy(update={
            "generated_questions": gen_result,
            "retrieved_questions": ret_result,
            "generation_complete": True,
            "retrieval_complete": True,
            "stage": "parallel_complete"
        })
    
    def run_balancing_stage(self, state: AgentState) -> AgentState:
        """Enhanced balancing with quality metrics"""
        print("⚖️  Balancing Stage: Optimizing question selection...")
        
        questions = self.balancer.balance(
            state.exam_spec,
            state.generated_questions or [],
            state.retrieved_questions or []
        )
        
        return state.model_copy(update={
            "balanced_questions": questions,
            "balance_complete": True,
            "stage": "balancing_complete"
        })
    
    def run_composition_stage(self, state: AgentState) -> AgentState:
        """Enhanced composition with templates and metadata"""
        print("📄 Composition Stage: Creating professional exam...")
        
        # Enhanced metadata
        metadata = {
            "institution": getattr(state, 'institution', "University of Engineering and Technology"),
            "department": getattr(state, 'department', "Department of Computer Science"),
            "course_code": getattr(state, 'course_code', "CS-101"),
            "course_title": getattr(state, 'course_title', "Computer Science"),
            "exam_type": getattr(state, 'exam_type', "Final Term"),
            "semester": getattr(state, 'semester', "Fall 2024"),
            "duration": getattr(state, 'duration', 180),
            "total_marks": (
                sum(q.marks for q in state.balanced_questions)
                if state.balanced_questions else 100
            ),
            "instructions": getattr(state, 'instructions', [
                "Read all questions carefully before answering.",
                "Answer all questions in Part A.",
                "Answer any EIGHT questions from Part B.",
                "All questions carry equal marks.",
                "Time allowed: 3 hours"
            ])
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
        result = self.composer.compose_university_exam(formatted_questions, metadata)
        
        if result['success']:
            return state.model_copy(update={
                "composed_exam": {
                    "pdf": result['pdf_path'],
                    "json": result['json_path'], 
                    "answer_key": result['answer_key_path'],
                    "questions": formatted_questions,
                    "metadata": metadata
                },
                "composition_complete": True,
                "stage": "composition_complete"
            })
        else:
            # Fallback to basic composition
            fallback_metadata = {
                "institution": metadata["institution"],
                "course": metadata["course_code"],
                "exam_type": metadata["exam_type"]
            }
            
            return state.model_copy(update={
                "composed_exam": {
                    "pdf": "fallback_exam.pdf",
                    "json": "fallback_exam.json",
                    "questions": state.balanced_questions,
                    "metadata": fallback_metadata,
                    "error": result.get('error', 'Unknown composition error')
                },
                "composition_complete": True,
                "stage": "composition_complete"
            })
    
    def run_assessment_stage(self, state: AgentState) -> AgentState:
        """Enhanced assessment with grading and feedback"""
        print("📊 Assessment Stage: Grading and feedback...")
        
        # Skip if no answers to grade
        if not getattr(state, 'student_answers', None):
            return state.model_copy(update={
                "assessment_skipped": True,
                "workflow_complete": True,
                "stage": "workflow_complete"
            })
        
        # Grading
        grading_results = self.grading_agent.grade_answers(
            state.balanced_questions,
            state.student_answers,
            partial_credit=True,
            detailed_feedback=True
        )
        
        # Advanced feedback with recommendations
        feedback = self.feedback_agent.generate_feedback(
            state.balanced_questions,
            grading_results,
            include_recommendations=True,
            learning_path=True
        )
        
        return state.model_copy(update={
            "grading_results": grading_results,
            "feedback": feedback,
            "grading_complete": True,
            "workflow_complete": True,
            "stage": "workflow_complete"
        })
    
    def execute_workflow(
        self,
        initial_state: AgentState,
        thread_id: str = None,
        resume_from_checkpoint: bool = True
    ) -> AgentState:
        """Execute the complete enhanced workflow"""
        
        if thread_id is None:
            thread_id = f"workflow_{uuid.uuid4().hex[:8]}"
        
        print(f"🚀 Starting Enhanced Workflow (Thread: {thread_id})")
        print("=" * 60)
        
        # Try to resume from checkpoint
        if resume_from_checkpoint:
            checkpoint = self.load_checkpoint(thread_id)
            if checkpoint:
                print(f"🔄 Resuming from checkpoint at stage: {checkpoint['stage']}")
                state = AgentState(**checkpoint['state'])
            else:
                print("⚠️  No checkpoint found, starting fresh")
                state = initial_state
        else:
            state = initial_state
        
        start_time = time.time()
        
        try:
            # Stage 1: Planning
            if not getattr(state, 'stage', None) or state.stage == "initial":
                state = self.run_planning_stage(state)
                self.save_checkpoint(thread_id, state, "planning_complete")
            
            # Stage 2: Parallel Generation and Retrieval
            if state.stage == "planning_complete":
                state = self.run_parallel_generation_retrieval(state)
                self.save_checkpoint(thread_id, state, "parallel_complete")
            
            # Stage 3: Balancing
            if state.stage == "parallel_complete":
                state = self.run_balancing_stage(state)
                self.save_checkpoint(thread_id, state, "balancing_complete")
            
            # Stage 4: Composition
            if state.stage == "balancing_complete":
                state = self.run_composition_stage(state)
                self.save_checkpoint(thread_id, state, "composition_complete")
            
            # Stage 5: Assessment (optional)
            if state.stage == "composition_complete":
                state = self.run_assessment_stage(state)
                self.save_checkpoint(thread_id, state, "workflow_complete")
            
            end_time = time.time()
            execution_time = end_time - start_time
            
            # Update final state with execution metrics
            state = state.model_copy(update={
                "execution_time": execution_time,
                "checkpoint_count": len(list(self.checkpoint_dir.glob(f"{thread_id}_*.json")))
            })
            
            print(f"\n✅ Workflow completed successfully!")
            print(f"⏱️  Total execution time: {execution_time:.2f} seconds")
            print(f"💾 Checkpoints saved: {state.checkpoint_count}")
            
            return state
            
        except Exception as e:
            print(f"\n❌ Workflow execution failed: {e}")
            # Save error state
            error_state = state.model_copy(update={
                "last_error": str(e),
                "retry_count": getattr(state, 'retry_count', 0) + 1
            })
            self.save_checkpoint(thread_id, error_state, f"error_{state.stage}")
            raise
    
    def get_workflow_status(self, thread_id: str) -> Dict[str, Any]:
        """Get current workflow status"""
        checkpoint = self.load_checkpoint(thread_id)
        if checkpoint:
            return {
                "thread_id": thread_id,
                "current_stage": checkpoint.get("stage", "unknown"),
                "timestamp": checkpoint.get("timestamp", 0),
                "has_error": "error" in checkpoint.get("stage", ""),
                "state_keys": list(checkpoint.get("state", {}).keys())
            }
        return {"thread_id": thread_id, "status": "not_found"}


def build_workflow(checkpoint_db_path: str = "checkpoints.db"):
    """Build enhanced workflow with checkpointing and parallel processing"""
    
    # For now, disable checkpointing to focus on core functionality
    print("🔧 Building Enhanced LangGraph workflow...")
    checkpointer = None
    
    workflow = StateGraph(AgentState)
    
    # Enhanced planning node with memory
    def plan_node(state: AgentState):
        """Enhanced planning with subject-specific support"""
        print("🎯 Planning Stage: Analyzing requirements...")
        try:
            # Load subject-specific question banks
            from backend.data.question_banks import (
                get_subject_priority, get_available_subjects
            )
            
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
    
    # Enhanced parallel generation and retrieval node
    def parallel_node(state: AgentState):
        """Enhanced parallel generation and retrieval with threading"""
        print("⚡ Parallel Stage: Generating and retrieving questions...")
        
        # Queues for thread communication
        generation_queue = queue.Queue()
        retrieval_queue = queue.Queue()
        
        def generate_questions():
            try:
                generator = QuestionGenerator()
                questions = []
                # Limit to 3 topics for performance
                for topic in state.exam_spec.topics[:3]:
                    # Limit to 2 types
                    for q_type in state.exam_spec.question_types[:2]:
                        # Get difficulty from distribution (use most common)
                        difficulty = max(
                            state.exam_spec.difficulty_distribution.keys(),
                            key=lambda k: 
                            state.exam_spec.difficulty_distribution[k]
                        )
                        
                        question = generator.generate(
                            topic=topic,
                            q_type=q_type,
                            difficulty=difficulty
                        )
                        if question:
                            questions.append(question)
                            print(f"  ✅ Generated {q_type.value} for {topic}")
                
                generation_queue.put(("success", questions))
            except Exception as e:
                generation_queue.put(("error", str(e)))
        
        def retrieve_questions():
            try:
                retrieval_agent = RetrievalAgent()
                all_retrieved = []
                # Parallel retrieval for topics
                for topic in state.exam_spec.topics[:3]:
                    questions = retrieval_agent.find_similar(topic, k=5)
                    all_retrieved.extend(questions)
                    print(f"  ✅ Retrieved {len(questions)} for {topic}")
                
                retrieval_queue.put(("success", all_retrieved))
            except Exception as e:
                retrieval_queue.put(("error", str(e)))
        
        # Start parallel threads
        gen_thread = threading.Thread(target=generate_questions)
        ret_thread = threading.Thread(target=retrieve_questions)
        
        gen_thread.start()
        ret_thread.start()
        
        # Wait for completion
        gen_thread.join()
        ret_thread.join()
        
        # Get results
        gen_status, gen_result = generation_queue.get()
        ret_status, ret_result = retrieval_queue.get()
        
        if gen_status == "error":
            print(f"Generation failed: {gen_result}")
            gen_result = []  # Fallback to empty list
        if ret_status == "error":
            print(f"Retrieval failed: {ret_result}")
            ret_result = []  # Fallback to empty list
        
        return state.model_copy(update={
            "generated_questions": gen_result,
            "retrieved_questions": ret_result,
            "generation_complete": True,
            "retrieval_complete": True,
            "stage": "parallel_complete"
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
    workflow.add_node("parallel", parallel_node)  # Combined generation & retrieval
    workflow.add_node("balance", balance_node)
    workflow.add_node("compose", compose_node)
    workflow.add_node("grade", grade_node)
    workflow.add_node("feedback", feedback_node)
    
    # Enhanced workflow with SEQUENTIAL execution (avoiding parallel state conflicts)
    workflow.set_entry_point("plan")
    workflow.add_edge("plan", "parallel")  # Use parallel node for both gen & retrieval
    workflow.add_edge("parallel", "balance")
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
    """Enhanced workflow manager with memory, checkpointing, and parallel processing"""
    
    def __init__(self, checkpoint_db_path: str = "checkpoints.db"):
        self.workflow = build_workflow(checkpoint_db_path)
        self.checkpoint_db_path = checkpoint_db_path
        
        # Enhanced features
        self.memory = {}
        self.execution_history = []
        self.parallel_enabled = True
        
        # Initialize enhanced checkpoint directory
        self.checkpoint_dir = Path("workflow_checkpoints")
        self.checkpoint_dir.mkdir(exist_ok=True)
        
        print("🚀 Enhanced Workflow Manager initialized with LangGraph")
    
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
    
    # Enhanced methods from EnhancedWorkflowManager
    def save_enhanced_checkpoint(self, thread_id: str, state: AgentState, stage: str):
        """Save enhanced workflow checkpoint"""
        checkpoint_file = self.checkpoint_dir / f"{thread_id}_{stage}.json"
        checkpoint_data = {
            "thread_id": thread_id,
            "stage": stage,
            "timestamp": time.time(),
            "state": state.model_dump() if hasattr(state, 'model_dump') else state.__dict__
        }
        
        with open(checkpoint_file, 'w') as f:
            json.dump(checkpoint_data, f, indent=2, default=str)
        
        print(f"💾 Enhanced checkpoint saved: {stage}")
    
    def load_enhanced_checkpoint(self, thread_id: str) -> Optional[Dict[str, Any]]:
        """Load latest enhanced checkpoint for thread"""
        checkpoint_files = list(self.checkpoint_dir.glob(f"{thread_id}_*.json"))
        if not checkpoint_files:
            return None
        
        # Get latest checkpoint
        latest_file = max(checkpoint_files, key=lambda f: f.stat().st_mtime)
        
        with open(latest_file, 'r') as f:
            return json.load(f)
    
    def run_enhanced_workflow(
        self,
        exam_request: Dict[str, Any],
        thread_id: str = None,
        enable_parallel: bool = True
    ) -> Dict[str, Any]:
        """Run enhanced workflow with all advanced features"""
        if thread_id is None:
            thread_id = f"enhanced_{uuid.uuid4()}"
        
        print(f"🎯 Starting enhanced workflow: {thread_id}")
        
        # Initialize state
        initial_state = AgentState(
            exam_request=exam_request,
            plan=None,
            generated_questions=[],
            retrieved_questions=[],
            balanced_questions=[],
            exam_content=None,
            feedback_summary=None,
            errors=[],
            metadata={"workflow_type": "enhanced", "thread_id": thread_id}
        )
        
        # Save initial checkpoint
        self.save_enhanced_checkpoint(thread_id, initial_state, "initialized")
        
        # Execute with enhanced features
        config = {"configurable": {"thread_id": thread_id}}
        
        try:
            if enable_parallel and self.parallel_enabled:
                result = self._run_parallel_workflow(initial_state, config)
            else:
                result = self.workflow.invoke(initial_state, config=config)
            
            # Save final checkpoint
            if isinstance(result, dict) and 'exam_content' in result:
                final_state = AgentState(**result)
                self.save_enhanced_checkpoint(thread_id, final_state, "completed")
            
            print(f"✅ Enhanced workflow completed: {thread_id}")
            return result
            
        except Exception as e:
            print(f"❌ Enhanced workflow failed: {e}")
            # Try to recover from checkpoint
            checkpoint = self.load_enhanced_checkpoint(thread_id)
            if checkpoint:
                print(f"🔄 Recovering from checkpoint...")
                return checkpoint.get('state', {})
            return {"error": str(e)}
    
    def _run_parallel_workflow(self, state: AgentState, config: dict) -> Dict[str, Any]:
        """Run workflow with parallel processing where possible"""
        print("⚡ Running with parallel processing enabled")
        
        # Use the regular LangGraph workflow but with enhanced monitoring
        return self.workflow.invoke(state, config=config)
    
    def get_workflow_status(self, thread_id: str) -> Dict[str, Any]:
        """Get current workflow status and progress"""
        checkpoint = self.load_enhanced_checkpoint(thread_id)
        if not checkpoint:
            return {"status": "not_found", "thread_id": thread_id}
        
        return {
            "status": "found",
            "thread_id": thread_id,
            "stage": checkpoint.get("stage", "unknown"),
            "timestamp": checkpoint.get("timestamp", 0),
            "state_keys": list(checkpoint.get("state", {}).keys())
        }
    
    def list_checkpoints(self) -> List[Dict[str, Any]]:
        """List all available checkpoints"""
        checkpoints = []
        for checkpoint_file in self.checkpoint_dir.glob("*.json"):
            try:
                with open(checkpoint_file, 'r') as f:
                    data = json.load(f)
                    checkpoints.append({
                        "file": checkpoint_file.name,
                        "thread_id": data.get("thread_id"),
                        "stage": data.get("stage"),
                        "timestamp": data.get("timestamp")
                    })
            except Exception:
                continue
        
        return sorted(checkpoints, key=lambda x: x.get("timestamp", 0), reverse=True)
    
    def cleanup_old_checkpoints(self, max_age_hours: int = 24):
        """Clean up old checkpoint files"""
        cutoff_time = time.time() - (max_age_hours * 3600)
        cleaned = 0
        
        for checkpoint_file in self.checkpoint_dir.glob("*.json"):
            if checkpoint_file.stat().st_mtime < cutoff_time:
                checkpoint_file.unlink()
                cleaned += 1
        
        print(f"🧹 Cleaned up {cleaned} old checkpoints")
        return cleaned


# Export workflow instances for direct use
workflow_manager = WorkflowManager()
workflow_app = workflow_manager.workflow
workflow_state = workflow_manager.get_last_checkpoint


# For backward compatibility
def get_workflow():
    """Get the main workflow instance"""
    return workflow_app


def get_workflow_manager():
    """Get the workflow manager instance"""
    return workflow_manager


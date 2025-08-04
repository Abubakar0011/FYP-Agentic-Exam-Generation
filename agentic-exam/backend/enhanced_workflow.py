#!/usr/bin/env python3
"""
Enhanced Workflow with Memory State Management (Simplified Checkpointing)
"""

import sys
from pathlib import Path
import json
import time
from typing import Dict, Any, Optional
import uuid

# Add project root to Python path
sys.path.append(str(Path(__file__).parent.parent))

from backend.core.state import AgentState, Difficulty
from backend.agents.planning import PlanningAgent
from backend.agents.question_gen import QuestionGenerator
from backend.agents.retrieval import RetrievalAgent
from backend.agents.balancer import Balancer
from backend.agents.composer import ExamComposer
from backend.agents.grading import GradingAgent
from backend.agents.feedback import FeedbackAgent


class EnhancedWorkflowManager:
    """Enhanced workflow manager with memory state and simplified checkpointing"""
    
    def __init__(self, checkpoint_dir: str = "database/checkpoints"):
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize agents
        self.planning_agent = PlanningAgent()
        self.question_generator = QuestionGenerator()
        self.retrieval_agent = RetrievalAgent()
        self.balancer = Balancer()
        self.composer = ExamComposer()
        self.grading_agent = GradingAgent()
        self.feedback_agent = FeedbackAgent()
    
    def save_checkpoint(self, thread_id: str, state: AgentState, stage: str):
        """Save workflow checkpoint"""
        checkpoint_file = self.checkpoint_dir / f"{thread_id}_checkpoint.json"
        
        checkpoint_data = {
            "thread_id": thread_id,
            "timestamp": time.time(),
            "stage": stage,
            "state": state.model_dump()
        }
        
        with open(checkpoint_file, 'w') as f:
            json.dump(checkpoint_data, f, indent=2, default=str)
    
    def load_checkpoint(self, thread_id: str) -> Optional[Dict[str, Any]]:
        """Load workflow checkpoint"""
        checkpoint_file = self.checkpoint_dir / f"{thread_id}_checkpoint.json"
        
        if checkpoint_file.exists():
            with open(checkpoint_file, 'r') as f:
                return json.load(f)
        return None
    
    def run_planning_stage(self, state: AgentState) -> AgentState:
        """Enhanced planning with conversation memory"""
        print("🎯 Planning Stage: Creating exam specification...")
        
        # Use conversation history if available
        context = ""
        if (hasattr(state, 'conversation_history') and 
                state.conversation_history):
            recent_history = state.conversation_history[-5:]
            context = "\n".join([
                f"User: {msg.get('user', '')}\n"
                f"Assistant: {msg.get('assistant', '')}"
                for msg in recent_history
            ])
        
        exam_spec = self.planning_agent.run(
            subject=state.subject or "General Knowledge",
            topics=state.topics or ["General"]
        )
        
        return state.model_copy(update={
            "exam_spec": exam_spec,
            "stage": "planning_complete"
        })
    
    def run_parallel_generation_retrieval(self, state: AgentState) -> AgentState:
        """Run question generation and retrieval in parallel (simulated)"""
        print("🔄 Parallel Stage: Question generation and retrieval...")
        
        import threading
        import queue
        
        # Results queues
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
                            difficulty=(state.difficulty or
                                        Difficulty.MEDIUM)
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
        """Enhanced composition with configurable templates and metadata"""
        print("📄 Composition Stage: Creating professional exam...")
        
        # Import settings for configurable metadata
        from backend.core.settings import get_settings
        settings = get_settings()
        
        # Dynamic metadata based on configuration
        metadata = {
            "institution": getattr(state, 'institution', settings.institution_name),
            "department": getattr(state, 'department', "Department"),
            "course_code": getattr(state, 'course_code', "COURSE-101"),
            "exam_type": getattr(state, 'exam_type', "Midterm"),
            "duration": getattr(state, 'duration', settings.default_exam_duration),
            "total_marks": (
                sum(q.marks for q in state.balanced_questions)
                if state.balanced_questions else 100
            ),
            "instructions": getattr(state, 'instructions', [
                "Read all questions carefully before answering.",
                "Answer all questions.",
                f"Time allowed: {getattr(state, 'duration', settings.default_exam_duration) // 60} hours"
            ]),
            "institution_code": settings.institution_code,
            "institution_address": settings.institution_address,
            "semester": getattr(state, 'semester', "Current Semester"),
            "academic_year": getattr(state, 'academic_year', "2024-2025")
        }
        
        # Generate both formats
        pdf_path = self.composer.to_pdf(state.balanced_questions, "exam", metadata)
        json_path = self.composer.to_json(state.balanced_questions, "exam")
        
        return state.model_copy(update={
            "composed_exam": {
                "pdf": str(pdf_path),
                "json": str(json_path),
                "questions": state.balanced_questions,
                "metadata": metadata
            },
            "composition_complete": True,
            "stage": "composition_complete"
        })
    
    def run_assessment_stage(self, state: AgentState) -> AgentState:
        """Optional assessment stage"""
        if not state.student_answers:
            return state.model_copy(update={
                "stage": "workflow_complete",
                "workflow_complete": True
            })
        
        print("📊 Assessment Stage: Grading and feedback...")
        
        # Grading
        grading_results = self.grading_agent.grade_answers(
            state.balanced_questions,
            state.student_answers
        )
        
        # Feedback
        feedback = self.feedback_agent.generate_feedback(
            state.balanced_questions,
            grading_results
        )
        
        return state.model_copy(update={
            "grading_results": grading_results,
            "feedback": feedback,
            "grading_complete": True,
            "stage": "workflow_complete",
            "workflow_complete": True
        })
    
    def execute_workflow(
        self,
        initial_state: AgentState,
        thread_id: str = None,
        resume_from_checkpoint: bool = False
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


# Test function
def test_enhanced_workflow_manager():
    """Test the enhanced workflow manager"""
    print("🧪 Testing Enhanced Workflow Manager")
    print("=" * 50)
    
    # Initialize manager
    manager = EnhancedWorkflowManager()
    
    # Create test state
    test_state = AgentState(
        subject="Mathematics",
        topics=["Algebra", "Geometry"],
        difficulty=Difficulty.MEDIUM,
        institution="Advanced University",
        department="Mathematics Department",
        course_code="MATH-301",
        exam_type="Final Examination",
        duration=180,
        instructions=[
            "Read all questions carefully.",
            "Show all working for full credit.",
            "Answer all questions.",
            "Time allowed: 3 hours"
        ]
    )
    
    # Execute workflow
    thread_id = "test_math_exam"
    result = manager.execute_workflow(test_state, thread_id)
    
    # Display results
    print(f"\n📊 Final Results:")
    print(f"  🎯 Stage: {result.stage}")
    print(f"  ✅ Complete: {result.workflow_complete}")
    print(f"  📝 Questions: {len(result.balanced_questions) if result.balanced_questions else 0}")
    
    if result.composed_exam:
        exam = result.composed_exam
        print(f"  📄 PDF: {exam['pdf']}")
        print(f"  📋 JSON: {exam['json']}")
        print(f"  🏛️  Institution: {exam['metadata']['institution']}")
    
    # Test status check
    status = manager.get_workflow_status(thread_id)
    print(f"\n📈 Workflow Status:")
    print(f"  Thread ID: {status['thread_id']}")
    print(f"  Current Stage: {status['current_stage']}")
    
    return True


if __name__ == "__main__":
    test_enhanced_workflow_manager()

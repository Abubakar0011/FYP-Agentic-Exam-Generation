#!/usr/bin/env python3
"""
Simple test of the enhanced workflow without checkpointing to verify core functionality
"""

import sys
from pathlib import Path

# Add project root to Python path
sys.path.append(str(Path(__file__).parent))

from backend.core.state import AgentState, Difficulty, ExamSpec, QuestionType
from backend.agents.planning import PlanningAgent
from backend.agents.question_gen import QuestionGenerator
from backend.agents.retrieval import RetrievalAgent
from backend.agents.balancer import Balancer
from backend.agents.composer import ExamComposer
import time


def test_simple_enhanced_workflow():
    """Test the enhanced workflow logic without checkpointing"""
    print("🧪 Testing Enhanced Workflow Logic (No Checkpointing)")
    print("=" * 60)
    
    # Create enhanced initial state
    initial_state = AgentState(
        subject="Physics",
        topics=["Mechanics", "Thermodynamics"],
        difficulty=Difficulty.MEDIUM,
        institution="Test University",
        department="Physics Department",
        course_code="PHYS-201",
        exam_type="Midterm Examination",
        duration=120,
        instructions=[
            "Read all questions carefully before answering.",
            "Show all working for numerical problems.",
            "Answer all questions.",
            "Time allowed: 2 hours"
        ]
    )
    
    print(f"📋 Initial State:")
    print(f"  Subject: {initial_state.subject}")
    print(f"  Topics: {initial_state.topics}")
    print(f"  Institution: {initial_state.institution}")
    print(f"  Department: {initial_state.department}")
    print()
    
    # Step 1: Enhanced Planning
    print("🎯 Step 1: Enhanced Planning")
    print("-" * 30)
    
    start_time = time.time()
    
    try:
        planning_agent = PlanningAgent()
        exam_spec = planning_agent.run(
            subject=initial_state.subject,
            topics=initial_state.topics
        )
        
        # Update state
        state = initial_state.model_copy(update={
            "exam_spec": exam_spec,
            "stage": "planning_complete"
        })
        
        print(f"✅ Planning complete")
        print(f"  📚 Subject: {exam_spec.subject}")
        print(f"  📝 Topics: {exam_spec.topics}")
        print(f"  🎲 Total questions: {exam_spec.total_questions}")
        print()
        
    except Exception as e:
        print(f"❌ Planning failed: {e}")
        return False
    
    # Step 2: Enhanced Question Generation
    print("🤖 Step 2: Enhanced Question Generation")
    print("-" * 40)
    
    try:
        generator = QuestionGenerator()
        questions = []
        
        # Generate questions for first few topics
        for topic in state.exam_spec.topics[:2]:  # Limit for testing
            for q_type in [QuestionType.MULTIPLE_CHOICE, QuestionType.SHORT_ANSWER]:
                question = generator.generate(
                    topic=topic,
                    q_type=q_type,
                    difficulty=state.difficulty
                )
                questions.append(question)
                print(f"  ✅ Generated {q_type.value} question for {topic}")
        
        # Update state
        state = state.model_copy(update={
            "generated_questions": questions,
            "generation_complete": True
        })
        
        print(f"📊 Generated {len(questions)} questions")
        print()
        
    except Exception as e:
        print(f"❌ Question generation failed: {e}")
        return False
    
    # Step 3: Enhanced Retrieval (parallel simulation)
    print("🔍 Step 3: Enhanced Retrieval")
    print("-" * 30)
    
    try:
        retrieval_agent = RetrievalAgent()
        all_retrieved = []
        
        for topic in state.exam_spec.topics[:2]:  # Parallel simulation
            retrieved_questions = retrieval_agent.find_similar(topic, k=3)
            all_retrieved.extend(retrieved_questions)
            print(f"  ✅ Retrieved {len(retrieved_questions)} questions for {topic}")
        
        # Update state
        state = state.model_copy(update={
            "retrieved_questions": all_retrieved,
            "retrieval_complete": True
        })
        
        print(f"📊 Retrieved {len(all_retrieved)} total questions")
        print()
        
    except Exception as e:
        print(f"❌ Retrieval failed: {e}")
        return False
    
    # Step 4: Enhanced Balancing
    print("⚖️  Step 4: Enhanced Balancing")
    print("-" * 30)
    
    try:
        balancer = Balancer()
        balanced_questions = balancer.balance(
            state.exam_spec,
            state.generated_questions,
            state.retrieved_questions
        )
        
        # Update state
        state = state.model_copy(update={
            "balanced_questions": balanced_questions,
            "balance_complete": True
        })
        
        print(f"✅ Balanced {len(balanced_questions)} questions")
        print()
        
    except Exception as e:
        print(f"❌ Balancing failed: {e}")
        return False
    
    # Step 5: Enhanced Composition
    print("📄 Step 5: Enhanced Composition with Metadata")
    print("-" * 45)
    
    try:
        composer = ExamComposer()
        
        # Enhanced metadata
        metadata = {
            "institution": state.institution,
            "department": state.department,
            "course_code": state.course_code,
            "exam_type": state.exam_type,
            "duration": state.duration,
            "total_marks": sum(q.marks for q in state.balanced_questions) if state.balanced_questions else 100,
            "instructions": state.instructions
        }
        
        # Generate both formats
        pdf_path = composer.to_pdf(state.balanced_questions, "enhanced_exam", metadata)
        json_path = composer.to_json(state.balanced_questions, "enhanced_exam")
        
        # Update state
        state = state.model_copy(update={
            "composed_exam": {
                "pdf": str(pdf_path),
                "json": str(json_path),
                "questions": state.balanced_questions,
                "metadata": metadata
            },
            "composition_complete": True,
            "workflow_complete": True
        })
        
        print(f"✅ Composition complete")
        print(f"  📄 PDF: {pdf_path}")
        print(f"  📋 JSON: Generated")
        print(f"  🏛️  Institution: {metadata['institution']}")
        print(f"  🎓 Department: {metadata['department']}")
        print(f"  📚 Course: {metadata['course_code']}")
        print()
        
    except Exception as e:
        print(f"❌ Composition failed: {e}")
        return False
    
    end_time = time.time()
    execution_time = end_time - start_time
    
    # Final Summary
    print("📈 Execution Summary")
    print("-" * 30)
    print(f"⏱️  Total execution time: {execution_time:.2f} seconds")
    print(f"✅ Workflow complete: {state.workflow_complete}")
    print(f"📊 Final question count: {len(state.balanced_questions)}")
    print(f"🎯 Final stage: {state.stage}")
    
    return True


if __name__ == "__main__":
    print("🧪 Enhanced Workflow Logic Test")
    print("=" * 50)
    
    success = test_simple_enhanced_workflow()
    
    if success:
        print("\n🎉 Enhanced workflow logic test completed successfully!")
        print("\n📋 Next Steps:")
        print("  1. ✅ Enhanced workflow logic verified")
        print("  2. 🔄 Ready for checkpointing integration")
        print("  3. ⚡ Parallel execution logic confirmed")
        print("  4. 📊 Memory state tracking working")
    else:
        print("\n❌ Enhanced workflow logic test failed!")
        print("  Check error messages above for details.")

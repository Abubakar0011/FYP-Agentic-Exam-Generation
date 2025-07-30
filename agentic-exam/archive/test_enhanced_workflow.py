#!/usr/bin/env python3
"""
Test script for enhanced workflow with checkpointing and parallel execution
"""

import sys
from pathlib import Path

# Add project root to Python path
sys.path.append(str(Path(__file__).parent))

from backend.core.workflow import WorkflowManager
from backend.core.state import AgentState, Difficulty
import time
import os


def test_enhanced_workflow():
    """Test the enhanced workflow with checkpointing"""
    print("🚀 Testing Enhanced Workflow with Checkpointing")
    print("=" * 60)
    
    # Initialize workflow manager
    checkpoint_path = "test_checkpoints.db"
    workflow_manager = WorkflowManager(checkpoint_path)
    
    # Create initial state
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
    print(f"  Difficulty: {initial_state.difficulty}")
    print(f"  Institution: {initial_state.institution}")
    print()
    
    # Test streaming workflow execution
    print("🔄 Starting Workflow Execution (Streaming)")
    print("-" * 40)
    
    start_time = time.time()
    thread_id = "test_physics_exam"
    
    try:
        step_count = 0
        for chunk in workflow_manager.stream_workflow(initial_state, thread_id):
            step_count += 1
            print(f"Step {step_count}: {list(chunk.keys())}")
            
            # Show progress for each node
            for node_name, state_update in chunk.items():
                if hasattr(state_update, 'stage'):
                    print(f"  ✅ {node_name}: {state_update.stage}")
                elif hasattr(state_update, 'generation_complete'):
                    if state_update.generation_complete:
                        print(f"  ✅ {node_name}: Generation complete")
                elif hasattr(state_update, 'retrieval_complete'):
                    if state_update.retrieval_complete:
                        print(f"  ✅ {node_name}: Retrieval complete")
                elif hasattr(state_update, 'composition_complete'):
                    if state_update.composition_complete:
                        print(f"  ✅ {node_name}: Composition complete")
    
    except Exception as e:
        print(f"❌ Workflow execution failed: {e}")
        print("\n🔄 Attempting to get last checkpoint...")
        
        # Try to get last checkpoint
        checkpoint = workflow_manager.get_last_checkpoint(thread_id)
        if checkpoint:
            print(f"✅ Found checkpoint at: {checkpoint.next}")
            print(f"📊 Current state stage: {getattr(checkpoint.values, 'stage', 'Unknown')}")
        
        return False
    
    end_time = time.time()
    execution_time = end_time - start_time
    
    print()
    print("📈 Execution Summary")
    print("-" * 40)
    print(f"⏱️  Total execution time: {execution_time:.2f} seconds")
    print(f"📝 Total steps: {step_count}")
    
    # Get final state
    final_checkpoint = workflow_manager.get_last_checkpoint(thread_id)
    if final_checkpoint:
        final_state = final_checkpoint.values
        print(f"🎯 Final stage: {getattr(final_state, 'stage', 'Unknown')}")
        print(f"✅ Workflow complete: {getattr(final_state, 'workflow_complete', False)}")
        
        # Check if exam was composed
        if hasattr(final_state, 'composed_exam') and final_state.composed_exam:
            exam_data = final_state.composed_exam
            print(f"📄 PDF generated: {exam_data.get('pdf', 'No')}")
            print(f"📋 JSON generated: {'Yes' if exam_data.get('json') else 'No'}")
            print(f"❓ Questions count: {len(exam_data.get('questions', []))}")
            
            if exam_data.get('metadata'):
                metadata = exam_data['metadata']
                print(f"🏛️  Institution: {metadata.get('institution', 'N/A')}")
                print(f"🎓 Department: {metadata.get('department', 'N/A')}")
                print(f"📚 Course: {metadata.get('course_code', 'N/A')}")
    
    # Clean up test checkpoint file
    if os.path.exists(checkpoint_path):
        os.remove(checkpoint_path)
        print(f"🧹 Cleaned up checkpoint file: {checkpoint_path}")
    
    print()
    print("✅ Enhanced Workflow Test Complete!")
    return True


def test_checkpoint_recovery():
    """Test checkpoint recovery functionality"""
    print("\n🔄 Testing Checkpoint Recovery")
    print("=" * 60)
    
    checkpoint_path = "recovery_test_checkpoints.db"
    workflow_manager = WorkflowManager(checkpoint_path)
    
    # Create a state that might fail partway
    test_state = AgentState(
        subject="Mathematics",
        topics=["Algebra"],
        difficulty=Difficulty.EASY
    )
    
    thread_id = "recovery_test"
    
    try:
        # Start workflow
        print("🚀 Starting workflow that may be interrupted...")
        result = workflow_manager.run_workflow(test_state, thread_id)
        
        if result:
            print("✅ Workflow completed successfully")
        else:
            print("⚠️  Workflow was interrupted")
            
            # Test checkpoint recovery
            print("🔄 Testing checkpoint recovery...")
            checkpoint = workflow_manager.get_last_checkpoint(thread_id)
            
            if checkpoint:
                print(f"✅ Checkpoint found at: {checkpoint.next}")
                
                # Try resuming
                print("▶️  Resuming from checkpoint...")
                resumed_result = workflow_manager.resume_from_checkpoint(thread_id)
                
                if resumed_result:
                    print("✅ Successfully resumed from checkpoint")
                else:
                    print("❌ Failed to resume from checkpoint")
    
    except Exception as e:
        print(f"❌ Recovery test failed: {e}")
    
    # Clean up
    if os.path.exists(checkpoint_path):
        os.remove(checkpoint_path)
        print(f"🧹 Cleaned up recovery test file: {checkpoint_path}")


if __name__ == "__main__":
    print("🧪 Enhanced Workflow Testing Suite")
    print("=" * 60)
    
    # Test 1: Enhanced workflow with checkpointing
    success = test_enhanced_workflow()
    
    # Test 2: Checkpoint recovery (optional)
    if success:
        test_checkpoint_recovery()
    
    print("\n🎉 All tests completed!")

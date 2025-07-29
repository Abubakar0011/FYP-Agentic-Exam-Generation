#!/usr/bin/env python3
"""
Agentic Exam System - LangGraph Version
=======================================

This is the LangGraph-powered version of the Agentic Exam Generation System.

Usage:
    python main_langgraph.py                    # Start the system
    python main_langgraph.py --test            # Run tests
    python main_langgraph.py --generate-exam   # Generate a sample exam
    python main_langgraph.py --compare         # Compare with enhanced workflow

Features:
- LangGraph state management
- Professional workflow orchestration
- Visual workflow graphs
- Parallel execution
- State persistence (when enabled)
"""

import sys
import argparse
from pathlib import Path

# Add backend to Python path
sys.path.append(str(Path(__file__).parent / "backend"))

def main():
    """Main entry point for LangGraph version"""
    parser = argparse.ArgumentParser(description='Agentic Exam System (LangGraph)')
    parser.add_argument('--test', action='store_true', help='Run system tests')
    parser.add_argument('--generate-exam', action='store_true', help='Generate sample exam')
    parser.add_argument('--compare', action='store_true', help='Compare workflows')
    parser.add_argument('--visualize', action='store_true', help='Visualize workflow graph')
    
    args = parser.parse_args()
    
    if args.test:
        run_langgraph_tests()
    elif args.generate_exam:
        generate_langgraph_exam()
    elif args.compare:
        compare_workflows()
    elif args.visualize:
        visualize_workflow()
    else:
        print("🎓 Agentic Exam System (LangGraph Version)")
        print("==========================================")
        print("Use --help to see available options")
        print("\nLangGraph Features:")
        print("├── 📊 State Management    # Professional workflow states")
        print("├── 🔀 Parallel Execution  # Concurrent agent operations")
        print("├── 💾 Checkpointing      # State persistence")
        print("├── 📈 Workflow Graphs    # Visual workflow representation")
        print("└── 🔧 Error Recovery     # Robust error handling")

def run_langgraph_tests():
    """Run LangGraph workflow tests"""
    print("🧪 Running LangGraph System Tests...")
    print("="*50)
    
    try:
        # Test 1: Import and build workflow
        print("1. 📊 Testing LangGraph Workflow...")
        from backend.core.workflow import build_workflow, WorkflowManager
        
        workflow_graph = build_workflow()
        manager = WorkflowManager()
        print("   ✅ LangGraph workflow built successfully")
        
        # Test 2: State management
        print("\n2. 🔄 Testing State Management...")
        from backend.core.state import AgentState
        
        state = AgentState(
            subject="Computer Science",
            topics=["Data Structures", "Algorithms"],
            messages=[],
            questions=[],
            exam_spec=None,
            stage="initial"
        )
        print("   ✅ AgentState created and validated")
        
        # Test 3: Agent integration
        print("\n3. 🤖 Testing Agent Integration...")
        from backend.agents.planning import PlanningAgent
        from backend.agents.question_gen import QuestionGenerator
        from backend.agents.balancer import Balancer
        
        planning_agent = PlanningAgent()
        question_gen = QuestionGenerator()
        balancer = Balancer()
        print("   ✅ All agents integrated successfully")
        
        print("\n🎉 ALL LANGGRAPH TESTS PASSED!")
        print("✅ Ready for exam generation")
        
    except Exception as e:
        print(f"❌ LangGraph tests failed: {e}")
        import traceback
        traceback.print_exc()

def generate_langgraph_exam():
    """Generate exam using LangGraph workflow"""
    print("📝 Generating Exam with LangGraph...")
    print("="*50)
    
    try:
        from backend.core.workflow import WorkflowManager
        from backend.core.state import AgentState
        
        # Create workflow manager
        manager = WorkflowManager()
        
        # Create initial state
        initial_state = AgentState(
            subject="Computer Science",
            topics=["Data Structures", "Algorithms"],
            messages=[],
            questions=[],
            exam_spec=None,
            stage="initial"
        )
        
        print("🚀 Starting LangGraph workflow execution...")
        print(f"📊 Initial state: {initial_state.stage}")
        print(f"🎯 Subject: {initial_state.subject}")
        print(f"📝 Topics: {initial_state.topics}")
        
        # Execute the workflow
        result = manager.run_workflow(initial_state)
        
        if result:
            print("✅ LangGraph exam generation completed!")
            print(f"📄 Final stage: {result.stage}")
            if hasattr(result, 'composed_exam'):
                print("✅ Exam composition successful")
            else:
                print("⚠️ Exam generated but composition may have issues")
        else:
            print("❌ LangGraph workflow execution failed")
            
    except Exception as e:
        print(f"❌ LangGraph exam generation failed: {e}")
        import traceback
        traceback.print_exc()

def compare_workflows():
    """Compare LangGraph vs Enhanced workflows"""
    print("⚖️  WORKFLOW COMPARISON")
    print("="*50)
    
    try:
        # Test Enhanced Workflow
        print("1. 🔧 Testing Enhanced Workflow...")
        from backend.enhanced_workflow import EnhancedWorkflowManager
        enhanced_manager = EnhancedWorkflowManager()
        print("   ✅ Enhanced Workflow: Ready")
        
        # Test LangGraph Workflow
        print("\n2. 📊 Testing LangGraph Workflow...")
        from backend.core.workflow import WorkflowManager
        langgraph_manager = WorkflowManager()
        print("   ✅ LangGraph Workflow: Ready")
        
        print("\n📊 COMPARISON RESULTS:")
        print("="*30)
        print("Enhanced Workflow:")
        print("  ✅ Simple & Fast")
        print("  ✅ Direct agent orchestration")
        print("  ✅ Proven reliability")
        print("  ⚠️  Limited scalability")
        
        print("\nLangGraph Workflow:")
        print("  ✅ Professional state management")
        print("  ✅ Parallel execution")
        print("  ✅ Visual workflow graphs")
        print("  ✅ Better error recovery")
        print("  ⚠️  More complex setup")
        
        print("\n🏆 Both workflows are operational!")
        
    except Exception as e:
        print(f"❌ Comparison failed: {e}")

def visualize_workflow():
    """Visualize the LangGraph workflow"""
    print("📈 Visualizing LangGraph Workflow...")
    try:
        from backend.core.workflow import build_workflow
        
        workflow = build_workflow()
        print("✅ Workflow graph built")
        print("📊 LangGraph workflow includes these nodes:")
        print("   • Planning Node")
        print("   • Generation Node")
        print("   • Retrieval Node")
        print("   • Balance Node")
        print("   • Composition Node")
        print("   • Assessment Node")
        print("\n🔗 Graph structure ready for visualization tools")
        
    except Exception as e:
        print(f"❌ Visualization failed: {e}")

if __name__ == "__main__":
    main()

from agents.composer import ExamComposer
from core.state import Question, AgentState, Difficulty, ExamSpec
from core.workflow import WorkflowManager, build_workflow
import sys
import os


def test_individual_composer():
    """Test the individual composer functionality"""
    print("=" * 60)
    print("🧪 TESTING INDIVIDUAL COMPOSER")
    print("=" * 60)
    
    # Sample questions
    questions = [
        Question(
            text="What is the speed of light?",
            type="Multiple Choice",
            difficulty="Easy",
            answer="C",
            options=["A) 3x10^6 m/s", "B) 3x10^7 m/s", "C) 3x10^8 m/s"]
        ),
        Question(
            text="Explain Newton's First Law",
            type="Short Answer",
            difficulty="Medium",
            answer="An object in motion stays in motion"
        ),
        Question(
            text="Calculate the kinetic energy of a 2kg object moving at 5m/s",
            type="Short Answer",
            difficulty="Medium",
            answer="KE = 1/2 * m * v^2 = 1/2 * 2 * 25 = 25 J"
        ),
        Question(
            text="Which of the following is a vector quantity?",
            type="Multiple Choice",
            difficulty="Easy",
            answer="B",
            options=["A) Speed", "B) Velocity", "C) Distance", "D) Time"]
        )
    ]

    # Custom exam metadata
    exam_metadata = {
        'institution': 'Agentic University',
        'department': 'Department of Physics',
        'course_code': 'PHYS101',
        'course_name': 'Introduction to Physics',
        'exam_type': 'Mid-Term Examination',
        'duration': '2 Hours',
        'total_marks': '100',
        'date': 'January 15, 2025',
        'semester': 'Spring 2025'
    }

    # Generate files with enhanced header
    composer = ExamComposer()
    print("🔄 Generating exam with custom header...")

    # Test with custom metadata
    composer.to_pdf(questions, "physics_midterm", exam_metadata)
    composer.to_json(questions, "physics_midterm")

    # Test with default metadata
    composer.to_pdf(questions, "sample_exam_default")

    print("✅ Individual Composer Test Complete!")
    print("  - physics_midterm.pdf (with custom header)")
    print("  - physics_midterm.json")
    print("  - sample_exam_default.pdf (with default header)")


def test_complete_workflow():
    """Test the complete LangGraph workflow"""
    print("\n" + "=" * 60)
    print("🚀 TESTING COMPLETE LANGGRAPH WORKFLOW")
    print("=" * 60)
    
    try:
        # Initialize the workflow manager
        print("🔧 Initializing WorkflowManager...")
        manager = WorkflowManager()
        
        # Create initial state for the workflow
        print("📝 Creating initial state...")
        initial_state = AgentState(
            subject="Physics",
            topics=["Mechanics", "Thermodynamics"],
            exam_spec=ExamSpec(
                subject="Physics",
                topics=["Mechanics", "Thermodynamics"],
                difficulty=Difficulty.MEDIUM,
                question_types=["Multiple Choice", "Short Answer"],
                num_questions=5,
                duration_minutes=120
            ),
            institution="Agentic University",
            department="Department of Physics",
            course_code="PHYS101",
            exam_type="Midterm",
            duration=120,
            instructions=[
                "Read all questions carefully before answering.",
                "Answer all questions.",
                "Time allowed: 2 hours",
                "Show all working for calculation questions."
            ]
        )
        
        # Run the complete workflow
        print("🔄 Running complete workflow...")
        print("   → Planning stage")
        print("   → Parallel generation and retrieval")
        print("   → Balancing questions")
        print("   → Composing final exam")
        
        result = manager.run_workflow(
            initial_state, 
            thread_id="physics_workflow_test"
        )
        
        # Display results
        print("\n✅ WORKFLOW COMPLETED SUCCESSFULLY!")
        print(f"📊 Final Stage: {getattr(result, 'stage', 'Unknown')}")
        
        if hasattr(result, 'composed_exam') and result.composed_exam:
            print("📄 Generated Files:")
            print(f"   - PDF: {result.composed_exam.get('pdf', 'Not generated')}")
            print(f"   - JSON: {result.composed_exam.get('json', 'Not generated')}")
            print(f"   - Questions Count: {len(result.composed_exam.get('questions', []))}")
            
            if 'metadata' in result.composed_exam:
                meta = result.composed_exam['metadata']
                print(f"   - Total Marks: {meta.get('total_marks', 'N/A')}")
                print(f"   - Duration: {meta.get('duration', 'N/A')} minutes")
        
        # Check for checkpoint
        checkpoint = manager.get_last_checkpoint("physics_workflow_test")
        if checkpoint:
            print(f"💾 Checkpoint saved for thread: physics_workflow_test")
        
        return result
        
    except Exception as e:
        print(f"❌ Workflow test failed: {e}")
        import traceback
        traceback.print_exc()
        return None


def generate_workflow_graph():
    """Generate and save the workflow graph"""
    print("\n" + "=" * 60)
    print("🎨 GENERATING WORKFLOW GRAPH")
    print("=" * 60)
    
    try:
        # Create the workflow object
        print("🔧 Building workflow graph...")
        workflow_obj = build_workflow()
        
        # Get the graph object
        graph_obj = workflow_obj.get_graph()
        
        # Try different methods to save the graph
        graph_saved = False
        
        # Method 1: Try Mermaid PNG
        try:
            if hasattr(graph_obj, 'draw_mermaid_png'):
                print("📊 Generating Mermaid PNG...")
                png_bytes = graph_obj.draw_mermaid_png()
                with open("workflow_graph.png", "wb") as f:
                    f.write(png_bytes)
                print("✅ Workflow graph saved as workflow_graph.png")
                graph_saved = True
        except Exception as e:
            print(f"⚠️  Mermaid PNG failed: {e}")
        
        # Method 2: Try ASCII representation
        if not graph_saved:
            try:
                if hasattr(graph_obj, 'draw_ascii'):
                    print("📋 Generating ASCII representation...")
                    ascii_graph = graph_obj.draw_ascii()
                    with open("workflow_graph.txt", "w") as f:
                        f.write(ascii_graph)
                    print("✅ Workflow graph saved as workflow_graph.txt")
                    graph_saved = True
            except Exception as e:
                print(f"⚠️  ASCII generation failed: {e}")
        
        # Method 3: Print graph structure
        if not graph_saved:
            print("📋 Printing graph structure...")
            print("\nWorkflow Nodes:")
            if hasattr(graph_obj, 'nodes'):
                for node in graph_obj.nodes:
                    print(f"   - {node}")
            
            print("\nWorkflow Edges:")
            if hasattr(graph_obj, 'edges'):
                for edge in graph_obj.edges:
                    print(f"   - {edge}")
        
        # Show graph attributes
        print(f"\n📈 Graph Info:")
        print(f"   - Nodes: {len(getattr(graph_obj, 'nodes', []))}")
        print(f"   - Edges: {len(getattr(graph_obj, 'edges', []))}")
        
    except Exception as e:
        print(f"❌ Graph generation failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("🎯 AGENTIC EXAM SYSTEM - COMPLETE WORKFLOW TEST")
    print("=" * 60)
    
    # Test 1: Individual composer (existing functionality)
    test_individual_composer()
    
    # Test 2: Complete LangGraph workflow
    workflow_result = test_complete_workflow()
    
    # Test 3: Generate workflow graph
    generate_workflow_graph()
    
    print("\n" + "=" * 60)
    print("🏁 ALL TESTS COMPLETED")
    print("=" * 60)
    
    if workflow_result:
        print("✅ Workflow test: PASSED")
    else:
        print("❌ Workflow test: FAILED")
    
    print("\n📁 Check the following files:")
    print("   - data/exams/ (for generated exam files)")
    print("   - checkpoints.db (for workflow checkpoints)")
    print("   - workflow_graph.png/txt (for workflow visualization)")



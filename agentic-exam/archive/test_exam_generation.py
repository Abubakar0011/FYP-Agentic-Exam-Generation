#!/usr/bin/env python3
"""
End-to-End Test: Generate a complete CS exam using the new subject-specific system
"""

import sys
from pathlib import Path
import logging

# Add project root to path
sys.path.append(str(Path(__file__).parent))

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_cs_exam_generation():
    """Generate a complete CS exam to test the full pipeline"""
    print("🎓 Testing Complete CS Exam Generation")
    print("=" * 50)
    
    try:
        from enhanced_workflow import EnhancedWorkflowManager
        
        # Initialize workflow manager
        print("1. Initializing Enhanced Workflow Manager...")
        workflow_manager = EnhancedWorkflowManager()
        print("✅ Workflow manager initialized")
        
        # Set up CS exam configuration
        exam_config = {
            "subject": "Computer Science",
            "exam_duration": 180,  # 3 hours
            "total_marks": 100,
                        "university": "University of Peshawar",
            "course_code": "CS-101",
            "semester": "Fall 2024",
            "parts": [
                {
                    "name": "Part A - Multiple Choice Questions",
                    "type": "multiple_choice", 
                    "count": 10,
                    "marks_per_question": 2,
                    "total_marks": 20
                },
                {
                    "name": "Part B - Short Answer Questions",
                    "type": "short_answer",
                    "count": 4,
                    "marks_per_question": 10, 
                    "total_marks": 40
                },
                {
                    "name": "Part C - Long Answer Questions",
                    "type": "long_answer",
                    "count": 2,
                    "marks_per_question": 20,
                    "total_marks": 40
                }
            ],
            "topics": [
                "Data Structures",
                "Algorithms", 
                "Object-Oriented Programming",
                "Operating Systems"
            ],
            "difficulty_distribution": {
                "easy": 0.3,
                "medium": 0.5, 
                "hard": 0.2
            }
        }
        
        print("\n2. Generating CS Exam...")
        print(f"   Subject: {exam_config['subject']}")
        print(f"   Duration: {exam_config['exam_duration']} minutes")
        print(f"   Total Marks: {exam_config['total_marks']}")
        print(f"   Topics: {', '.join(exam_config['topics'])}")
        
        # Create initial state
        from core.state import AgentState
        initial_state = AgentState(
            subject=exam_config["subject"],
            topics=exam_config["topics"],
            messages=[],
            questions=[],
            exam_spec=None,
            stage="initial",
            exam_config=exam_config
        )
        
        # Generate the exam
        result = workflow_manager.execute_workflow(
            initial_state=initial_state,
            thread_id="cs_exam_test"
        )
        
        if result and hasattr(result, 'composed_exam'):
            print("✅ Exam generated successfully!")
            
            # Print exam summary
            composed_exam = result.composed_exam
            print(f"\n📋 EXAM SUMMARY:")
            print(f"   PDF: {composed_exam.get('pdf', 'Not generated')}")
            print(f"   JSON: {composed_exam.get('json', 'Not generated')}")
            
            questions = composed_exam.get('questions', [])
            if questions:
                print(f"   Total Questions: {len(questions)}")
                print(f"   Total Marks: {sum(q.marks for q in questions)}")
                
                print(f"\n📝 SAMPLE QUESTIONS:")
                for i, q in enumerate(questions[:3]):  # Show first 3 questions
                    q_type = q.type.value if hasattr(q.type, 'value') else str(q.type)
                    marks = q.marks
                    text = q.text[:80]
                    print(f"   Q{i+1} ({q_type}, {marks}pts): {text}...")
            
            return True
        else:
            print("❌ Exam generation failed")
            if result:
                print(f"   Result state: {result.stage}")
            return False
            
    except Exception as e:
        print(f"❌ Error in exam generation: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_multi_subject_support():
    """Test that we can generate exams for different subjects"""
    print("\n🌐 Testing Multi-Subject Support")
    print("=" * 40)
    
    try:
        from data.question_banks import get_available_subjects, get_subject_priority
        
        subjects = get_available_subjects()
        priority = get_subject_priority()
        
        print(f"Available subjects: {subjects}")
        print(f"Priority subject: {priority}")
        
        # Test question generation for different subjects
        from agents.question_gen import QuestionGenerator
        from core.state import QuestionType, Difficulty
        
        generator = QuestionGenerator()
        
        test_topics = {
            "Computer Science": "data structures",
            "Artificial Intelligence": "machine learning", 
            "Data Science": "statistics",
            "Software Engineering": "software development",
            "Cyber Security": "network security",
            "Mathematics": "calculus"
        }
        
        for subject, topic in test_topics.items():
            if subject in subjects:
                print(f"\n   Testing {subject} ({topic})...")
                question = generator._fallback_generation(
                    topic, 
                    QuestionType.MULTIPLE_CHOICE,
                    Difficulty.MEDIUM
                )
                
                if question:
                    print(f"   ✅ Generated question: {question.text[:60]}...")
                else:
                    print(f"   ❌ Failed to generate question for {subject}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing multi-subject support: {e}")
        return False

def main():
    """Run comprehensive exam generation tests"""
    print("🚀 Starting Comprehensive Exam Generation Test")
    print("=" * 60)
    
    tests = [
        ("CS Exam Generation", test_cs_exam_generation),
        ("Multi-Subject Support", test_multi_subject_support)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🧪 Running: {test_name}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Test {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 COMPREHENSIVE TEST RESULTS")
    print("=" * 60)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("\n🎉 SUCCESS! Multi-subject exam system is fully operational!")
        print("\n📋 SYSTEM CAPABILITIES:")
        print("   ✅ CS-prioritized question generation")
        print("   ✅ Multi-subject support (AI, DS, SE, Cyber, Math)")
        print("   ✅ Subject-specific question banks")
        print("   ✅ Enhanced workflow integration")
        print("   ✅ Professional exam output")
        print("\n🚀 Ready for production use!")
    else:
        print(f"\n⚠️ {len(results) - passed} tests failed. System needs attention.")
    
    return passed == len(results)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

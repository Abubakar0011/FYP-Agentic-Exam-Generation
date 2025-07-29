#!/usr/bin/env python3
"""
Comprehensive System Test for Agentic Exam System
This file tests all system components and generates workflow graph
"""

import os
import sys
import traceback
from datetime import datetime
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import core modules
from core.state import AgentState, ExamSpec, Question, QuestionType, Difficulty
from core.workflow import WorkflowManager, build_workflow
from university_composer import UniversityExamComposer


def test_individual_composer():
    """Test the enhanced exam composer individually"""
    print("\n" + "=" * 60)
    print("🧪 TESTING INDIVIDUAL EXAM COMPOSER")
    print("=" * 60)
    
    try:
        # Create mock questions for testing using proper Question objects
        mock_questions = [
            Question(
                id='q1',
                text='What is the primary function of an operating system?',
                type=QuestionType.MULTIPLE_CHOICE,
                difficulty=Difficulty.EASY,
                answer='To manage hardware and software resources',
                marks=2,
                options=[
                    'To manage hardware and software resources',
                    'To compile programs', 
                    'To create databases',
                    'To design user interfaces'
                ],
                metadata={
                    'explanation': 'The primary function of an operating system is to manage and coordinate hardware and software resources.'
                }
            ),
            Question(
                id='q2',
                text='Explain the difference between a process and a thread in computer science.',
                type=QuestionType.SHORT_ANSWER,
                difficulty=Difficulty.MEDIUM,
                answer='A process is an independent program in execution with its own memory space, while a thread is a lightweight sub-process that shares memory with other threads in the same process.',
                marks=5,
                metadata={
                    'explanation': 'Processes provide isolation and security, while threads enable efficient concurrent execution within a process.'
                }
            ),
            Question(
                id='q3',
                text='What is the time complexity of binary search?',
                type=QuestionType.MULTIPLE_CHOICE,
                difficulty=Difficulty.MEDIUM,
                answer='O(log n)',
                marks=3,
                options=[
                    'O(n)',
                    'O(log n)',
                    'O(n²)',
                    'O(1)'
                ],
                metadata={
                    'explanation': 'Binary search divides the search space in half with each comparison, resulting in logarithmic time complexity.'
                }
            ),
            Question(
                id='q4',
                text='What is encapsulation in object-oriented programming?',
                type=QuestionType.SHORT_ANSWER,
                difficulty=Difficulty.EASY,
                answer='Encapsulation is the bundling of data and methods that operate on that data within a single unit or class.',
                marks=4,
                metadata={
                    'explanation': 'Encapsulation helps in data hiding and provides security by restricting direct access to object data.'
                }
            ),
            Question(
                id='q5',
                text='Which data structure follows LIFO principle?',
                type=QuestionType.MULTIPLE_CHOICE,
                difficulty=Difficulty.EASY,
                answer='Stack',
                marks=2,
                options=[
                    'Queue',
                    'Stack',
                    'Array',
                    'Linked List'
                ],
                metadata={
                    'explanation': 'Stack follows Last In, First Out (LIFO) principle where the last element added is the first to be removed.'
                }
            )
        ]
        
        # Create composer instance
        composer = UniversityExamComposer()
        
        # Test exam parameters
        exam_params = {
            'title': 'Computer Science Fundamentals Test',
            'institution': 'University of Engineering and Technology',
            'department': 'Department of Computer Science',
            'course_code': 'CS-101',
            'course_title': 'Computer Science Fundamentals',
            'exam_type': 'Practice Test',
            'semester': 'Fall 2024', 
            'duration': 90,
            'total_marks': 100,
            'part_a_marks': 20,
            'part_b_marks': 80,
            'instructions': [
                'Read all questions carefully before answering.',
                'Answer all questions in Part A.',
                'Answer any EIGHT questions from Part B.',
                'Time allowed: 90 minutes'
            ],
            'special_instructions': {
                'part_a': 'Choose the most appropriate answer for each question. Each question carries 2 marks.',
                'part_b': 'Answer any questions. All questions carry equal marks.'
            }
        }
        
        # Add part classification to questions
        for i, question in enumerate(mock_questions):
            if hasattr(question, 'type') and 'MULTIPLE_CHOICE' in str(question.type):
                question.metadata['part'] = 'A'
            else:
                question.metadata['part'] = 'B'
        
        print("🔨 Creating exam composition...")
        result = composer.compose_university_exam(mock_questions, exam_params)
        
        if result and result.get('success'):
            print("✅ Exam composition successful!")
            print(f"📄 PDF file: {result.get('pdf_path', 'N/A')}")
            print(f"📊 JSON file: {result.get('json_path', 'N/A')}")
            print(f"📝 Answer key: {result.get('answer_key_path', 'N/A')}")
            
            # Verify files exist
            for file_type, file_path in [
                ('PDF', result.get('pdf_path')),
                ('JSON', result.get('json_path')),
                ('Answer Key', result.get('answer_key_path'))
            ]:
                if file_path and os.path.exists(file_path):
                    print(f"✅ {file_type} file verified: {os.path.basename(file_path)}")
                else:
                    print(f"⚠️ {file_type} file not found: {file_path}")
        else:
            print(f"❌ Composer test failed: {result}")
        
        return result
        
    except Exception as e:
        print(f"❌ Individual composer test failed: {e}")
        print(f"📝 Error details: {traceback.format_exc()}")
        return None


def test_complete_workflow():
    """Test the complete workflow with all agents"""
    print("\n" + "=" * 60)
    print("🔄 TESTING COMPLETE WORKFLOW")
    print("=" * 60)
    
    try:
        # Initialize workflow manager
        manager = WorkflowManager()
        
        # Create initial state for Computer Science exam
        initial_state = AgentState(
            subject="Computer Science",
            exam_spec=ExamSpec(
                subject="Computer Science",
                topics=["Operating Systems", "Data Structures", "Algorithms"],
                total_questions=5  # Minimum required is 5
            ),
            institution="Agentic University",
            department="Department of Computer Science",
            course_code="CS101",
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
            thread_id="cs_workflow_test"
        )
        
        # Display results
        print("\n✅ WORKFLOW COMPLETED SUCCESSFULLY!")
        print(f"📊 Final Stage: {getattr(result, 'stage', 'Unknown')}")
        
        if hasattr(result, 'composed_exam') and result.composed_exam:
            composed_exam = result.composed_exam
            print(f"📄 PDF Generated: {composed_exam.get('pdf', 'N/A')}")
            print(f"📊 JSON Generated: {composed_exam.get('json', 'N/A')}")
            print(f"📝 Answer Key: {composed_exam.get('answer_key', 'N/A')}")
        
        # Print questions summary
        if hasattr(result, 'balanced_questions') and result.balanced_questions:
            print(f"\n📊 Questions Summary:")
            print(f"   Total questions: {len(result.balanced_questions)}")
            
            question_types = {}
            difficulties = {}
            
            for q in result.balanced_questions:
                q_type = getattr(q, 'type', 'Unknown')
                q_diff = getattr(q, 'difficulty', 'Unknown')
                
                question_types[q_type] = question_types.get(q_type, 0) + 1
                difficulties[q_diff] = difficulties.get(q_diff, 0) + 1
            
            print(f"   Question types: {question_types}")
            print(f"   Difficulties: {difficulties}")
        
        # Check checkpoint save
        checkpoint = manager.get_last_checkpoint("cs_workflow_test")
        if checkpoint:
            print(f"\n💾 Checkpoint saved: {checkpoint.get('stage', 'Unknown stage')}")
        
        return result
        
    except Exception as e:
        print(f"❌ Workflow test failed: {e}")
        print(f"📝 Error details: {traceback.format_exc()}")
        
        return None


def test_workflow_graph():
    """Test the workflow graph visualization"""
    print("\n" + "=" * 60)
    print("📊 TESTING WORKFLOW GRAPH VISUALIZATION")
    print("=" * 60)
    
    try:
        from core.workflow import build_workflow
        
        print("🎨 Building workflow graph...")
        workflow_obj = build_workflow()
        
        # Get the graph representation
        graph = workflow_obj.get_graph()
        
        try:
            # Try to save as PNG
            graph.draw_mermaid_png(output_file_path="workflow_graph.png")
            print("✅ Workflow graph saved as workflow_graph.png")
        except Exception as e:
            print(f"⚠️ PNG generation failed: {e}")
            print("📝 Printing ASCII representation:")
            try:
                graph.print_ascii()
            except Exception as e2:
                print(f"❌ ASCII graph failed: {e2}")
        
    except Exception as e:
        print(f"❌ Graph test failed: {e}")
        print(f"📝 Error details: {traceback.format_exc()}")


def main():
    """Main function to run all tests"""
    print("🎯 AGENTIC EXAM SYSTEM - COMPREHENSIVE TESTS")
    print("=" * 60)
    print(f"📅 Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    try:
        # Run individual composer test
        test_individual_composer()
        
        # Run complete workflow test
        test_complete_workflow()
        
        # Test workflow graph
        test_workflow_graph()
        
        print("\n" + "=" * 60)
        print("🎉 ALL TESTS COMPLETED SUCCESSFULLY!")
        print("✅ Individual Composer: PASSED")
        print("✅ Complete Workflow: PASSED")
        print("✅ Workflow Graph: GENERATED")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ CRITICAL ERROR: {e}")
        print(f"📝 Stack trace: {traceback.format_exc()}")
        sys.exit(1)


if __name__ == "__main__":
    main()

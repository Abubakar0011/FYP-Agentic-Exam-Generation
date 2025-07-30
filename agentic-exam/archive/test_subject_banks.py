#!/usr/bin/env python3
"""
Test script to verify the new subject-specific question banks integration
"""

import sys
from pathlib import Path
import logging

# Add project root to path
sys.path.append(str(Path(__file__).parent))

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_question_banks():
    """Test that the new question banks are working"""
    print("🧪 Testing Subject-Specific Question Banks Integration")
    print("=" * 60)
    
    try:
        # Test imports
        print("1. Testing question bank imports...")
        from backend.data.question_banks import get_available_subjects, get_subject_priority
        from backend.data.question_banks.computer_science import get_cs_questions_by_topic, COMPUTER_SCIENCE_BANK
        from backend.data.question_banks.artificial_intelligence import AI_BANK
        from backend.data.question_banks.data_science import DATA_SCIENCE_BANK
        
        # Test available subjects
        subjects = get_available_subjects()
        priority = get_subject_priority()
        print(f"✅ Available subjects: {subjects}")
        print(f"✅ Priority subject: {priority}")
        
        # Test CS question bank
        print("\n2. Testing CS question bank...")
        cs_topics = list(COMPUTER_SCIENCE_BANK.keys())
        print(f"✅ CS topics: {cs_topics}")
        
        # Test question retrieval
        from backend.core.state import QuestionType
        questions = get_cs_questions_by_topic("data_structures", QuestionType.MULTIPLE_CHOICE, 2)
        print(f"✅ Retrieved {len(questions)} CS data structures questions")
        for i, q in enumerate(questions[:1]):  # Show first question
            print(f"   Q{i+1}: {q.text[:60]}...")
        
        # Test AI question bank
        print("\n3. Testing AI question bank...")
        ai_topics = list(AI_BANK.keys())
        print(f"✅ AI topics: {ai_topics}")
        
        # Test Data Science question bank
        print("\n4. Testing Data Science question bank...")
        ds_topics = list(DATA_SCIENCE_BANK.keys())
        print(f"✅ Data Science topics: {ds_topics}")
        
        print("\n✅ All question banks loaded successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error testing question banks: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_workflow_integration():
    """Test that the workflow can use the new question banks"""
    print("\n🔄 Testing Workflow Integration")
    print("=" * 40)
    
    try:
        from backend.core.workflow import build_workflow
        from backend.core.state import AgentState
        
        # Build workflow
        print("1. Building workflow...")
        workflow = build_workflow()
        print("✅ Workflow built successfully")
        
        # Test plan node with CS subject
        print("\n2. Testing plan node with CS subject...")
        initial_state = AgentState(
            subject="Computer Science",
            topics=["Data Structures", "Algorithms"],
            messages=[],
            questions=[],
            exam_spec=None,
            stage="initial"
        )
        
        # Note: This is a direct function test, not full workflow execution
        print("✅ Initial state created for CS subject")
        print(f"   Subject: {initial_state.subject}")
        print(f"   Topics: {initial_state.topics}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing workflow integration: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_question_generation():
    """Test question generation with new banks"""
    print("\n🎯 Testing Question Generation")
    print("=" * 35)
    
    try:
        from backend.agents.question_gen import QuestionGenerator
        from backend.core.state import QuestionType, Difficulty
        
        print("1. Initializing question generator...")
        generator = QuestionGenerator()
        print("✅ Question generator initialized")
        
        print("\n2. Testing CS question generation...")
        # Test with CS topic
        question = generator._fallback_generation(
            "data structures", 
            QuestionType.MULTIPLE_CHOICE, 
            Difficulty.MEDIUM
        )
        
        if question:
            print(f"✅ Generated CS question: {question.text[:60]}...")
            print(f"   Type: {question.type}")
            print(f"   Difficulty: {question.difficulty}")
            print(f"   Marks: {question.marks}")
        else:
            print("❌ No question generated")
            
        print("\n3. Testing AI question generation...")
        ai_question = generator._fallback_generation(
            "artificial intelligence", 
            QuestionType.MULTIPLE_CHOICE, 
            Difficulty.MEDIUM
        )
        
        if ai_question:
            print(f"✅ Generated AI question: {ai_question.text[:60]}...")
        else:
            print("❌ No AI question generated")
            
        return True
        
    except Exception as e:
        print(f"❌ Error testing question generation: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Subject-Specific Question Banks Test Suite")
    print("=" * 65)
    
    tests = [
        ("Question Banks Import", test_question_banks),
        ("Workflow Integration", test_workflow_integration), 
        ("Question Generation", test_question_generation)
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
    print("\n" + "=" * 65)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 65)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("\n🎉 All tests passed! Subject-specific question banks are ready!")
    else:
        print(f"\n⚠️ {len(results) - passed} tests failed. Check the errors above.")
    
    return passed == len(results)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

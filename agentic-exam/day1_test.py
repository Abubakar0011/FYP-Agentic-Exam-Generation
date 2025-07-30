#!/usr/bin/env python3
"""
Day 1-2 Database Foundation Test Script
=====================================

Test all Day 1-2 components:
- Environment Configuration
- Database Schema & Models
- SQLAlchemy Connection
- ChromaDB Integration
- Question Bank Migration

Usage:
    python day1_test.py
    python day1_test.py --setup-db    # Initialize database
    python day1_test.py --migrate     # Migrate question banks
    python day1_test.py --full        # Full test including migration
"""

import sys
import argparse
from pathlib import Path

# Add backend to Python path
sys.path.append(str(Path(__file__).parent / "backend"))

def test_environment_config():
    """Test environment configuration system"""
    print("📋 Testing Environment Configuration...")
    try:
        from backend.core.settings import get_settings
        
        settings = get_settings()
        print(f"   ✅ Settings loaded: {settings.app_name}")
        print(f"   📍 Project root: {settings.project_root}")
        print(f"   🗄️  Database URL: {settings.database_url}")
        print(f"   🎯 ChromaDB path: {settings.chroma_persist_directory}")
        print(f"   🏛️  Institution: {settings.institution_name}")
        
        return True
    except Exception as e:
        print(f"   ❌ Environment config failed: {e}")
        return False

def test_database_models():
    """Test SQLAlchemy models import and creation"""
    print("\n🏗️ Testing Database Models...")
    try:
        from backend.database.models import (
            Institution, Department, User, Subject, Exam, 
            ExamSession, QuestionCategory, QuestionMetadata,
            UserRole, ExamType, DifficultyLevel
        )
        
        print("   ✅ All models imported successfully")
        print(f"   👥 User roles: {[role.value for role in UserRole]}")
        print(f"   📝 Exam types: {[exam_type.value for exam_type in ExamType]}")
        print(f"   ⚡ Difficulties: {[diff.value for diff in DifficultyLevel]}")
        
        return True
    except Exception as e:
        print(f"   ❌ Database models failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_database_connection():
    """Test database connection and manager"""
    print("\n🔌 Testing Database Connection...")
    try:
        from backend.database.connection import DatabaseManager, test_database
        
        # Test connection
        connection_ok = test_database()
        if connection_ok:
            print("   ✅ Database connection successful")
            
            # Get database info
            db_info = DatabaseManager.get_database_info()
            print(f"   📊 Database: {db_info.get('database_name', 'Unknown')}")
            print(f"   📈 Tables: {db_info.get('table_count', 0)}")
            
            return True
        else:
            print("   ❌ Database connection failed")
            print("   💡 Tip: Make sure PostgreSQL is running and database exists")
            return False
            
    except Exception as e:
        print(f"   ❌ Database connection test failed: {e}")
        print("   💡 This is expected if PostgreSQL isn't set up yet")
        return False

def test_chromadb_integration():
    """Test ChromaDB integration"""
    print("\n🧠 Testing ChromaDB Integration...")
    try:
        from backend.database.chromadb_manager import ChromaDBManager
        
        # Initialize ChromaDB
        chroma = ChromaDBManager()
        
        # Get stats
        stats = chroma.get_collection_stats()
        print(f"   ✅ ChromaDB initialized")
        print(f"   📊 Questions in DB: {stats.get('total_questions', 0)}")
        print(f"   📁 Collection: {stats.get('collection_name', 'Unknown')}")
        
        # Test basic operations
        subjects = chroma.get_subjects()
        print(f"   📚 Available subjects: {len(subjects)}")
        if subjects:
            print(f"      Subjects: {', '.join(subjects[:3])}{'...' if len(subjects) > 3 else ''}")
        
        return True
    except Exception as e:
        print(f"   ❌ ChromaDB integration failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def setup_database():
    """Initialize database with schema and tables"""
    print("\n🚀 Setting up Database...")
    try:
        from backend.database.connection import DatabaseInitializer
        
        # Initialize database
        success = DatabaseInitializer.initialize_database()
        if success:
            print("   ✅ Database schema created")
            
            # Seed with test data
            seed_success = DatabaseInitializer.seed_test_data()
            if seed_success:
                print("   ✅ Test data seeded")
            else:
                print("   ⚠️  Test data seeding failed (might already exist)")
            
            return True
        else:
            print("   ❌ Database setup failed")
            return False
            
    except Exception as e:
        print(f"   ❌ Database setup error: {e}")
        import traceback
        traceback.print_exc()
        return False

def migrate_question_banks():
    """Migrate existing question banks to ChromaDB"""
    print("\n📚 Migrating Question Banks to ChromaDB...")
    try:
        from backend.database.chromadb_manager import ChromaDBManager
        from backend.data.question_banks.computer_science import COMPUTER_SCIENCE_BANK, get_cs_questions_by_topic
        from backend.data.question_banks.artificial_intelligence import AI_BANK
        from backend.data.question_banks.data_science import DATA_SCIENCE_BANK
        from backend.core.state import Question, QuestionType, Difficulty
        
        chroma = ChromaDBManager()
        
        # Check current state
        stats_before = chroma.get_collection_stats()
        questions_before = stats_before.get('total_questions', 0)
        
        print(f"   📊 Questions before migration: {questions_before}")
        
        # If we already have questions, skip migration
        if questions_before > 0:
            print("   ✅ Questions already migrated")
            return True
        
        # Migrate Computer Science questions
        print("   📝 Migrating Computer Science questions...")
        cs_topics = list(COMPUTER_SCIENCE_BANK.keys())
        for topic in cs_topics[:2]:  # Migrate first 2 topics for testing
            questions = get_cs_questions_by_topic(topic, QuestionType.MULTIPLE_CHOICE, 5)
            if questions:
                topics = [topic] * len(questions)
                chroma.add_questions_batch(questions, "Computer Science", topics)
        
        # Check results
        stats_after = chroma.get_collection_stats()
        questions_after = stats_after.get('total_questions', 0)
        
        print(f"   ✅ Migration completed: {questions_after} questions in ChromaDB")
        print(f"   📈 Subjects: {list(stats_after.get('subjects', {}).keys())}")
        
        return True
    except Exception as e:
        print(f"   ❌ Question bank migration failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_full_integration():
    """Test full system integration"""
    print("\n🎯 Testing Full System Integration...")
    try:
        from backend.database.chromadb_manager import ChromaDBManager
        from backend.core.state import QuestionType, Difficulty
        
        chroma = ChromaDBManager()
        
        # Test semantic search
        print("   🔍 Testing semantic search...")
        results = chroma.search_questions(
            "data structures array", 
            subject="Computer Science",
            limit=3
        )
        print(f"      Found {len(results)} relevant questions")
        
        # Test criteria-based retrieval
        print("   📋 Testing criteria-based retrieval...")
        mcq_questions = chroma.get_questions_by_criteria(
            subject="Computer Science",
            question_type=QuestionType.MULTIPLE_CHOICE,
            limit=5
        )
        print(f"      Found {len(mcq_questions)} MCQ questions")
        
        # Test existing workflow integration
        print("   🔄 Testing workflow integration...")
        from backend.enhanced_workflow import EnhancedWorkflowManager
        workflow = EnhancedWorkflowManager()
        print("      ✅ Enhanced workflow manager loaded")
        
        return True
    except Exception as e:
        print(f"   ❌ Full integration test failed: {e}")
        return False

def run_all_tests(setup_db=False, migrate=False, full=False):
    """Run all Day 1-2 tests"""
    print("🧪 DAY 1-2 DATABASE FOUNDATION TESTS")
    print("=" * 50)
    
    results = []
    
    # Always test these
    results.append(("Environment Config", test_environment_config()))
    results.append(("Database Models", test_database_models()))
    results.append(("Database Connection", test_database_connection()))
    results.append(("ChromaDB Integration", test_chromadb_integration()))
    
    # Conditional tests
    if setup_db:
        results.append(("Database Setup", setup_database()))
    
    if migrate or full:
        results.append(("Question Bank Migration", migrate_question_banks()))
    
    if full:
        results.append(("Full Integration", test_full_integration()))
    
    # Summary
    print("\n📊 TEST SUMMARY")
    print("=" * 30)
    
    passed = 0
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{test_name:25} {status}")
        if success:
            passed += 1
    
    print(f"\nResult: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED! Day 1-2 foundation is ready!")
    else:
        print("⚠️  Some tests failed. Check PostgreSQL setup and dependencies.")
    
    return passed == total

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Day 1-2 Database Foundation Tests')
    parser.add_argument('--setup-db', action='store_true', help='Initialize database')
    parser.add_argument('--migrate', action='store_true', help='Migrate question banks')
    parser.add_argument('--full', action='store_true', help='Full test including migration')
    
    args = parser.parse_args()
    
    success = run_all_tests(
        setup_db=args.setup_db,
        migrate=args.migrate,
        full=args.full
    )
    
    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()

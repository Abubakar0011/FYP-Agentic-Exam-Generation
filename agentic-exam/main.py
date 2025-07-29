#!/usr/bin/env python3
"""
Agentic Exam System - Main Entry Point
=====================================

This is the main entry point for the Agentic Exam Generation and Management System.

Usage:
    python main.py                    # Start the system
    python main.py --test            # Run tests
    python main.py --generate-exam   # Generate a sample exam
    python main.py --setup-db        # Setup database

Components:
- Backend: AI agents and workflow management
- Frontend: Next.js teacher and student portals (in nextjs-frontend/)
- Database: PostgreSQL + ChromaDB for questions
"""

import sys
import argparse
from pathlib import Path

# Add backend to Python path
sys.path.append(str(Path(__file__).parent / "backend"))

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Agentic Exam System')
    parser.add_argument('--test', action='store_true', help='Run system tests')
    parser.add_argument('--generate-exam', action='store_true', help='Generate sample exam')
    parser.add_argument('--setup-db', action='store_true', help='Setup database')
    parser.add_argument('--start-api', action='store_true', help='Start FastAPI backend')
    
    args = parser.parse_args()
    
    if args.test:
        run_tests()
    elif args.generate_exam:
        generate_sample_exam()
    elif args.setup_db:
        setup_database()
    elif args.start_api:
        start_api_server()
    else:
        print("🎓 Agentic Exam System")
        print("====================")
        print("Use --help to see available options")
        print("\nProject Structure:")
        print("├── backend/          # AI agents and workflow")
        print("├── nextjs-frontend/  # Teacher & Student portals")
        print("├── database/         # Database setup and data")
        print("├── docs/            # Documentation")
        print("└── main.py          # This file")

def run_tests():
    """Run system tests"""
    print("🧪 Running system tests...")
    try:
        from backend.enhanced_workflow import EnhancedWorkflowManager
        from backend.data.question_banks import get_available_subjects
        
        # Test question banks
        subjects = get_available_subjects()
        print(f"✅ Question banks loaded: {subjects}")
        
        # Test workflow manager
        workflow_manager = EnhancedWorkflowManager()
        print("✅ Workflow manager initialized")
        
        print("🎉 All tests passed!")
    except Exception as e:
        print(f"❌ Tests failed: {e}")

def generate_sample_exam():
    """Generate a sample exam"""
    print("📝 Generating sample exam...")
    try:
        from backend.enhanced_workflow import EnhancedWorkflowManager
        from backend.core.state import AgentState
        
        # Create workflow manager
        workflow_manager = EnhancedWorkflowManager()
        
        # Create initial state
        initial_state = AgentState(
            subject="Computer Science",
            topics=["Data Structures", "Algorithms"],
            messages=[],
            questions=[],
            exam_spec=None,
            stage="initial"
        )
        
        print("🚀 Starting exam generation...")
        result = workflow_manager.execute_workflow(initial_state)
        
        if result and hasattr(result, 'composed_exam'):
            print("✅ Sample exam generated successfully!")
            print(f"📄 Check the generated files in the output directory")
        else:
            print("⚠️ Exam generation completed with warnings")
            
    except Exception as e:
        print(f"❌ Exam generation failed: {e}")

def setup_database():
    """Setup database"""
    print("🗄️ Setting up database...")
    print("This will create the database schema and migrate question banks")
    print("(To be implemented in Day 1 of the 10-day plan)")

def start_api_server():
    """Start FastAPI backend server"""
    print("🚀 Starting FastAPI backend server...")
    print("(To be implemented in Day 2 of the 10-day plan)")

if __name__ == "__main__":
    main()

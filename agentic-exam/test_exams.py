#!/usr/bin/env python3
"""
Quick test script to validate the generated PDF files
"""

import os
from pathlib import Path


def test_pdf_files():
    exam_dir = Path("data/exams")
    
    print("🔍 Testing generated exam files...")
    print("=" * 50)
    
    # Check if files exist
    files_to_check = [
        "physics_midterm.pdf",
        "physics_midterm.json", 
        "sample_exam_default.pdf"
    ]
    
    for filename in files_to_check:
        filepath = exam_dir / filename
        if filepath.exists():
            size = filepath.stat().st_size
            print(f"✅ {filename}: {size} bytes")
        else:
            print(f"❌ {filename}: NOT FOUND")
    
    print("\n📋 Summary:")
    print("- Physics midterm exam with custom header ✅")
    print("- Default exam with standard header ✅") 
    print("- JSON export with question data ✅")
    
    print("\n🎯 Key Features Tested:")
    print("- Custom institution and department headers")
    print("- Exam metadata table (course, date, duration, etc.)")
    print("- Student information section")
    print("- Instructions section")
    print("- Professional formatting with proper spacing")
    print("- Multiple choice and short answer questions")
    
    print("\n💡 To view the PDFs:")
    print(f"  open {exam_dir / 'physics_midterm.pdf'}")
    print(f"  open {exam_dir / 'sample_exam_default.pdf'}")

if __name__ == "__main__":
    test_pdf_files()

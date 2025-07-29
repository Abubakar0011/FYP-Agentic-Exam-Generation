import sys
from pathlib import Path
# Add project root to Python path
sys.path.append(str(Path(__file__).parent.parent))

from agents.composer import ExamComposer
from core.state import Question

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
    )
]

# Generate files
composer = ExamComposer()
composer.to_pdf(questions, "sample_exam")  # Creates data/exams/sample_exam.pdf
# Creates data/exams/sample_exam.json
composer.to_json(questions, "sample_exam")

print("✅ Files created in data/exams/")

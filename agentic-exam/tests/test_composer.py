import pytest
from agents.composer import ExamComposer
from core.state import Question
from pathlib import Path
import json


@pytest.fixture
def sample_questions():
    return [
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


def test_pdf_generation(tmp_path, sample_questions):
    composer = ExamComposer(output_dir=tmp_path)
    pdf_path = composer.to_pdf(sample_questions, "test_exam")
    assert pdf_path.exists()
    assert pdf_path.stat().st_size > 0  # Non-empty file


def test_json_export(tmp_path, sample_questions):
    composer = ExamComposer(output_dir=tmp_path)
    json_path = composer.to_json(sample_questions, "test_exam")
    
    with open(json_path) as f:
        data = json.load(f)
    
    assert len(data) == 2
    assert data[0]["text"] == sample_questions[0].text
    assert data[1]["answer"] == sample_questions[1].answer
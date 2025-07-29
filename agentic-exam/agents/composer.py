from core.state import Question
from typing import List
import json
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from pathlib import Path
from datetime import datetime


class ExamComposer:
    def __init__(self, output_dir: str = "data/exams"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _create_exam_header(self, styles, exam_metadata: dict = None):
        """Create a proper exam header with institution details"""
        story = []

        # Default metadata if none provided
        if exam_metadata is None:
            exam_metadata = {
                'institution': 'University of Excellence',
                'department': 'Computer Science Department',
                'course_code': 'CS101',
                'course_name': 'Introduction to Computer Science',
                'exam_type': 'Mid-Term Examination',
                'duration': '2 Hours',
                'total_marks': '100',
                'date': datetime.now().strftime('%B %d, %Y'),
                'semester': 'Fall 2024'
            }

        # Institution header
        header_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=6,
            alignment=TA_CENTER,
            textColor=colors.black
        )

        institution = exam_metadata.get('institution', '')
        story.append(Paragraph(institution, header_style))
        department = exam_metadata.get('department', '')
        story.append(Paragraph(department, styles['Heading2']))
        story.append(Spacer(1, 12))

        # Exam details table
        exam_details = [
            ['Course Code:', exam_metadata.get('course_code', ''),
             'Date:', exam_metadata.get('date', '')],
            ['Course Name:', exam_metadata.get('course_name', ''),
             'Duration:', exam_metadata.get('duration', '')],
            ['Exam Type:', exam_metadata.get('exam_type', ''),
             'Total Marks:', exam_metadata.get('total_marks', '')],
            ['Semester:', exam_metadata.get('semester', ''), '', '']
        ]

        col_widths = [1*inch, 2.5*inch, 1*inch, 1.5*inch]
        table = Table(exam_details, colWidths=col_widths)
        table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            # First column bold
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            # Third column bold
            ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 2),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ]))

        story.append(table)
        story.append(Spacer(1, 20))

        # Instructions
        instructions_style = ParagraphStyle(
            'Instructions',
            parent=styles['Normal'],
            fontSize=10,
            leftIndent=20,
            spaceAfter=6
        )

        story.append(Paragraph('<b>INSTRUCTIONS:</b>', styles['Normal']))
        instruction_1 = '• Answer all questions in the spaces provided'
        story.append(Paragraph(instruction_1, instructions_style))
        story.append(Paragraph('• Write clearly and legibly',
                               instructions_style))
        story.append(Paragraph('• Manage your time effectively',
                               instructions_style))
        instruction_2 = ('• Mobile phones and unauthorized materials '
                         'not allowed')
        story.append(Paragraph(instruction_2, instructions_style))
        story.append(Spacer(1, 20))

        # Student information section
        student_info = [
            ['Student Name: ____________________________',
             'Student ID: ____________________'],
            ['Signature: ________________________________',
             'Date: ______________________']
        ]

        student_table = Table(student_info, colWidths=[3.5*inch, 2.5*inch])
        student_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))

        story.append(student_table)
        story.append(Spacer(1, 30))

        # Horizontal line separator
        story.append(Spacer(1, 10))
        line_style = ParagraphStyle(
            'Line',
            parent=styles['Normal'],
            alignment=TA_CENTER
        )
        story.append(Paragraph('_' * 80, line_style))
        story.append(Spacer(1, 20))

        return story

    def to_pdf(self, questions: List[Question], filename: str,
               exam_metadata: dict = None) -> Path:
        """Generate PDF exam paper with proper header"""
        path = self.output_dir / f"{filename}.pdf"
        doc = SimpleDocTemplate(str(path), pagesize=letter,
                                topMargin=0.5*inch, bottomMargin=0.5*inch,
                                leftMargin=0.75*inch, rightMargin=0.75*inch)
        styles = getSampleStyleSheet()
        story = []

        # Add exam header
        story.extend(self._create_exam_header(styles, exam_metadata))

        # Add questions section
        question_style = ParagraphStyle(
            'Question',
            parent=styles['Normal'],
            fontSize=11,
            spaceAfter=12,
            spaceBefore=6
        )

        for i, q in enumerate(questions, 1):
            # Question number and text
            question_text = f"<b>Question {i}:</b> {q.text}"

            # Add options for multiple choice questions
            if q.options:
                question_text += "<br/><br/>"
                for j, opt in enumerate(q.options):
                    question_text += f"({chr(97+j)}) {opt}<br/>"

            story.append(Paragraph(question_text, question_style))

            # Add answer space
            if not q.options:  # For non-MCQ questions
                story.append(Spacer(1, 6))
                story.append(Paragraph("Answer:", styles['Normal']))
                story.append(Spacer(1, 30))  # Space for writing answer
            else:
                story.append(Spacer(1, 12))

        doc.build(story)
        return path

    def to_json(self, questions: List[Question], filename: str) -> Path:
        """Export exam as JSON with metadata"""
        path = self.output_dir / f"{filename}.json"
        # Changed from dict() to model_dump()
        data = [q.model_dump() for q in questions]
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
        return path

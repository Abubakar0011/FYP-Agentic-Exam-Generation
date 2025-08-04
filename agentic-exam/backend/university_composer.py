#!/usr/bin/env python3
"""
University Exam Composer - Generates properly formatted university exam papers
Supports Part A (MCQ) + Part B (Subjective) format with professional layout
"""

import os
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
import json

from backend.core.state import Question, QuestionType


class UniversityExamComposer:
    """Enhanced composer for university-style examination papers"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
        
    def _setup_custom_styles(self):
        """Setup custom styles for university exam format"""
        # University header style
        self.styles.add(ParagraphStyle(
            name='UniversityHeader',
            parent=self.styles['Heading1'],
            fontSize=16,
            alignment=TA_CENTER,
            spaceAfter=6,
            fontName='Helvetica-Bold'
        ))
        
        # Department style
        self.styles.add(ParagraphStyle(
            name='Department',
            parent=self.styles['Normal'],
            fontSize=12,
            alignment=TA_CENTER,
            spaceAfter=4,
            fontName='Helvetica-Bold'
        ))
        
        # Course info style
        self.styles.add(ParagraphStyle(
            name='CourseInfo',
            parent=self.styles['Normal'],
            fontSize=11,
            alignment=TA_CENTER,
            spaceAfter=12,
            fontName='Helvetica'
        ))
        
        # Part header style
        self.styles.add(ParagraphStyle(
            name='PartHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            alignment=TA_LEFT,
            spaceAfter=8,
            spaceBefore=16,
            fontName='Helvetica-Bold'
        ))
        
        # Question style
        self.styles.add(ParagraphStyle(
            name='Question',
            parent=self.styles['Normal'],
            fontSize=11,
            alignment=TA_LEFT,
            spaceAfter=8,
            spaceBefore=4,
            fontName='Helvetica'
        ))
        
        # MCQ option style
        self.styles.add(ParagraphStyle(
            name='MCQOption',
            parent=self.styles['Normal'],
            fontSize=10,
            alignment=TA_LEFT,
            spaceAfter=2,
            leftIndent=20,
            fontName='Helvetica'
        ))
        
        # Instructions style
        self.styles.add(ParagraphStyle(
            name='Instructions',
            parent=self.styles['Normal'],
            fontSize=10,
            alignment=TA_JUSTIFY,
            spaceAfter=4,
            fontName='Helvetica'
        ))
    
    def compose_university_exam(self, questions: List[Question], exam_params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate university-style exam paper with Part A + Part B format"""
        try:
            # Separate questions by part
            part_a_questions = [q for q in questions if q.metadata.get('part') == 'A']
            part_b_questions = [q for q in questions if q.metadata.get('part') == 'B']
            
            # Create output directory
            output_dir = Path("backend/data/exams")
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate timestamps and filenames
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base_name = f"final_term_cs_{timestamp}"
            
            pdf_path = output_dir / f"{base_name}.pdf"
            json_path = output_dir / f"{base_name}.json"
            answer_key_path = output_dir / f"{base_name}_answer_key.pdf"
            
            # Generate PDF
            self._create_university_pdf(pdf_path, part_a_questions, part_b_questions, exam_params)
            
            # Generate JSON
            self._create_exam_json(json_path, questions, exam_params)
            
            # Generate Answer Key
            self._create_answer_key_pdf(answer_key_path, part_a_questions, part_b_questions, exam_params)
            
            result = {
                'success': True,
                'pdf_path': str(pdf_path),
                'json_path': str(json_path),
                'answer_key_path': str(answer_key_path),
                'part_a_count': len(part_a_questions),
                'part_b_count': len(part_b_questions),
                'total_marks': exam_params.get('total_marks', 100)
            }
            
            logging.info(f"University exam generated successfully: {len(questions)} questions")
            return result
            
        except Exception as e:
            logging.error(f"University exam generation failed: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def _create_university_pdf(self, pdf_path: Path, part_a: List[Question], part_b: List[Question], params: Dict):
        """Create the main exam PDF with university format"""
        doc = SimpleDocTemplate(
            str(pdf_path),
            pagesize=A4,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=1*inch,
            bottomMargin=0.75*inch
        )
        
        story = []
        
        # Enhanced University Header with Dynamic Institution
        story.append(Paragraph(params.get('institution', 'University Name'), 
                              self.styles['UniversityHeader']))
        story.append(Paragraph(params.get('department', 'Department Name'), 
                              self.styles['Department']))
        story.append(Spacer(1, 16))
        
        # Student Information Section (Enhanced Format)
        student_data = [
            ['Student Name:', '_' * 40, 'Roll Number:', '_' * 20],
            ['Class:', '_' * 20, 'Section:', '_' * 20],
            ['Date:', '_' * 20, 'Signature:', '_' * 20]
        ]
        
        student_table = Table(student_data, colWidths=[1.2*inch, 2.2*inch, 1.2*inch, 1.6*inch])
        student_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('BACKGROUND', (2, 0), (2, -1), colors.lightgrey),
        ]))
        
        story.append(student_table)
        story.append(Spacer(1, 16))
        
        # Course Information Table
        course_data = [
            ['Course Code:', params.get('course_code', 'COURSE-101'), 'Course Title:', params.get('course_title', 'Course Title')],
            ['Exam Type:', params.get('exam_type', 'Final Term'), 'Semester:', params.get('semester', 'Fall 2024')],
            ['Duration:', f"{params.get('duration', 180)} minutes", 'Total Marks:', f"{params.get('total_marks', 100)} marks"]
        ]
        
        course_table = Table(course_data, colWidths=[1.2*inch, 1.8*inch, 1.2*inch, 1.8*inch])
        course_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('BACKGROUND', (2, 0), (2, -1), colors.lightgrey),
        ]))
        
        story.append(course_table)
        story.append(Spacer(1, 16))
        
        # Instructions Section
        story.append(Paragraph('<b>INSTRUCTIONS:</b>', self.styles['PartHeader']))
        
        for instruction in params.get('instructions', []):
            story.append(Paragraph(f"• {instruction}", self.styles['Instructions']))
        
        story.append(Spacer(1, 16))
        
        # Part A - Multiple Choice Questions
        story.append(Paragraph('<b>PART A - Multiple Choice Questions</b>', self.styles['PartHeader']))
        story.append(Paragraph(f'<b>({params.get("part_a_marks", 20)} Marks)</b>', self.styles['Instructions']))
        story.append(Paragraph(params.get('special_instructions', {}).get('part_a', 
            'Choose the most appropriate answer for each question. Each question carries 2 marks.'), 
            self.styles['Instructions']))
        story.append(Spacer(1, 12))
        
        # Add Part A questions
        for i, question in enumerate(part_a, 1):
            # Question text
            story.append(Paragraph(f'<b>Q{i}.</b> {question.text}', self.styles['Question']))
            
            # MCQ options if available
            if question.options:
                for j, option in enumerate(question.options):
                    option_letter = chr(65 + j)  # A, B, C, D
                    story.append(Paragraph(f'({option_letter}) {option}', self.styles['MCQOption']))
            
            story.append(Spacer(1, 8))
        
        # Page break before Part B
        story.append(PageBreak())
        
        # Part B - Subjective Questions
        story.append(Paragraph('<b>PART B - Subjective Questions</b>', self.styles['PartHeader']))
        story.append(Paragraph(f'<b>({params.get("part_b_marks", 80)} Marks)</b>', self.styles['Instructions']))
        story.append(Paragraph(params.get('special_instructions', {}).get('part_b', 
            'Answer any EIGHT questions. All questions carry equal marks (10 marks each).'), 
            self.styles['Instructions']))
        story.append(Spacer(1, 12))
        
        # Add Part B questions
        for i, question in enumerate(part_b, 1):
            story.append(Paragraph(f'<b>Q{i}.</b> {question.text} <b>[{question.marks} marks]</b>', 
                                 self.styles['Question']))
            story.append(Spacer(1, 16))  # Space for answers
        
        # Build PDF
        doc.build(story)
        
    def _create_answer_key_pdf(self, pdf_path: Path, part_a: List[Question], part_b: List[Question], params: Dict):
        """Create answer key PDF"""
        doc = SimpleDocTemplate(
            str(pdf_path),
            pagesize=A4,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=1*inch,
            bottomMargin=0.75*inch
        )
        
        story = []
        
        # Header
        story.append(Paragraph('ANSWER KEY', self.styles['UniversityHeader']))
        story.append(Paragraph(params.get('course_code', 'CS-201') + ' - ' + params.get('exam_type', 'Final Term'), 
                              self.styles['Department']))
        story.append(Spacer(1, 20))
        
        # Part A Answers
        story.append(Paragraph('<b>PART A - Multiple Choice Questions</b>', self.styles['PartHeader']))
        
        for i, question in enumerate(part_a, 1):
            # Find correct option letter
            correct_option = 'N/A'
            if question.options and question.answer:
                try:
                    option_index = question.options.index(question.answer)
                    correct_option = chr(65 + option_index)  # A, B, C, D
                except ValueError:
                    correct_option = question.answer
            
            story.append(Paragraph(f'<b>Q{i}:</b> {correct_option}', self.styles['Question']))
        
        story.append(Spacer(1, 20))
        
        # Part B Answer Guidelines
        story.append(Paragraph('<b>PART B - Subjective Questions (Answer Guidelines)</b>', self.styles['PartHeader']))
        
        for i, question in enumerate(part_b, 1):
            story.append(Paragraph(f'<b>Q{i}:</b> {question.text[:100]}...', self.styles['Question']))
            
            # Add key points if available
            if 'expected_points' in question.metadata:
                story.append(Paragraph('<b>Key Points:</b>', self.styles['Instructions']))
                for point in question.metadata['expected_points']:
                    story.append(Paragraph(f'• {point}', self.styles['MCQOption']))
            
            # Add sample answer if available
            if question.answer:
                story.append(Paragraph(f'<b>Sample Answer:</b> {question.answer[:200]}...', 
                                     self.styles['Instructions']))
            
            story.append(Spacer(1, 12))
        
        doc.build(story)
    
    def _create_exam_json(self, json_path: Path, questions: List[Question], params: Dict):
        """Create JSON representation of the exam"""
        exam_data = {
            'exam_info': params,
            'generation_timestamp': datetime.now().isoformat(),
            'questions': []
        }
        
        for question in questions:
            q_data = {
                'id': question.id,
                'text': question.text,
                'type': question.type.value if hasattr(question.type, 'value') else str(question.type),
                'difficulty': question.difficulty.value if hasattr(question.difficulty, 'value') else str(question.difficulty),
                'marks': question.marks,
                'part': question.metadata.get('part', 'Unknown'),
                'answer': question.answer,
                'options': question.options,
                'metadata': question.metadata
            }
            exam_data['questions'].append(q_data)
        
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(exam_data, f, indent=2, ensure_ascii=False)


# For backward compatibility
ExamComposer = UniversityExamComposer

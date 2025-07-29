from backend.core.state import Question, ExamSpec
from typing import List, Dict, Any, Optional
import json
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, PageBreak)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from pathlib import Path
from datetime import datetime
import logging
from collections import defaultdict


class EnhancedExamComposer:
    """Enhanced intelligent exam composer with adaptive formatting and memory"""
    
    def __init__(self, output_dir: str = "backend/data/exams"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Composition history and analytics
        self.composition_history = []
        self.format_preferences = {}
        self.quality_analytics = defaultdict(list)
        
        # Layout configurations
        self.layout_configs = {
            "standard": {"margins": 0.75, "spacing": 12, "font_size": 11},
            "compact": {"margins": 0.5, "spacing": 8, "font_size": 10},
            "expanded": {"margins": 1.0, "spacing": 16, "font_size": 12}
        }
        
        self.current_layout = "standard"
        
        logging.info("Enhanced Exam Composer initialized with adaptive formatting")

    def compose_exam(
        self,
        questions: List[Question],
        spec: ExamSpec,
        exam_metadata: Optional[Dict[str, Any]] = None,
        format_options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Path]:
        """Enhanced composition with intelligent formatting and quality control"""
        try:
            logging.info(f"Starting enhanced composition: {len(questions)} questions")
            
            # Analyze composition requirements
            composition_plan = self._analyze_composition_requirements(
                questions, spec, exam_metadata, format_options
            )
            
            # Optimize question ordering
            optimized_questions = self._optimize_question_ordering(questions, spec)
            
            # Generate enhanced metadata
            enhanced_metadata = self._generate_enhanced_metadata(
                spec, optimized_questions, exam_metadata
            )
            
            # Create outputs with intelligent formatting
            outputs = {}
            
            # Generate PDF with adaptive layout
            pdf_path = self._create_enhanced_pdf(
                optimized_questions, enhanced_metadata, composition_plan
            )
            outputs["pdf"] = pdf_path
            
            # Generate enhanced JSON with analytics
            json_path = self._create_enhanced_json(
                optimized_questions, enhanced_metadata, composition_plan
            )
            outputs["json"] = json_path
            
            # Generate answer key
            answer_key_path = self._create_answer_key(
                optimized_questions, enhanced_metadata
            )
            outputs["answer_key"] = answer_key_path
            
            # Store composition analytics
            self._store_composition_analytics(outputs, composition_plan, spec)
            
            logging.info(f"Enhanced composition complete: {len(outputs)} files generated")
            return outputs
            
        except Exception as e:
            logging.error(f"Enhanced composition failed: {str(e)}")
            # Fallback to basic composition
            return self._fallback_composition(questions, spec, exam_metadata)
    
    def _analyze_composition_requirements(
        self, 
        questions: List[Question], 
        spec: ExamSpec,
        metadata: Dict,
        format_options: Dict
    ) -> Dict:
        """Analyze requirements for optimal composition"""
        
        # Question type analysis
        question_analysis = self._analyze_question_distribution(questions)
        
        # Determine optimal layout
        optimal_layout = self._determine_optimal_layout(questions, spec, format_options)
        
        # Calculate timing and spacing
        timing_analysis = self._analyze_timing_requirements(questions, spec)
        
        # Quality assessment
        quality_metrics = self._assess_composition_quality(questions)
        
        plan = {
            "layout_config": optimal_layout,
            "question_analysis": question_analysis,
            "timing_analysis": timing_analysis,
            "quality_metrics": quality_metrics,
            "format_preferences": format_options or {},
            "adaptive_spacing": self._calculate_adaptive_spacing(questions),
            "page_organization": self._plan_page_organization(questions)
        }
        
        return plan
    
    def _optimize_question_ordering(self, questions: List[Question], spec: ExamSpec) -> List[Question]:
        """Optimize question ordering for better exam flow"""
        
        # Create ordering strategy based on best practices
        ordered = questions.copy()
        
        # Strategy 1: Start with easier questions to build confidence
        ordered.sort(key=lambda q: (
            self._get_difficulty_weight(q.difficulty),
            self._get_complexity_score(q),
            -self._get_confidence_score(q)
        ))
        
        # Strategy 2: Group similar question types together
        type_groups = defaultdict(list)
        for q in ordered:
            type_groups[q.type].append(q)
        
        # Reassemble with good flow
        final_order = []
        for q_type, group in type_groups.items():
            # Sort within type by difficulty
            group.sort(key=lambda q: self._get_difficulty_weight(q.difficulty))
            final_order.extend(group)
        
        # Add ordering metadata
        for i, question in enumerate(final_order):
            question.metadata["display_order"] = i + 1
            question.metadata["ordering_strategy"] = "difficulty_progressive"
        
        return final_order
    
    def _generate_enhanced_metadata(
        self,
        spec: ExamSpec,
        questions: List[Question],
        base_metadata: Dict
    ) -> Dict:
        """Generate comprehensive exam metadata"""
        
        # Base metadata with intelligent defaults
        metadata = {
            'institution': 'University of Excellence',
            'department': 'Computer Science Department',
            'course_code': 'CS101',
            'course_name': 'Introduction to Computer Science',
            'exam_type': 'Mid-Term Examination',
            'duration': '2 Hours',  # Default duration
            'total_marks': str(len(questions) * 10),  # 10 marks per question
            'date': datetime.now().strftime('%B %d, %Y'),
            'semester': 'Fall 2024',
            'academic_year': datetime.now().strftime('%Y'),
        }
        
        # Override with provided metadata
        if base_metadata:
            metadata.update(base_metadata)
        
        # Add intelligent enhancements
        metadata.update({
            'subject': spec.subject,
            'topics_covered': ', '.join(spec.topics),
            'question_count': len(questions),
            'question_types': ', '.join([qt.value for qt in spec.question_types]),
            'generated_timestamp': datetime.now().isoformat(),
            'difficulty_distribution': self._get_difficulty_distribution(questions),
            'estimated_completion_time': self._estimate_completion_time(questions),
            'exam_version': f"v{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            'quality_score': self._calculate_overall_quality(questions)
        })
        
        return metadata
    
    def _create_enhanced_pdf(
        self,
        questions: List[Question],
        metadata: Dict,
        plan: Dict
    ) -> Path:
        """Create enhanced PDF with adaptive formatting"""
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{metadata.get('course_code', 'exam')}_{timestamp}"
        path = self.output_dir / f"{filename}.pdf"
        
        # Configure layout based on plan
        layout = plan["layout_config"]
        margin = layout["margins"] * inch
        
        doc = SimpleDocTemplate(
            str(path),
            pagesize=letter,
            topMargin=margin,
            bottomMargin=margin,
            leftMargin=margin,
            rightMargin=margin
        )
        
        styles = self._create_enhanced_styles(layout)
        story = []
        
        # Enhanced header with branding
        story.extend(self._create_professional_header(styles, metadata))
        
        # Add questions with adaptive formatting
        story.extend(self._create_enhanced_questions_section(
            questions, styles, plan
        ))
        
        # Add footer with metadata
        story.extend(self._create_professional_footer(styles, metadata))
        
        doc.build(story)
        
        # Add PDF metadata
        self._add_pdf_metadata(path, metadata)
        
        return path
    
    def _create_enhanced_json(
        self,
        questions: List[Question],
        metadata: Dict,
        plan: Dict
    ) -> Path:
        """Create enhanced JSON with comprehensive analytics"""
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{metadata.get('course_code', 'exam')}_{timestamp}"
        path = self.output_dir / f"{filename}.json"
        
        # Enhanced JSON structure
        exam_data = {
            "metadata": metadata,
            "composition_plan": plan,
            "questions": [self._enhance_question_data(q) for q in questions],
            "analytics": {
                "total_questions": len(questions),
                "difficulty_breakdown": self._get_difficulty_breakdown(questions),
                "type_breakdown": self._get_type_breakdown(questions),
                "topic_coverage": self._get_topic_coverage(questions),
                "quality_metrics": plan["quality_metrics"],
                "estimated_grading_time": self._estimate_grading_time(questions)
            },
            "export_info": {
                "generated_at": datetime.now().isoformat(),
                "format_version": "2.0",
                "composer_version": "enhanced_1.0"
            }
        }
        
        with open(path, "w") as f:
            json.dump(exam_data, f, indent=2, default=str)
        
        return path
    
    def _create_answer_key(self, questions: List[Question], metadata: Dict) -> Path:
        """Create comprehensive answer key"""
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{metadata.get('course_code', 'exam')}_{timestamp}_answer_key"
        path = self.output_dir / f"{filename}.pdf"
        
        doc = SimpleDocTemplate(str(path), pagesize=letter)
        styles = getSampleStyleSheet()
        story = []
        
        # Answer key header
        title_style = ParagraphStyle(
            'AnswerKeyTitle',
            parent=styles['Title'],
            fontSize=16,
            spaceAfter=20,
            alignment=TA_CENTER
        )
        
        story.append(Paragraph("ANSWER KEY", title_style))
        story.append(Paragraph(f"Course: {metadata.get('course_name', 'N/A')}", styles['Normal']))
        story.append(Paragraph(f"Exam: {metadata.get('exam_type', 'N/A')}", styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Answer table
        answer_data = [["Question", "Correct Answer", "Type", "Points"]]
        
        for i, q in enumerate(questions, 1):
            answer_data.append([
                str(i),
                str(q.answer),
                q.type.value,
                "10"  # Default points
            ])
        
        answer_table = Table(answer_data, colWidths=[1*inch, 3*inch, 1.5*inch, 1*inch])
        answer_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(answer_table)
        doc.build(story)
        
        return path
    
    # Helper methods
    def _create_enhanced_styles(self, layout: Dict) -> Dict:
        """Create enhanced style definitions"""
        styles = getSampleStyleSheet()
        
        # Custom styles based on layout config
        font_size = layout["font_size"]
        spacing = layout["spacing"]
        
        styles.add(ParagraphStyle(
            'QuestionText',
            parent=styles['Normal'],
            fontSize=font_size,
            spaceAfter=spacing,
            spaceBefore=6,
            leftIndent=0
        ))
        
        styles.add(ParagraphStyle(
            'OptionText',
            parent=styles['Normal'],
            fontSize=font_size - 1,
            leftIndent=20,
            spaceAfter=4
        ))
        
        return styles
    
    def _create_professional_header(self, styles, metadata: Dict) -> List:
        """Create compact professional exam header"""
        story = []
        
        # Institution branding - compact
        header_style = ParagraphStyle(
            'InstitutionHeader',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=4,
            spaceBefore=0,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        )
        
        dept_style = ParagraphStyle(
            'DepartmentHeader',
            parent=styles['Heading2'],
            fontSize=12,
            spaceAfter=6,
            spaceBefore=0,
            alignment=TA_CENTER
        )
        
        story.append(Paragraph(metadata.get('institution', ''), header_style))
        story.append(Paragraph(metadata.get('department', ''), dept_style))
        story.append(Spacer(1, 8))  # Reduced spacing
        
        # Compact exam information table
        exam_info = [
            ['Course:', f"{metadata.get('course_code', '')} - {metadata.get('course_name', '')}"],
            ['Exam Type:', metadata.get('exam_type', '')],
            ['Date:', metadata.get('date', '')],
            ['Duration:', metadata.get('duration', '')],
            ['Total Marks:', metadata.get('total_marks', '')],
        ]
        
        info_table = Table(exam_info, colWidths=[1.2*inch, 4*inch])
        info_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 4),
            ('RIGHTPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 2),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ]))
        
        story.append(info_table)
        story.append(Spacer(1, 12))  # Reduced spacing
        
        return story
    
    def _create_enhanced_questions_section(self, questions: List[Question], styles, plan: Dict) -> List:
        """Create enhanced questions section with adaptive formatting"""
        story = []
        
        for i, q in enumerate(questions, 1):
            # Question header with enhanced formatting
            question_text = f"<b>Question {i}:</b> {q.text}"
            story.append(Paragraph(question_text, styles['QuestionText']))
            
            # Handle options with better formatting
            if q.options:
                story.append(Spacer(1, 6))
                for j, opt in enumerate(q.options):
                    option_text = f"<b>{chr(65+j)})</b> {opt}"
                    story.append(Paragraph(option_text, styles['OptionText']))
                story.append(Spacer(1, 12))
            else:
                # Enhanced answer space for written questions
                story.append(Spacer(1, 8))
                story.append(Paragraph("<b>Answer:</b>", styles['Normal']))
                story.append(Spacer(1, 40))  # Space for writing
            
            # Add page break for long exams
            if i % 5 == 0 and i < len(questions):
                story.append(PageBreak())
        
        return story
    
    def _create_professional_footer(self, styles, metadata: Dict) -> List:
        """Create professional footer"""
        story = []
        
        story.append(Spacer(1, 30))
        
        footer_text = f"Generated on {metadata.get('date', '')} | Version {metadata.get('exam_version', '1.0')}"
        footer_style = ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=8,
            alignment=TA_CENTER,
            textColor=colors.grey
        )
        
        story.append(Paragraph(footer_text, footer_style))
        
        return story
    
    # Quality and analytics methods
    def _get_difficulty_weight(self, difficulty) -> int:
        """Get numeric weight for difficulty ordering"""
        weights = {"EASY": 1, "MEDIUM": 2, "HARD": 3}
        return weights.get(difficulty.value if hasattr(difficulty, 'value') else str(difficulty), 2)
    
    def _get_complexity_score(self, question: Question) -> float:
        """Calculate question complexity score"""
        # Simple implementation - can be enhanced
        base_score = len(question.text) / 100
        if question.options:
            base_score += len(question.options) * 0.1
        return base_score
    
    def _get_confidence_score(self, question: Question) -> float:
        """Get confidence score for question quality"""
        return question.metadata.get("quality_score", 7.0)
    
    def _fallback_composition(self, questions: List[Question], spec: ExamSpec, metadata: Dict) -> Dict[str, Path]:
        """Fallback to basic composition if enhanced fails"""
        logging.warning("Using fallback composition")
        
        # Simple timestamp-based composition
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"fallback_exam_{timestamp}"
        
        # Create simplified PDF using ReportLab directly
        pdf_path = self.output_dir / f"{filename}.pdf"
        from reportlab.platypus import SimpleDocTemplate
        from reportlab.lib.pagesizes import letter
        
        doc = SimpleDocTemplate(str(pdf_path), pagesize=letter)
        styles = self._create_enhanced_styles(self.layout_configs["standard"])
        story = []
        
        # Simple header
        if metadata:
            story.extend(self._create_professional_header(styles, metadata))
        
        # Simple questions
        for i, q in enumerate(questions, 1):
            story.append(Paragraph(f"<b>Question {i}:</b> {q.text}", styles['QuestionText']))
            if q.options:
                for j, opt in enumerate(q.options):
                    story.append(Paragraph(f"  {chr(65+j)}) {opt}", styles['OptionText']))
            story.append(Spacer(1, 12))
        
        doc.build(story)
        
        # Create JSON
        json_path = self.output_dir / f"{filename}.json"
        with open(json_path, "w") as f:
            json.dump([q.model_dump() for q in questions], f, indent=2)
        
        return {"pdf": pdf_path, "json": json_path}
    
    # Placeholder methods for additional enhancements
    def _analyze_question_distribution(self, questions): return {}
    def _determine_optimal_layout(self, questions, spec, options): return self.layout_configs["standard"]
    def _analyze_timing_requirements(self, questions, spec): return {}
    def _assess_composition_quality(self, questions): return {}
    def _calculate_adaptive_spacing(self, questions): return {}
    def _plan_page_organization(self, questions): return {}
    def _get_difficulty_distribution(self, questions): return {}
    def _estimate_completion_time(self, questions): return "120 minutes"
    def _calculate_overall_quality(self, questions): return 8.5
    def _add_pdf_metadata(self, path, metadata): pass
    def _enhance_question_data(self, question): return question.model_dump()
    def _get_difficulty_breakdown(self, questions): return {}
    def _get_type_breakdown(self, questions): return {}
    def _get_topic_coverage(self, questions): return {}
    def _estimate_grading_time(self, questions): return "30 minutes"
    def _store_composition_analytics(self, outputs, plan, spec): pass


# Maintain backward compatibility
class ExamComposer(EnhancedExamComposer):
    """Backward compatibility wrapper"""
    
    def to_pdf(self, questions: List[Question], filename: str, exam_metadata: dict = None) -> Path:
        """Legacy PDF generation method"""
        spec = ExamSpec(
            subject="Unknown",
            topics=["General"],
            total_questions=len(questions),
            question_types=[],
            time_limit=120
        )
        
        outputs = self.compose_exam(questions, spec, exam_metadata)
        return outputs["pdf"]
    
    def to_json(self, questions: List[Question], filename: str) -> Path:
        """Legacy JSON generation method"""
        spec = ExamSpec(
            subject="Unknown",
            topics=["General"],
            total_questions=len(questions),
            question_types=[],
            time_limit=120
        )
        
        outputs = self.compose_exam(questions, spec)
        return outputs["json"]

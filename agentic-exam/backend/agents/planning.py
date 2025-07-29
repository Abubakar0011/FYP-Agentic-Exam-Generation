from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from backend.core.state import ExamSpec, QuestionType, Difficulty
import logging
from typing import Optional, List
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()


class PlanningAgent:
    """Simple Planning Agent focused on exam structure and CS prioritization"""
    
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4-turbo", temperature=0.3)
        self.parser = JsonOutputParser()
        
        # Simple planning history
        self.planning_history = []
        
        # Simple planning prompt
        self.planning_prompt = ChatPromptTemplate.from_template("""
        Create an exam specification for:
        
        Subject: {subject}
        Topics: {topics}
        Exam Type: {exam_type}
        Level: {level}
        Duration: {duration} minutes
        
        Focus: {focus_notes}
        
        Provide a JSON response with:
        {{
            "question_types": ["Multiple Choice", "Short Answer"],
            "difficulty_distribution": {{"Easy": 0.3, "Medium": 0.5, "Hard": 0.2}},
            "total_questions": 20,
            "cognitive_levels": {{"Knowledge": 0.3, "Application": 0.4, "Analysis": 0.3}}
        }}
        """)
        
        logging.info("Simple PlanningAgent initialized")
    
    def _get_subject_priority(self, subject: str) -> str:
        """Enhanced CS priority check"""
        cs_keywords = [
            "computer", "programming", "software", "algorithm",
            "coding", "development", "engineering", "technology",
            "database", "network", "security", "artificial",
            "machine learning", "data science", "web development"
        ]
        if any(keyword in subject.lower() for keyword in cs_keywords):
            return "HIGH_PRIORITY"
        return "STANDARD_PRIORITY"
    
    def _get_focus_notes(self, subject: str) -> str:
        """Simple focus guidance"""
        if self._get_subject_priority(subject) == "HIGH_PRIORITY":
            return "Computer Science focus: Emphasize practical programming and problem-solving"
        return "Standard educational approach with balanced question types"

    def run(self, subject: str, topics: List[str], exam_type: str = "Midterm", 
            level: str = "Undergraduate", duration: int = 120) -> Optional[ExamSpec]:
        """Simple planning focused on exam structure"""
        try:
            # Get focus notes based on subject
            focus_notes = self._get_focus_notes(subject)
            
            # Calculate appropriate question count
            suggested_questions = max(10, min(50, duration // 3))
            
            # Simple planning
            chain = self.planning_prompt | self.llm | self.parser
            raw_output = chain.invoke({
                "subject": subject,
                "topics": ", ".join(topics),
                "exam_type": exam_type,
                "level": level,
                "duration": duration,
                "focus_notes": focus_notes
            })
            
            # Create ExamSpec
            exam_spec = ExamSpec(
                subject=subject,
                topics=topics,
                question_types=[QuestionType(qt) for qt in raw_output["question_types"]],
                difficulty_distribution={
                    Difficulty(k): v for k, v in raw_output["difficulty_distribution"].items()
                },
                total_questions=min(raw_output["total_questions"], suggested_questions)
            )
            
            # Store simple planning history
            self.planning_history.append({
                "timestamp": datetime.now().isoformat(),
                "subject": subject,
                "topics": topics,
                "outcome": f"Generated {exam_spec.total_questions} questions"
            })
            
            # Keep history manageable
            if len(self.planning_history) > 10:
                self.planning_history = self.planning_history[-10:]
            
            logging.info(f"Planning completed for {subject}: {exam_spec.total_questions} questions")
            return exam_spec
            
        except Exception as e:
            logging.error(f"Planning failed for {subject}: {e}")
            # Simple fallback
            return ExamSpec(
                subject=subject,
                topics=topics,
                question_types=[QuestionType.MULTIPLE_CHOICE, QuestionType.SHORT_ANSWER],
                difficulty_distribution={
                    Difficulty.EASY: 0.3,
                    Difficulty.MEDIUM: 0.5,
                    Difficulty.HARD: 0.2
                },
                total_questions=20
            )

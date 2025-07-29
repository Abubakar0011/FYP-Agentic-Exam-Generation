from langchain_openai import ChatOpenAI
from backend.core.state import Question
from typing import Dict, List
import logging
from dotenv import load_dotenv

load_dotenv()


class FeedbackAgent:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4-turbo", temperature=0.5)
    
    def generate_feedback(
        self,
        questions: List[Question],
        grades: Dict[str, float]  # {question_id: score}
    ) -> Dict[str, str]:  # {question_id: feedback}
        feedback = {}
        for q in questions:
            if grades.get(q.id, 0) < 0.7:  # Only provide feedback for low scores
                feedback[q.id] = self._generate_single_feedback(q, grades[q.id])
        return feedback
    
    def _generate_single_feedback(self, question: Question, score: float) -> str:
        prompt = f"""
        Question: {question.text}
        Model Answer: {question.answer}
        Student Score: {score:.2f}/1.0
        
        Generate 1-2 sentences of constructive feedback. Focus on:
        - What was missing/incorrect
        - How to improve
        """
        try:
            return self.llm.invoke(prompt).content
        except Exception as e:
            logging.error(f"Feedback failed for Q{question.id}: {str(e)}")
            return "Review this topic further."

from langchain_groq import ChatGroq
from backend.core.state import Question
from typing import Dict
import logging
from dotenv import load_dotenv

load_dotenv()


class GradingAgent:
    def __init__(self):
        # Use valid Groq model - try 'mixtral-8x7b-32768' or 'llama2-70b-4096'
        self.llm = ChatGroq(model="llama3-70b-8192", temperature=0)
    
    def grade_answers(
        self,
        questions: list[Question],
        student_answers: Dict[str, str]
    ) -> Dict[str, float]:
        return {
            q.id: self._grade_single(q, student_answers.get(q.id, ""))
            for q in questions
        }
    
    def _grade_single(self, question: Question, answer: str) -> float:
        prompt = f"""
        [GRADING INSTRUCTIONS]
        Question: {question.text}
        Model Answer: {question.answer}
        Student Answer: {answer}
        
        Score the answer 0.0-1.0 (1.0=perfect). Return ONLY the number.
        """
        try:
            response = self.llm.invoke(prompt)
            return float(response.content.strip())
        except ValueError:
            # Handle case where response isn't a number
            return 0.0
        except Exception as e:
            logging.error(f"Grading failed for Q{question.id}: {str(e)}")
            return 0.0

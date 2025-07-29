from langchain_groq import ChatGroq
from core.state import Question, QuestionType, Difficulty
from typing import Optional
import logging
import re
from dotenv import load_dotenv

load_dotenv()


class QuestionGenerator:
    """Generates exam questions using Groq's Llama3 with strict output control"""
    
    def __init__(self):
        self.llm = ChatGroq(
            model="llama3-8b-8192",
            temperature=0.7,
            max_tokens=500
        )
        self.mcq_pattern = re.compile(
            r"Question:\s*(?P<text>.+?)\n"
            r"Options:\s*A\)\s*(?P<opt1>.+?)\s*B\)\s*(?P<opt2>.+?)\s*"
            r"C\)\s*(?P<opt3>.+?)\s*D\)\s*(?P<opt4>.+?)\n"
            r"Answer:\s*(?P<answer>[A-D])",
            re.DOTALL
        )
    
    def generate(
        self,
        topic: str,
        q_type: QuestionType,
        difficulty: Difficulty
    ) -> Optional[Question]:
        try:
            prompt = self._build_prompt(topic, q_type, difficulty)
            response = self.llm.invoke(prompt).content

            # Add debug logging
            logging.debug(f"LLM Response:\n{response}")

            return self._parse_response(response, q_type, difficulty)
        except Exception as e:
            logging.error(f"Question generation failed: {str(e)}")
            logging.error(f"Model used: {self.llm.model_name}")
            return None

    def _build_prompt(self, topic: str, q_type: QuestionType, difficulty: Difficulty) -> str:
        base = f"Generate a {difficulty.value} {q_type.value} question about {topic}.\n"
        
        if q_type == QuestionType.MULTIPLE_CHOICE:
            return (base +
                    "Format EXACTLY as:\n"
                    "Question: [Your question]\n"
                    "Options:\n"
                    "A) [Option 1]\nB) [Option 2]\nC) [Option 3]\nD) [Option 4]\n"
                    "Answer: [Correct letter A-D]")
        
        elif q_type == QuestionType.TRUE_FALSE:
            return (base +
                    "Format EXACTLY as:\n"
                    "Statement: [Your statement]\n"
                    "Answer: [True/False]")
        
        elif q_type == QuestionType.NUMERICAL:
            return (base +
                    "Format EXACTLY as:\n"
                    "Problem: [Numerical problem with clear question]\n"
                    "Answer: [Only the numerical value]\n\n"
                    "Example:\n"
                    "Problem: What is 2+2?\n"
                    "Answer: 4\n\n"
                    "Another Example:\n"
                    "Problem: Calculate the molar mass of water (H₂O)\n"
                    "Answer: 18.015")
        
        elif q_type == QuestionType.DIAGRAMMATIC:
            return (base +
                    "Format EXACTLY as:\n"
                    "Description: [Describe the diagram]\n"
                    "Answer: [Explanation of diagram elements]")
        
        else:  # SHORT_ANSWER/LONG_ANSWER
            return (base +
                    "Format EXACTLY as:\n"
                    "Question: [Your question]\n"
                    "Answer: [Detailed answer]")
        
    def _parse_response(self, text: str, q_type: QuestionType, difficulty: Difficulty) -> Question:
        if q_type == QuestionType.MULTIPLE_CHOICE:
            match = self.mcq_pattern.search(text)
            if not match:
                raise ValueError("Invalid MCQ format")
            
            options = [
                match.group("opt1"),
                match.group("opt2"), 
                match.group("opt3"),
                match.group("opt4")
            ]
            answer_idx = ord(match.group("answer").upper()) - ord('A')
            
            return Question(
                text=match.group("text"),
                type=q_type,
                difficulty=difficulty,
                answer=options[answer_idx],
                options=options
            )
        if q_type == QuestionType.TRUE_FALSE:
            match = re.search(r"Statement:\s*(?P<text>.+?)\nAnswer:\s*(?P<answer>True|False)", text, re.IGNORECASE)
            if not match:
                raise ValueError("Invalid True/False format")
            return Question(
                text=match.group("text"),
                type=q_type,
                difficulty=difficulty,
                answer=match.group("answer").capitalize()
            )
        elif q_type == QuestionType.NUMERICAL:
            # More robust pattern that handles different spacings and formats
            match = re.search(
                r"Problem:\s*(?P<text>.+?)\nAnswer:\s*(?P<answer>[\d\.eE+-]+)",  # Matches numbers with decimals, scientific notation
                text,
                re.IGNORECASE | re.DOTALL
            )
            if not match:
                raise ValueError(f"Invalid Numerical format in response: {text[:200]}...")  # Truncate long responses
            return Question(
                text=match.group("text").strip(),
                type=q_type,
                difficulty=difficulty,
                answer=match.group("answer").strip()
            )

        elif q_type == QuestionType.DIAGRAMMATIC:
            match = re.search(r"Description:\s*(?P<text>.+?)\nAnswer:\s*(?P<answer>.+)", text)
            if not match:
                raise ValueError("Invalid Diagrammatic format")
            return Question(
                text=match.group("text"),
                type=q_type,
                difficulty=difficulty,
                answer=match.group("answer").strip()
            )
        else:  # SHORT_ANSWER/LONG_ANSWER
            # Parse short/long answer questions
            parts = re.split(r"Question:\s*|\nAnswer:\s*", text)
            if len(parts) < 3:
                raise ValueError("Invalid question format")
                
            return Question(
                text=parts[1].strip(),
                type=q_type,
                difficulty=difficulty,
                answer=parts[2].strip()
            )

from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from core.state import ExamSpec, QuestionType
import logging
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class PlanningAgent:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4-turbo", temperature=0.3)
        self.parser = JsonOutputParser()  # Regular JSON parser first
        
        self.prompt = ChatPromptTemplate.from_template("""
        Use ONLY these question types: {allowed_types}
        As an exam planner for {subject}, create a detailed blueprint covering {topics}.
        Use ONLY these question types: {allowed_types}.
        Output must include:
        - question_types: List of question types
        - difficulty_distribution: Dict with Easy/Medium/Hard weights (sum to 1)
        - total_questions: Integer

        Example:
        {{
            "question_types": ["Multiple Choice", "Numerical"],
            "difficulty_distribution": {{"Easy": 0.3, "Medium": 0.5, "Hard": 0.2}},
            "total_questions": 20
        }}
        """).partial(allowed_types=", ".join([t.value for t in QuestionType]))

    def run(self, subject: str, topics: list[str]) -> Optional[ExamSpec]:
        try:
            chain = self.prompt | self.llm | self.parser
            raw_output = chain.invoke({
                "subject": subject,
                "topics": ", ".join(topics)
            })
            
            # Manually convert to ExamSpec
            return ExamSpec(
                subject=subject,
                topics=topics,
                question_types=raw_output["question_types"],
                difficulty_distribution=raw_output["difficulty_distribution"],
                total_questions=raw_output["total_questions"]
            )
        except Exception as e:
            logging.error(f"Planning failed: {str(e)}")
            return None

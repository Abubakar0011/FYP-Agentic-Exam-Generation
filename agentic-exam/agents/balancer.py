from core.state import ExamSpec, Question
from typing import List
import random


class Balancer:
    def __init__(self, new_question_ratio: float = 0.7):
        self.new_ratio = new_question_ratio

    def balance(
        self,
        spec: ExamSpec,
        generated: List[Question],
        retrieved: List[Question]
    ) -> List[Question]:
        # Calculate target counts
        target_new = int(spec.total_questions * self.new_ratio)
        target_retrieved = spec.total_questions - target_new
        
        # Get high-quality retrieved (filter by similarity)
        high_quality_retrieved = [
            q for q in retrieved 
            if q.metadata.get("similarity_score", 0) >= 0.7
        ]
        
        # Take what we can get from retrieved (up to target)
        actual_retrieved = high_quality_retrieved[:target_retrieved]
        retrieved_count = len(actual_retrieved)
        
        # Calculate how many generated we need
        needed_generated = spec.total_questions - retrieved_count
        
        # Take available generated questions (may be less than needed)
        selected_generated = generated[:needed_generated]
        
        # Combine what we have
        selected = selected_generated + actual_retrieved
        
        # Shuffle and return up to total_questions
        random.shuffle(selected)
        return selected[:spec.total_questions]

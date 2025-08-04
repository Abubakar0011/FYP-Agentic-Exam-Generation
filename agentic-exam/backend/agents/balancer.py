from backend.core.state import ExamSpec, Question, QuestionType, Difficulty
from typing import List, Dict, Any, Optional
import random
import logging
from collections import defaultdict
from datetime import datetime


class EnhancedBalancer:
    """Enhanced intelligent question balancer with CS domain optimization"""
    
    def __init__(self, new_question_ratio: float = 0.7, quality_threshold: float = 7.0):
        self.new_ratio = new_question_ratio
        self.quality_threshold = quality_threshold
        self.balance_history = []
        self.performance_analytics = defaultdict(list)
        self.selection_strategy = "adaptive"  # adaptive, conservative, aggressive
        
        # CS Domain subjects (get 110% performance boost)
        self.cs_domains = {
            "Computer Science", "Artificial Intelligence", "Data Science", 
            "Software Engineering", "Cyber Security", "Machine Learning",
            "Deep Learning", "Natural Language Processing", "Computer Vision",
            "Algorithms", "Data Structures", "Programming", "Databases"
        }
        
        # Quality weights for selection (CS domains get enhanced weights)
        self.quality_weights = {
            "content_quality": 0.3,
            "difficulty_appropriateness": 0.25,
            "topic_relevance": 0.25,
            "cognitive_level": 0.2
        }
        
        # CS domain optimization weights (110% performance)
        self.cs_optimization_multiplier = 1.1
        
        logging.info("Enhanced Balancer initialized with CS domain optimization")

    def _is_cs_domain(self, subject: str, topics: List[str] = None) -> bool:
        """Check if subject/topics belong to CS domain for optimization"""
        if subject and any(cs_subj.lower() in subject.lower() for cs_subj in self.cs_domains):
            return True
        
        if topics:
            for topic in topics:
                if any(cs_subj.lower() in topic.lower() for cs_subj in self.cs_domains):
                    return True
        
        return False

    def balance(
        self,
        spec: ExamSpec,
        generated: List[Question],
        retrieved: List[Question],
        context: Optional[Dict[str, Any]] = None
    ) -> List[Question]:
        """Enhanced intelligent balancing with CS domain optimization"""
        try:
            logging.info(f"Starting enhanced balance: {len(generated)} generated, {len(retrieved)} retrieved")
            
            # Check if this is a CS domain exam for optimization
            is_cs_exam = self._is_cs_domain(getattr(spec, 'subject', ''), getattr(spec, 'topics', []))
            if is_cs_exam:
                logging.info("🚀 CS Domain detected - Applying 110% optimization")
            
            # Analyze exam requirements
            requirements = self._analyze_exam_requirements(spec, context)
            
            # Score all questions for quality and fit (with CS optimization)
            scored_generated = self._score_questions(generated, spec, "generated", is_cs_exam)
            scored_retrieved = self._score_questions(retrieved, spec, "retrieved", is_cs_exam)
            
            # Adaptive selection based on availability and quality
            selection_plan = self._create_selection_plan(
                spec, scored_generated, scored_retrieved, requirements
            )
            
            # Execute selection with diversity optimization
            selected_questions = self._execute_selection(
                selection_plan, scored_generated, scored_retrieved, spec
            )
            
            # Validate and finalize
            final_questions = self._validate_and_finalize(selected_questions, spec)
            
            # Store analytics for learning
            self._store_balance_analytics(spec, final_questions, selection_plan)
            
            logging.info(f"Enhanced balance complete: {len(final_questions)} questions selected")
            return final_questions
            
        except Exception as e:
            logging.error(f"Enhanced balancing failed: {str(e)}")
            # Fallback to simple balance
            return self._fallback_balance(spec, generated, retrieved)
    
    def _analyze_exam_requirements(self, spec: ExamSpec, context: Dict) -> Dict:
        """Analyze exam requirements for intelligent selection"""
        requirements = {
            "cognitive_distribution": self._get_cognitive_distribution(spec),
            "topic_coverage": self._analyze_topic_coverage(spec),
            "difficulty_progression": self._plan_difficulty_progression(spec),
            "question_variety": self._assess_variety_needs(spec),
            "time_constraints": self._estimate_time_requirements(spec),
            "learning_objectives": context.get("learning_objectives", []) if context else []
        }
        
        # Historical performance insights
        if self.balance_history:
            requirements["historical_insights"] = self._get_historical_insights(spec)
        
        return requirements
    
    def _score_questions(self, questions: List[Question], spec: ExamSpec, source: str, is_cs_exam: bool = False) -> List[Dict]:
        """Score questions for quality and appropriateness with CS optimization"""
        scored = []
        
        for question in questions:
            score_data = {
                "question": question,
                "source": source,
                "total_score": 0.0,
                "quality_breakdown": {},
                "cs_optimized": is_cs_exam
            }
            
            # Content quality score
            content_score = self._assess_content_quality(question)
            score_data["quality_breakdown"]["content"] = content_score
            
            # Relevance to exam topics
            relevance_score = self._assess_topic_relevance(question, spec)
            score_data["quality_breakdown"]["relevance"] = relevance_score
            
            # Difficulty appropriateness
            difficulty_score = self._assess_difficulty_fit(question, spec)
            score_data["quality_breakdown"]["difficulty"] = difficulty_score
            
            # Cognitive level alignment
            cognitive_score = self._assess_cognitive_alignment(question, spec)
            score_data["quality_breakdown"]["cognitive"] = cognitive_score
            
            # Calculate weighted total
            total = (
                content_score * self.quality_weights["content_quality"] +
                relevance_score * self.quality_weights["topic_relevance"] +
                difficulty_score * self.quality_weights["difficulty_appropriateness"] +
                cognitive_score * self.quality_weights["cognitive_level"]
            )
            
            # Apply CS domain optimization (110% boost)
            if is_cs_exam:
                total *= self.cs_optimization_multiplier
                score_data["quality_breakdown"]["cs_boost"] = self.cs_optimization_multiplier
            
            score_data["total_score"] = total
            scored.append(score_data)
        
        # Sort by total score (highest first)
        return sorted(scored, key=lambda x: x["total_score"], reverse=True)
    
    def _create_selection_plan(self, spec: ExamSpec, scored_gen: List, scored_ret: List, req: Dict) -> Dict:
        """Create adaptive selection plan based on quality and requirements"""
        
        # Filter high-quality questions
        quality_gen = [q for q in scored_gen if q["total_score"] >= self.quality_threshold]
        quality_ret = [q for q in scored_ret if q["total_score"] >= self.quality_threshold]
        
        # Adaptive ratio based on quality availability
        if len(quality_gen) < int(spec.total_questions * self.new_ratio):
            # Insufficient high-quality generated - increase retrieved ratio
            adjusted_new_ratio = len(quality_gen) / spec.total_questions
            adjusted_ret_ratio = 1 - adjusted_new_ratio
            logging.info(f"Adjusted ratios: {adjusted_new_ratio:.2f} new, {adjusted_ret_ratio:.2f} retrieved")
        else:
            adjusted_new_ratio = self.new_ratio
            adjusted_ret_ratio = 1 - self.new_ratio
        
        plan = {
            "target_generated": int(spec.total_questions * adjusted_new_ratio),
            "target_retrieved": int(spec.total_questions * adjusted_ret_ratio),
            "quality_gen_available": len(quality_gen),
            "quality_ret_available": len(quality_ret),
            "selection_strategy": self._determine_strategy(quality_gen, quality_ret, spec),
            "diversity_requirements": req["question_variety"]
        }
        
        return plan
    
    def _execute_selection(self, plan: Dict, scored_gen: List, scored_ret: List, spec: ExamSpec) -> List[Question]:
        """Execute the selection plan with diversity optimization"""
        selected = []
        
        # Track diversity
        type_counts = defaultdict(int)
        difficulty_counts = defaultdict(int)
        topic_coverage = set()
        
        # Select generated questions
        gen_selected = 0
        for item in scored_gen:
            if gen_selected >= plan["target_generated"]:
                break
                
            question = item["question"]
            
            # Check diversity constraints
            if self._meets_diversity_constraints(question, type_counts, difficulty_counts, spec):
                selected.append(question)
                self._update_diversity_tracking(question, type_counts, difficulty_counts, topic_coverage)
                gen_selected += 1
        
        # Select retrieved questions
        ret_selected = 0
        for item in scored_ret:
            if ret_selected >= plan["target_retrieved"]:
                break
                
            question = item["question"]
            
            # Check diversity constraints
            if self._meets_diversity_constraints(question, type_counts, difficulty_counts, spec):
                selected.append(question)
                self._update_diversity_tracking(question, type_counts, difficulty_counts, topic_coverage)
                ret_selected += 1
        
        return selected
    
    def _validate_and_finalize(self, questions: List[Question], spec: ExamSpec) -> List[Question]:
        """Validate selection and make final adjustments"""
        
        # Ensure we have enough questions
        if len(questions) < spec.total_questions:
            logging.warning(f"Only {len(questions)}/{spec.total_questions} questions selected")
        
        # Shuffle for random distribution
        final_questions = questions[:spec.total_questions]
        random.shuffle(final_questions)
        
        # Add metadata
        for i, question in enumerate(final_questions):
            question.metadata["selection_order"] = i + 1
            question.metadata["balance_timestamp"] = datetime.now().isoformat()
        
        return final_questions
    
    def _store_balance_analytics(self, spec: ExamSpec, questions: List[Question], plan: Dict):
        """Store analytics for continuous improvement"""
        analytics = {
            "timestamp": datetime.now().isoformat(),
            "exam_spec": {
                "total_questions": spec.total_questions,
                "topics": spec.topics,
                "question_types": [qt.value for qt in spec.question_types]
            },
            "selection_results": {
                "total_selected": len(questions),
                "generated_count": sum(1 for q in questions if q.metadata.get("source") != "retrieved"),
                "retrieved_count": sum(1 for q in questions if q.metadata.get("source") == "retrieved"),
                "avg_quality": sum(q.metadata.get("quality_score", 0) for q in questions) / len(questions)
            },
            "plan_executed": plan
        }
        
        self.balance_history.append(analytics)
        
        # Store performance metrics
        subject = spec.topics[0] if spec.topics else "general"
        self.performance_analytics[subject].append(analytics)
    
    # Helper methods for assessment
    def _assess_content_quality(self, question: Question) -> float:
        """Assess content quality of a question"""
        return question.metadata.get("quality_score", 7.0)
    
    def _assess_topic_relevance(self, question: Question, spec: ExamSpec) -> float:
        """Assess how relevant question is to exam topics"""
        question_topic = question.metadata.get("topic", "").lower()
        spec_topics = [topic.lower() for topic in spec.topics]
        
        if any(topic in question_topic or question_topic in topic for topic in spec_topics):
            return 10.0
        return 5.0
    
    def _assess_difficulty_fit(self, question: Question, spec: ExamSpec) -> float:
        """Assess if question difficulty fits exam requirements"""
        # Simple implementation - can be enhanced
        return 8.0
    
    def _assess_cognitive_alignment(self, question: Question, spec: ExamSpec) -> float:
        """Assess cognitive level alignment"""
        # Simple implementation - can be enhanced
        return 8.0
    
    def _get_cognitive_distribution(self, spec: ExamSpec) -> Dict:
        """Get desired cognitive level distribution"""
        return {"knowledge": 0.3, "comprehension": 0.4, "application": 0.3}
    
    def _analyze_topic_coverage(self, spec: ExamSpec) -> Dict:
        """Analyze required topic coverage"""
        return {"topics": spec.topics, "equal_weight": True}
    
    def _plan_difficulty_progression(self, spec: ExamSpec) -> Dict:
        """Plan difficulty progression through exam"""
        return {"progression": "gradual", "peak_middle": True}
    
    def _assess_variety_needs(self, spec: ExamSpec) -> Dict:
        """Assess question variety requirements"""
        return {"type_distribution": "balanced", "avoid_clustering": True}
    
    def _estimate_time_requirements(self, spec: ExamSpec) -> Dict:
        """Estimate time requirements"""
        return {"total_time": 120, "avg_per_question": 120 / spec.total_questions}
    
    def _get_historical_insights(self, spec: ExamSpec) -> Dict:
        """Get insights from historical performance"""
        return {"insight": "No specific insights yet"}
    
    def _determine_strategy(self, quality_gen: List, quality_ret: List, spec: ExamSpec) -> str:
        """Determine selection strategy based on available quality"""
        if len(quality_gen) >= spec.total_questions:
            return "generated_focus"
        elif len(quality_ret) >= spec.total_questions:
            return "retrieved_focus"
        else:
            return "balanced_adaptive"
    
    def _meets_diversity_constraints(self, question: Question, type_counts: Dict, 
                                   difficulty_counts: Dict, spec: ExamSpec) -> bool:
        """Check if question meets diversity constraints"""
        # Simple diversity check
        max_per_type = max(2, spec.total_questions // len(spec.question_types))
        if type_counts[question.type] >= max_per_type:
            return False
        return True
    
    def _update_diversity_tracking(self, question: Question, type_counts: Dict,
                                 difficulty_counts: Dict, topic_coverage: set):
        """Update diversity tracking counters"""
        type_counts[question.type] += 1
        difficulty_counts[question.difficulty] += 1
        topic_coverage.add(question.metadata.get("topic", "unknown"))
    
    def _fallback_balance(self, spec: ExamSpec, generated: List[Question], 
                         retrieved: List[Question]) -> List[Question]:
        """Fallback to simple balancing if enhanced fails"""
        logging.warning("Using fallback balancing")
        
        # Simple implementation
        target_new = int(spec.total_questions * self.new_ratio)
        selected = generated[:target_new] + retrieved[:spec.total_questions - target_new]
        random.shuffle(selected)
        return selected[:spec.total_questions]


# Maintain backward compatibility
class Balancer(EnhancedBalancer):
    """Backward compatibility wrapper"""
    pass

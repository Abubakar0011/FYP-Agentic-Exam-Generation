from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from backend.core.state import Question, QuestionType, Difficulty
from typing import Optional, Dict, List
import logging
import re
import uuid
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


class QuestionGenerator:
    """Enhanced Question Generator with quality scoring and adaptive generation"""
    
    def __init__(self):
        # Initialize LLMs safely - handle missing API keys gracefully
        try:
            self.primary_llm = ChatGroq(
                model="llama3-8b-8192",
                temperature=0.7,
                max_tokens=800
            )
            self.primary_llm_available = True
        except Exception as e:
            logging.warning(f"Primary LLM (Groq) initialization failed: {e}. Using fallback mode.")
            self.primary_llm = None
            self.primary_llm_available = False
        
        try:
            self.quality_llm = ChatOpenAI(
                model="gpt-4-turbo",
                temperature=0.1,
                max_tokens=300
            )
            self.quality_llm_available = True
        except Exception as e:
            logging.warning(f"Quality LLM (OpenAI) initialization failed: {e}. Using fallback mode.")
            self.quality_llm = None
            self.quality_llm_available = False
        
        # Question generation history for learning
        self.generation_history = []
        self.quality_standards = self._load_quality_standards()
        
        # Enhanced pattern matching
        self.mcq_pattern = re.compile(
            r"Question:\s*(?P<text>.+?)\n"
            r"(?:Options:|Choices:)\s*"
            r"(?:A[\)\.]|1[\)\.])\s*(?P<opt1>.+?)\s*"
            r"(?:B[\)\.]|2[\)\.])\s*(?P<opt2>.+?)\s*"
            r"(?:C[\)\.]|3[\)\.])\s*(?P<opt3>.+?)\s*"
            r"(?:D[\)\.]|4[\)\.])\s*(?P<opt4>.+?)\s*"
            r"(?:Answer|Correct):\s*(?P<answer>[A-D1-4])",
            re.DOTALL | re.IGNORECASE
        )
    
    def _load_quality_standards(self) -> Dict:
        """Load quality assessment criteria"""
        return {
            "cognitive_levels": {
                "Multiple Choice": {
                    "Easy": "Knowledge, Recall",
                    "Medium": "Comprehension, Application", 
                    "Hard": "Analysis, Synthesis"
                },
                "Short Answer": {
                    "Easy": "Basic explanation",
                    "Medium": "Detailed analysis with examples",
                    "Hard": "Critical evaluation and synthesis"
                },
                "Numerical": {
                    "Easy": "Direct formula application",
                    "Medium": "Multi-step calculations",
                    "Hard": "Complex problem solving"
                }
            },
            "quality_criteria": {
                "clarity": "Question is clearly worded and unambiguous",
                "relevance": "Directly relates to learning objectives",
                "difficulty": "Appropriate for target cognitive level",
                "authenticity": "Realistic and meaningful context",
                "fairness": "Free from bias and accessible to all students"
            }
        }
    
    def generate(
        self,
        topic: str,
        q_type: QuestionType,
        difficulty: Difficulty,
        learning_objectives: List[str] = None,
        context: Dict = None
    ) -> Optional[Question]:
        """Enhanced generation with quality control"""
        try:
            # Check if primary LLM is available
            if not self.primary_llm_available or not self.primary_llm:
                logging.info("Primary LLM not available, using fallback generation")
                return self._fallback_generation(topic, q_type, difficulty)
            
            # Build enhanced prompt with context
            prompt = self._build_enhanced_prompt(
                topic, q_type, difficulty, learning_objectives, context
            )
            
            # Generate question
            response = self.primary_llm.invoke(prompt).content
            logging.debug(f"Generated response for {topic}: {response[:200]}...")
            
            # Parse and create question
            question = self._parse_response(response, q_type, difficulty)
            
            if question:
                # Assess quality if quality LLM is available
                if self.quality_llm_available and self.quality_llm:
                    quality_score = self._assess_quality(question, topic, difficulty)
                else:
                    # Default quality score when assessment LLM is not available
                    quality_score = 7.5
                    
                question.metadata["quality_score"] = quality_score
                question.metadata["generation_timestamp"] = datetime.now().isoformat()
                
                # Store in history for learning
                self._store_generation_result(topic, q_type, difficulty, quality_score)
                
                # Only return if quality meets threshold
                if quality_score >= 7.0:
                    logging.info(f"High-quality question generated: {quality_score}/10")
                    return question
                else:
                    logging.warning(f"Low-quality question rejected: {quality_score}/10")
                    # Try regeneration once
                    return self._regenerate_improved(topic, q_type, difficulty, response)
            
            return None
            
        except Exception as e:
            logging.error(f"Enhanced question generation failed: {str(e)}")
            # Fallback to basic generation
            return self._fallback_generation(topic, q_type, difficulty)
    
    def _build_enhanced_prompt(
        self, 
        topic: str, 
        q_type: QuestionType, 
        difficulty: Difficulty,
        learning_objectives: List[str] = None,
        context: Dict = None
    ) -> str:
        """Build context-aware prompt for better question generation"""
        
        # Get cognitive level guidance
        cognitive_guidance = self.quality_standards["cognitive_levels"].get(
            q_type.value, {}
        ).get(difficulty.value, "Standard level")
        
        # Base prompt structure
        base_prompt = f"""
ADVANCED QUESTION GENERATION TASK

CONTEXT:
- Subject Area: {topic}
- Question Type: {q_type.value}
- Difficulty Level: {difficulty.value}
- Cognitive Level: {cognitive_guidance}
- Learning Objectives: {learning_objectives or ['General understanding']}

QUALITY REQUIREMENTS:
1. CLARITY: Question must be unambiguous and well-structured
2. RELEVANCE: Must directly assess the specified topic
3. AUTHENTICITY: Use realistic, meaningful scenarios when possible
4. FAIRNESS: Avoid cultural bias, use inclusive language
5. APPROPRIATE DIFFICULTY: Match the cognitive demands to {difficulty.value} level

GENERATION HISTORY INSIGHTS:
{self._get_generation_insights(topic, q_type)}
"""
        
        # Type-specific instructions
        if q_type == QuestionType.MULTIPLE_CHOICE:
            base_prompt += """
FORMAT REQUIREMENTS FOR MULTIPLE CHOICE (EXACT FORMAT REQUIRED):
Question: [Clear, specific question about the topic]
Options:
A) [Plausible option 1]
B) [Plausible option 2] 
C) [Plausible option 3]
D) [Correct answer - should be clearly the best option]
Answer: [Letter of correct option - A, B, C, or D]

EXAMPLE:
Question: What is the SI unit of force?
Options:
A) Joule
B) Newton
C) Watt
D) Pascal
Answer: B

QUALITY CHECKLIST:
- Question tests understanding, not just memorization
- All distractors are plausible but clearly incorrect
- Avoid "all of the above" or "none of the above"
- Correct answer is unambiguously the best choice
"""
        elif q_type == QuestionType.SHORT_ANSWER:
            base_prompt += """
FORMAT REQUIREMENTS FOR SHORT ANSWER:
Question: [Clear question requiring explanation/analysis]
Expected Answer: [Comprehensive model answer with key points]

QUALITY CHECKLIST:
- Question requires demonstration of understanding
- Can be answered in 2-4 well-developed sentences
- Has clear assessment criteria
- Allows for some variation in correct responses
"""
        elif q_type == QuestionType.NUMERICAL:
            base_prompt += """
FORMAT REQUIREMENTS FOR NUMERICAL:
Question: [Problem requiring calculation with given values]
Expected Answer: [Step-by-step solution with final numerical answer]

QUALITY CHECKLIST:
- Provides all necessary information
- Requires appropriate mathematical skills for level
- Has a clear, unambiguous numerical answer
- Includes proper units where applicable
"""
        
        return base_prompt + "\n\nGenerate ONE high-quality question following these specifications:"
    
    def _get_generation_insights(self, topic: str, q_type: QuestionType) -> str:
        """Provide insights from previous generations for this topic/type"""
        if not self.generation_history:
            return "No previous generation history for learning."
        
        # Filter relevant history
        relevant = [
            h for h in self.generation_history 
            if h['topic'] == topic and h['type'] == q_type.value
        ]
        
        if not relevant:
            return f"No previous {q_type.value} questions generated for {topic}."
        
        avg_quality = sum(h['quality'] for h in relevant) / len(relevant)
        return f"Previous {q_type.value} questions for {topic}: {len(relevant)} generated, avg quality: {avg_quality:.1f}/10"
    
    def _assess_quality(self, question: Question, topic: str, difficulty: Difficulty) -> float:
        """Use AI to assess question quality"""
        try:
            assessment_prompt = f"""
Rate this exam question on a scale of 1-10 based on these criteria:

QUESTION TO ASSESS:
Text: {question.text}
Type: {question.type.value}
Difficulty: {difficulty.value}
Answer: {question.answer}
Options: {question.options if question.options else 'N/A'}

ASSESSMENT CRITERIA:
1. Clarity (2 points): Is the question clear and unambiguous?
2. Relevance (2 points): Does it effectively test knowledge of {topic}?
3. Difficulty Appropriateness (2 points): Is it suitable for {difficulty.value} level?
4. Answer Quality (2 points): Is the answer/options well-constructed?
5. Educational Value (2 points): Does it promote meaningful learning?

Provide ONLY a numerical score (e.g., 8.5) with brief justification.
"""
            
            response = self.quality_llm.invoke(assessment_prompt).content
            
            # Extract numerical score
            score_match = re.search(r'(\d+(?:\.\d+)?)', response)
            if score_match:
                score = float(score_match.group(1))
                return min(10.0, max(1.0, score))  # Clamp between 1-10
            
            return 7.0  # Default if parsing fails
            
        except Exception as e:
            logging.warning(f"Quality assessment failed: {e}")
            return 7.0  # Default score
    
    def _store_generation_result(self, topic: str, q_type: QuestionType, 
                               difficulty: Difficulty, quality: float):
        """Store generation result for future learning"""
        self.generation_history.append({
            "timestamp": datetime.now().isoformat(),
            "topic": topic,
            "type": q_type.value,
            "difficulty": difficulty.value,
            "quality": quality
        })
        
        # Limit history size
        if len(self.generation_history) > 100:
            self.generation_history = self.generation_history[-50:]
    
    def _regenerate_improved(self, topic: str, q_type: QuestionType, 
                           difficulty: Difficulty, failed_attempt: str) -> Optional[Question]:
        """Attempt regeneration with feedback from failed attempt"""
        try:
            improvement_prompt = f"""
The previous question generation attempt was low quality. Here's what was generated:

PREVIOUS ATTEMPT:
{failed_attempt}

IMPROVEMENT TASK:
Generate a BETTER {q_type.value} question about {topic} at {difficulty.value} level.

Focus on these improvements:
1. Make the question clearer and more specific
2. Ensure it directly tests {topic} knowledge
3. Use more engaging, realistic scenarios
4. Improve the quality of answer options/explanations

Generate ONE improved question following the same format requirements.
"""
            
            response = self.primary_llm.invoke(improvement_prompt).content
            question = self._parse_response(response, q_type, difficulty)
            
            if question:
                question.metadata["regenerated"] = True
                question.metadata["improvement_attempt"] = True
                logging.info("Successfully regenerated improved question")
                return question
            
        except Exception as e:
            logging.error(f"Regeneration failed: {e}")
        
        return None
    
    def _fallback_generation(self, topic: str, q_type: QuestionType, 
                           difficulty: Difficulty) -> Optional[Question]:
        """Enhanced fallback with subject-specific question banks"""
        try:
            # Try to load from subject-specific banks first
            from backend.data.question_banks.computer_science import get_cs_questions_by_topic, get_all_cs_topics
            from backend.data.question_banks.artificial_intelligence import create_ai_question, AI_BANK
            from backend.data.question_banks.data_science import create_ds_question, DATA_SCIENCE_BANK
            from backend.data.question_banks.software_engineering import create_se_question, SOFTWARE_ENGINEERING_BANK
            from backend.data.question_banks.cyber_security import create_cyber_question, CYBER_SECURITY_BANK
            from backend.data.question_banks.mathematics import create_math_question, MATHEMATICS_BANK
            
            # CS has highest priority - most comprehensive bank
            if any(cs_topic in topic.lower() for cs_topic in ['data', 'algorithm', 'object', 'operating', 'network', 'computer', 'programming']):
                # Map topic to CS topics
                cs_topic_map = {
                    'data': 'data_structures',
                    'algorithm': 'algorithms', 
                    'object': 'object_oriented_programming',
                    'operating': 'operating_systems',
                    'network': 'computer_networks',
                    'computer': 'data_structures',  # default to data structures
                    'programming': 'object_oriented_programming'
                }
                
                for key, cs_topic in cs_topic_map.items():
                    if key in topic.lower():
                        questions = get_cs_questions_by_topic(cs_topic, q_type, 1)
                        if questions:
                            return questions[0]
            
            # AI topics
            elif any(ai_topic in topic.lower() for ai_topic in ['ai', 'machine', 'neural', 'artificial']):
                ai_topics = list(AI_BANK.keys())
                if ai_topics:
                    ai_topic = ai_topics[0]  # Take first available topic
                    type_key = "mcq" if q_type == QuestionType.MULTIPLE_CHOICE else "subjective"
                    questions_data = AI_BANK[ai_topic].get(type_key, [])
                    if questions_data:
                        return create_ai_question(ai_topic, questions_data[0], q_type)
            
            # Data Science topics
            elif any(ds_topic in topic.lower() for ds_topic in ['data science', 'statistics', 'analytics']):
                ds_topics = list(DATA_SCIENCE_BANK.keys())
                if ds_topics:
                    ds_topic = ds_topics[0]
                    type_key = "mcq" if q_type == QuestionType.MULTIPLE_CHOICE else "subjective"
                    questions_data = DATA_SCIENCE_BANK[ds_topic].get(type_key, [])
                    if questions_data:
                        return create_ds_question(ds_topic, questions_data[0], q_type)
            
            # Software Engineering topics
            elif any(se_topic in topic.lower() for se_topic in ['software', 'engineering', 'sdlc', 'agile']):
                se_topics = list(SOFTWARE_ENGINEERING_BANK.keys())
                if se_topics:
                    se_topic = se_topics[0]
                    type_key = "mcq" if q_type == QuestionType.MULTIPLE_CHOICE else "subjective"
                    questions_data = SOFTWARE_ENGINEERING_BANK[se_topic].get(type_key, [])
                    if questions_data:
                        return create_se_question(se_topic, questions_data[0], q_type)
            
            # Cyber Security topics
            elif any(cyber_topic in topic.lower() for cyber_topic in ['cyber', 'security', 'firewall', 'encryption']):
                cyber_topics = list(CYBER_SECURITY_BANK.keys())
                if cyber_topics:
                    cyber_topic = cyber_topics[0]
                    type_key = "mcq" if q_type == QuestionType.MULTIPLE_CHOICE else "subjective"
                    questions_data = CYBER_SECURITY_BANK[cyber_topic].get(type_key, [])
                    if questions_data:
                        return create_cyber_question(cyber_topic, questions_data[0], q_type)
            
            # Mathematics topics
            elif any(math_topic in topic.lower() for math_topic in ['math', 'calculus', 'algebra', 'statistics']):
                math_topics = list(MATHEMATICS_BANK.keys())
                if math_topics:
                    math_topic = math_topics[0]
                    type_key = "mcq" if q_type == QuestionType.MULTIPLE_CHOICE else "subjective"
                    questions_data = MATHEMATICS_BANK[math_topic].get(type_key, [])
                    if questions_data:
                        return create_math_question(math_topic, questions_data[0], q_type)
            
            # Fallback to original generic questions if no match
            if q_type == QuestionType.MULTIPLE_CHOICE:
                mcq_bank = [
                    {
                        "text": "Which data structure uses LIFO principle?",
                        "options": ["Queue", "Stack", "Array", "Linked List"],
                        "answer": "Stack"
                    },
                    {
                        "text": "What is the time complexity of binary search?",
                        "options": ["O(n)", "O(log n)", "O(n²)", "O(1)"],
                        "answer": "O(log n)"
                    }
                ]
                
                # Select based on hash for consistency
                import hashlib
                topic_hash = int(hashlib.md5(topic.encode()).hexdigest(), 16)
                selected = mcq_bank[topic_hash % len(mcq_bank)]
                
                return Question(
                    id=f"q_{uuid.uuid4().hex[:6]}",
                    text=selected["text"],
                    type=QuestionType.MULTIPLE_CHOICE,
                    difficulty=difficulty,
                    answer=selected["answer"],
                    marks=2,
                    options=selected["options"],
                    metadata={'part': 'A', 'topic': topic, 'quality_score': 7}
                )
            
            else:  # Subjective questions
                subjective_bank = [
                    "Explain the concept of inheritance in object-oriented programming.",
                    "Describe the difference between stack and heap memory.",
                    "What are the advantages of using linked lists over arrays?"
                ]
                
                import hashlib
                topic_hash = int(hashlib.md5(topic.encode()).hexdigest(), 16)
                selected_text = subjective_bank[topic_hash % len(subjective_bank)]
                
                return Question(
                    id=f"q_{uuid.uuid4().hex[:6]}",
                    text=selected_text,
                    type=q_type,
                    difficulty=difficulty,
                    answer="",
                    marks=10,
                    options=None,
                    metadata={'part': 'B', 'topic': topic, 'quality_score': 7}
                )
                
        except Exception as e:
            logging.error(f"Enhanced fallback generation failed: {e}")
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

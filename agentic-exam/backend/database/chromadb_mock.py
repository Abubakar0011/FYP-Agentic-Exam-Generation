"""
Mock ChromaDB Manager for testing without network dependencies
This temporarily replaces ChromaDB functionality to avoid download timeouts
"""
import logging
import uuid
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)


class MockChromaDBManager:
    """Mock ChromaDB manager that simulates ChromaDB functionality without network calls"""
    
    def __init__(self):
        self.questions = {}  # Simple in-memory storage
        self.collection_name = "question_bank"
        logger.info("Mock ChromaDB initialized (no network calls)")
    
    def add_question_simple(self, question_id: str, question_text: str, metadata: Dict[str, Any]) -> bool:
        """Mock add question method"""
        try:
            self.questions[question_id] = {
                "text": question_text,
                "metadata": metadata
            }
            logger.info(f"Mock: Added question {question_id}")
            return True
        except Exception as e:
            logger.error(f"Mock: Failed to add question {question_id}: {str(e)}")
            return False
    
    def update_question_simple(self, question_id: str, question_text: str, metadata: Dict[str, Any]) -> bool:
        """Mock update question method"""
        try:
            if question_id in self.questions:
                self.questions[question_id] = {
                    "text": question_text,
                    "metadata": metadata
                }
                logger.info(f"Mock: Updated question {question_id}")
                return True
            else:
                logger.warning(f"Mock: Question {question_id} not found for update")
                return False
        except Exception as e:
            logger.error(f"Mock: Failed to update question {question_id}: {str(e)}")
            return False
    
    def get_question(self, question_id: str) -> Optional[Dict[str, Any]]:
        """Mock get question method"""
        try:
            if question_id in self.questions:
                data = self.questions[question_id]
                # Return combined text and metadata for compatibility
                result = dict(data["metadata"])
                result["text"] = data["text"]
                logger.info(f"Mock: Retrieved question {question_id}")
                return result
            else:
                logger.warning(f"Mock: Question {question_id} not found")
                return None
        except Exception as e:
            logger.error(f"Mock: Failed to get question {question_id}: {str(e)}")
            return None
    
    def update_question(self, question_id: str, metadata: Dict[str, Any]) -> bool:
        """Mock update question method"""
        try:
            if question_id in self.questions:
                # Extract text from metadata if present
                question_text = metadata.get("text", self.questions[question_id]["text"])
                self.questions[question_id] = {
                    "text": question_text,
                    "metadata": metadata
                }
                logger.info(f"Mock: Updated question {question_id}")
                return True
            else:
                logger.warning(f"Mock: Question {question_id} not found for update")
                return False
        except Exception as e:
            logger.error(f"Mock: Failed to update question {question_id}: {str(e)}")
            return False

    def delete_question_simple(self, question_id: str) -> bool:
        """Mock delete question method"""
        try:
            if question_id in self.questions:
                del self.questions[question_id]
                logger.info(f"Mock: Deleted question {question_id}")
                return True
            else:
                logger.warning(f"Mock: Question {question_id} not found for deletion")
                return False
        except Exception as e:
            logger.error(f"Mock: Failed to delete question {question_id}: {str(e)}")
            return False
    
    def search_questions(self, query: str, n_results: int = 10, filters: Optional[Dict] = None) -> Dict[str, Any]:
        """Mock search questions method"""
        try:
            # Simple text search simulation
            results = []
            for qid, data in self.questions.items():
                if query.lower() in data["text"].lower():
                    results.append({
                        "id": qid,
                        "text": data["text"],
                        "metadata": data["metadata"],
                        "score": 0.9  # Mock similarity score
                    })
                    if len(results) >= n_results:
                        break
            
            logger.info(f"Mock: Found {len(results)} questions for query '{query}'")
            return {
                "questions": results,
                "total": len(results)
            }
        except Exception as e:
            logger.error(f"Mock: Search failed: {str(e)}")
            return {"questions": [], "total": 0}
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Mock collection statistics"""
        try:
            total_questions = len(self.questions)
            types = {}
            difficulties = {}
            
            for data in self.questions.values():
                metadata = data["metadata"]
                qtype = metadata.get("type", "unknown")
                difficulty = metadata.get("difficulty", "unknown")
                
                types[qtype] = types.get(qtype, 0) + 1
                difficulties[difficulty] = difficulties.get(difficulty, 0) + 1
            
            return {
                "total_questions": total_questions,
                "types": types,
                "difficulties": difficulties,
                "collection_name": self.collection_name
            }
        except Exception as e:
            logger.error(f"Mock: Failed to get stats: {str(e)}")
            return {"error": str(e)}
    
    def reset_collection(self) -> bool:
        """Mock reset collection"""
        try:
            self.questions.clear()
            logger.warning("Mock: Collection reset")
            return True
        except Exception as e:
            logger.error(f"Mock: Failed to reset collection: {e}")
            return False

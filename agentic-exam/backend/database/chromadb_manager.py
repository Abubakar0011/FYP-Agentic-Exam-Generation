"""
ChromaDB Manager for Question Bank Integration
Enhanced version with production-ready features
"""
import logging
import uuid
from typing import List, Dict, Any, Optional, Union
from pathlib import Path

import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions

from backend.core.settings import get_settings
from backend.core.state import Question, QuestionType, Difficulty

logger = logging.getLogger(__name__)
settings = get_settings()


class ChromaDBManager:
    """Enhanced ChromaDB manager for question storage and retrieval"""
    
    def __init__(self):
        self.persist_directory = Path(settings.chroma_persist_directory)
        self.collection_name = settings.chroma_collection_name
        self.client = None
        self.collection = None
        self._initialized = False
        # Lazy initialization - only setup when first used
    
    def _ensure_initialized(self):
        """Ensure ChromaDB is initialized (lazy initialization)"""
        if self._initialized:
            return
        
        try:
            self._setup_client()
            self._initialized = True
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            # Don't raise - allow graceful degradation
            self._initialized = False
    
    def _setup_client(self):
        """Initialize ChromaDB client with production settings"""
        try:
            # Ensure persist directory exists
            self.persist_directory.mkdir(parents=True, exist_ok=True)
            
            # Initialize client with persistent storage
            self.client = chromadb.PersistentClient(
                path=str(self.persist_directory),
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Create or get collection with embedding function
            embedding_fn = embedding_functions.DefaultEmbeddingFunction()
            
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                embedding_function=embedding_fn,
                metadata={"description": "Agentic Exam System Question Bank"}
            )
            
            logger.info(f"ChromaDB initialized: {self.collection.count()} questions loaded")
            
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            # Clean up corrupted files and retry once
            if self.persist_directory.exists():
                import shutil
                shutil.rmtree(self.persist_directory)
                logger.info("Cleaned corrupted ChromaDB files, retrying...")
                
                # Retry once
                self.persist_directory.mkdir(parents=True, exist_ok=True)
                self.client = chromadb.PersistentClient(
                    path=str(self.persist_directory),
                    settings=Settings(
                        anonymized_telemetry=False,
                        allow_reset=True
                    )
                )
                
                embedding_fn = embedding_functions.DefaultEmbeddingFunction()
                self.collection = self.client.get_or_create_collection(
                    name=self.collection_name,
                    embedding_function=embedding_fn,
                    metadata={"description": "Agentic Exam System Question Bank"}
                )
                logger.info("ChromaDB initialized after cleanup")
            else:
                raise
    
    def add_question(self, question: Question, subject: str, topic: str) -> str:
        """Add a single question to ChromaDB"""
        self._ensure_initialized()
        if not self._initialized or not self.collection:
            logger.warning("ChromaDB not available, skipping question addition")
            return question.id or str(uuid.uuid4())
        
        try:
            question_id = question.id or str(uuid.uuid4())
            
            # Prepare document text for embedding
            document_text = f"{question.text}\n"
            if question.options:
                document_text += "\nOptions:\n" + "\n".join([f"- {opt}" for opt in question.options])
            if question.correct_answer:
                document_text += f"\nCorrect Answer: {question.correct_answer}"
            
            # Prepare metadata
            metadata = {
                "id": question_id,
                "subject": subject,
                "topic": topic,
                "question_type": question.question_type.value,
                "difficulty": question.difficulty.value,
                "marks": question.marks,
                "estimated_time": question.estimated_time,
                "tags": ",".join(question.tags) if question.tags else "",
                "has_options": bool(question.options),
                "options_count": len(question.options) if question.options else 0
            }
            
            # Add to collection
            self.collection.add(
                documents=[document_text],
                metadatas=[metadata],
                ids=[question_id]
            )
            
            logger.debug(f"Added question {question_id} to ChromaDB")
            return question_id
            
        except Exception as e:
            logger.error(f"Failed to add question to ChromaDB: {e}")
            raise
    
    def add_questions_batch(self, questions: List[Question], subject: str, topics: List[str]) -> List[str]:
        """Add multiple questions in batch for better performance"""
        try:
            if len(questions) != len(topics):
                topics = [topics[0]] * len(questions) if topics else ["general"] * len(questions)
            
            question_ids = []
            documents = []
            metadatas = []
            
            for question, topic in zip(questions, topics):
                question_id = question.id or str(uuid.uuid4())
                question_ids.append(question_id)
                
                # Prepare document text
                document_text = f"{question.text}\n"
                if question.options:
                    document_text += "\nOptions:\n" + "\n".join([f"- {opt}" for opt in question.options])
                if question.correct_answer:
                    document_text += f"\nCorrect Answer: {question.correct_answer}"
                
                documents.append(document_text)
                
                # Prepare metadata
                metadata = {
                    "id": question_id,
                    "subject": subject,
                    "topic": topic,
                    "question_type": question.question_type.value,
                    "difficulty": question.difficulty.value,
                    "marks": question.marks,
                    "estimated_time": question.estimated_time,
                    "tags": ",".join(question.tags) if question.tags else "",
                    "has_options": bool(question.options),
                    "options_count": len(question.options) if question.options else 0
                }
                metadatas.append(metadata)
            
            # Batch add to collection
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=question_ids
            )
            
            logger.info(f"Added {len(questions)} questions to ChromaDB for subject: {subject}")
            return question_ids
            
        except Exception as e:
            logger.error(f"Failed to add questions batch to ChromaDB: {e}")
            raise
    
    def search_questions(
        self,
        query: str,
        subject: Optional[str] = None,
        topic: Optional[str] = None,
        question_type: Optional[QuestionType] = None,
        difficulty: Optional[Difficulty] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Search questions using semantic similarity and filters"""
        self._ensure_initialized()
        if not self._initialized or not self.collection:
            logger.warning("ChromaDB not available, returning empty results")
            return []
        
        try:
            # Build where clause for filtering
            where_clause = {}
            if subject:
                where_clause["subject"] = subject
            if topic:
                where_clause["topic"] = topic
            if question_type:
                where_clause["question_type"] = question_type.value
            if difficulty:
                where_clause["difficulty"] = difficulty.value
            
            # Search with filters
            results = self.collection.query(
                query_texts=[query],
                n_results=limit,
                where=where_clause if where_clause else None
            )
            
            # Format results
            formatted_results = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    result = {
                        "id": results['ids'][0][i],
                        "document": doc,
                        "metadata": results['metadatas'][0][i],
                        "distance": results['distances'][0][i] if results.get('distances') else None
                    }
                    formatted_results.append(result)
            
            logger.debug(f"Found {len(formatted_results)} questions for query: {query}")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Failed to search questions: {e}")
            return []
    
    def get_questions_by_criteria(
        self,
        subject: str,
        question_type: Optional[QuestionType] = None,
        difficulty: Optional[Difficulty] = None,
        topic: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Get questions by specific criteria without text search"""
        try:
            where_clause = {"subject": subject}
            if question_type:
                where_clause["question_type"] = question_type.value
            if difficulty:
                where_clause["difficulty"] = difficulty.value
            if topic:
                where_clause["topic"] = topic
            
            # Get questions with filters
            results = self.collection.get(
                where=where_clause,
                limit=limit
            )
            
            # Format results
            formatted_results = []
            if results['documents']:
                for i, doc in enumerate(results['documents']):
                    result = {
                        "id": results['ids'][i],
                        "document": doc,
                        "metadata": results['metadatas'][i]
                    }
                    formatted_results.append(result)
            
            logger.debug(f"Retrieved {len(formatted_results)} questions by criteria")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Failed to get questions by criteria: {e}")
            return []
    
    def get_question_by_id(self, question_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific question by ID"""
        try:
            result = self.collection.get(ids=[question_id])
            
            if result['documents'] and result['documents'][0]:
                return {
                    "id": result['ids'][0],
                    "document": result['documents'][0],
                    "metadata": result['metadatas'][0]
                }
            return None
            
        except Exception as e:
            logger.error(f"Failed to get question {question_id}: {e}")
            return None
    
    def get_question(self, question_id: str) -> Optional[Dict[str, Any]]:
        """Alias for get_question_by_id - for compatibility"""
        return self.get_question_by_id(question_id)
    
    def update_question(self, question_id: str, question: Question, subject: str, topic: str) -> bool:
        """Update an existing question"""
        try:
            # Prepare document text
            document_text = f"{question.text}\n"
            if question.options:
                document_text += "\nOptions:\n" + "\n".join([f"- {opt}" for opt in question.options])
            if question.correct_answer:
                document_text += f"\nCorrect Answer: {question.correct_answer}"
            
            # Prepare metadata
            metadata = {
                "id": question_id,
                "subject": subject,
                "topic": topic,
                "question_type": question.question_type.value,
                "difficulty": question.difficulty.value,
                "marks": question.marks,
                "estimated_time": question.estimated_time,
                "tags": ",".join(question.tags) if question.tags else "",
                "has_options": bool(question.options),
                "options_count": len(question.options) if question.options else 0
            }
            
            # Update in collection
            self.collection.update(
                ids=[question_id],
                documents=[document_text],
                metadatas=[metadata]
            )
            
            logger.debug(f"Updated question {question_id} in ChromaDB")
            return True
            
        except Exception as e:
            logger.error(f"Failed to update question {question_id}: {e}")
            return False
    
    def delete_question(self, question_id: str) -> bool:
        """Delete a question by ID"""
        try:
            self.collection.delete(ids=[question_id])
            logger.debug(f"Deleted question {question_id} from ChromaDB")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete question {question_id}: {e}")
            return False
    
    def get_subjects(self) -> List[str]:
        """Get list of all unique subjects"""
        try:
            # Get all documents and extract unique subjects
            results = self.collection.get()
            subjects = set()
            for metadata in results['metadatas']:
                if 'subject' in metadata:
                    subjects.add(metadata['subject'])
            
            return sorted(list(subjects))
            
        except Exception as e:
            logger.error(f"Failed to get subjects: {e}")
            return []
    
    def get_topics(self, subject: str) -> List[str]:
        """Get list of topics for a specific subject"""
        try:
            results = self.collection.get(where={"subject": subject})
            topics = set()
            for metadata in results['metadatas']:
                if 'topic' in metadata:
                    topics.add(metadata['topic'])
            
            return sorted(list(topics))
            
        except Exception as e:
            logger.error(f"Failed to get topics for subject {subject}: {e}")
            return []
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get collection statistics"""
        try:
            total_count = self.collection.count()
            return {
                "total_questions": total_count,
                "collection_name": self.collection_name,
                "persist_directory": str(self.persist_directory)
            }
        except Exception as e:
            logger.error(f"Failed to get collection stats: {e}")
            return {"error": str(e)}

    def add_question_simple(self, question_id: str, question_text: str, metadata: Dict[str, Any]) -> bool:
        """Simple add question method for Day 3 API"""
        try:
            self.collection.add(
                documents=[question_text],
                metadatas=[metadata],
                ids=[question_id]
            )
            logger.info(f"Added question {question_id} to ChromaDB")
            return True
        except Exception as e:
            logger.error(f"Failed to add question {question_id}: {str(e)}")
            return False
    
    def update_question_simple(self, question_id: str, question_text: str, metadata: Dict[str, Any]) -> bool:
        """Simple update question method for Day 3 API"""
        try:
            self.collection.update(
                documents=[question_text],
                metadatas=[metadata],
                ids=[question_id]
            )
            logger.info(f"Updated question {question_id} in ChromaDB")
            return True
        except Exception as e:
            logger.error(f"Failed to update question {question_id}: {str(e)}")
            return False
    
    def delete_question_simple(self, question_id: str) -> bool:
        """Simple delete question method for Day 3 API"""
        try:
            self.collection.delete(ids=[question_id])
            logger.info(f"Deleted question {question_id} from ChromaDB")
            return True
        except Exception as e:
            logger.error(f"Failed to delete question {question_id}: {str(e)}")
            return False
    
    def reset_collection(self) -> bool:
        """Reset the entire collection (use with caution!)"""
        try:
            self.client.delete_collection(self.collection_name)
            self._setup_client()  # Recreate collection
            logger.warning("ChromaDB collection reset")
            return True
            
        except Exception as e:
            logger.error(f"Failed to reset collection: {e}")
            return False


# Global ChromaDB manager instance (lazy initialization)
_chroma_manager = None


def get_chroma_manager() -> ChromaDBManager:
    """Get the global ChromaDB manager instance (lazy initialization)"""
    global _chroma_manager
    if _chroma_manager is None:
        try:
            _chroma_manager = ChromaDBManager()
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB manager: {e}")
            return None
    return _chroma_manager


def search_questions_semantic(query: str, **kwargs) -> List[Dict[str, Any]]:
    """Quick semantic search function"""
    manager = get_chroma_manager()
    if manager:
        return manager.search_questions(query, **kwargs)
    return []


def get_questions_by_subject(subject: str, **kwargs) -> List[Dict[str, Any]]:
    """Quick function to get questions by subject"""
    manager = get_chroma_manager()
    if manager:
        return manager.get_questions_by_criteria(subject, **kwargs)
    return []

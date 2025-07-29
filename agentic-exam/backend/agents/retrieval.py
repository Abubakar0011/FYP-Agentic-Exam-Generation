import chromadb
from sentence_transformers import SentenceTransformer
from backend.core.state import Question
from pathlib import Path
import logging
from typing import List, Dict


class RetrievalAgent:
    def __init__(self):
        self.client = chromadb.PersistentClient(path="backend/data/chromadb")
        self.encoder = SentenceTransformer("all-MiniLM-L6-v2")
        self.collection = self.client.get_or_create_collection("exam_questions")
        
        # Curriculum knowledge collection for RAG
        self.curriculum_collection = self.client.get_or_create_collection("curriculum_knowledge")
        self._initialize_curriculum_knowledge()
        
        logging.info("RetrievalAgent initialized with curriculum RAG")
    
    def _initialize_curriculum_knowledge(self):
        """Initialize curriculum knowledge base for RAG when needed"""
        try:
            # Check if curriculum knowledge already exists
            if self.curriculum_collection.count() > 0:
                logging.info("Curriculum knowledge already exists")
                return
            
            # Add CS curriculum knowledge (this is where RAG is beneficial)
            cs_curriculum = [
                "Data Structures: Arrays, linked lists, stacks, queues, trees, graphs, hash tables. Prerequisites: Basic programming. Assessment: Coding problems, algorithm analysis.",
                "Algorithms: Sorting, searching, dynamic programming, greedy algorithms. Prerequisites: Data structures, mathematics. Assessment: Problem-solving, complexity analysis.",
                "Object-Oriented Programming: Classes, inheritance, polymorphism, encapsulation. Prerequisites: Basic programming. Assessment: Code design, implementation projects.",
                "Database Systems: SQL, normalization, transactions, indexing. Prerequisites: Data structures. Assessment: Query writing, database design.",
                "Computer Networks: TCP/IP, HTTP, network security, protocols. Prerequisites: Operating systems. Assessment: Network configuration, protocol analysis.",
                "Software Engineering: Design patterns, testing, version control, agile. Prerequisites: Programming experience. Assessment: Project management, code quality.",
                "Operating Systems: Processes, memory management, file systems. Prerequisites: Computer architecture. Assessment: System programming, performance analysis.",
                "Machine Learning: Supervised learning, neural networks, model evaluation. Prerequisites: Statistics, programming. Assessment: Model implementation, data analysis."
            ]
            
            # Add to curriculum collection
            embeddings = self.encoder.encode(cs_curriculum).tolist()
            self.curriculum_collection.add(
                ids=[f"curriculum_{i}" for i in range(len(cs_curriculum))],
                embeddings=embeddings,
                documents=cs_curriculum,
                metadatas=[{"type": "curriculum", "domain": "computer_science"} for _ in cs_curriculum]
            )
            
            logging.info("Curriculum knowledge initialized")
            
        except Exception as e:
            logging.warning(f"Failed to initialize curriculum knowledge: {e}")
    
    def get_curriculum_context(self, subject: str, topics: List[str]) -> str:
        """Get curriculum context using RAG (this is where RAG belongs)"""
        try:
            query = f"Curriculum for {subject}: {', '.join(topics)}"
            embedding = self.encoder.encode(query).tolist()
            
            results = self.curriculum_collection.query(
                query_embeddings=[embedding],
                n_results=3,
                include=["documents", "metadatas"]
            )
            
            if results["documents"] and results["documents"][0]:
                context = "\n".join(results["documents"][0])
                return f"Curriculum Knowledge for {subject}:\n{context}"
            else:
                return f"No specific curriculum knowledge found for {subject}"
                
        except Exception as e:
            logging.error(f"Curriculum retrieval failed: {e}")
            return f"Basic curriculum guidance for {subject}"
        
    def add_questions(self, questions: list[Question]):
        """Store questions in ChromaDB with embeddings"""
        embeddings = self.encoder.encode([q.text for q in questions]).tolist()
        self.collection.add(
            ids=[q.id for q in questions],
            embeddings=embeddings,
            documents=[q.text for q in questions],
            metadatas=[{"type": q.type, "difficulty": q.difficulty} for q in questions]
        )
    
    def find_similar(self, query: str, k=3) -> list[Question]:
        """Retrieve similar questions using semantic search"""
        embedding = self.encoder.encode(query).tolist()
        results = self.collection.query(
            query_embeddings=[embedding],
            n_results=k,
            include=["metadatas", "documents"]
        )
        return [
            Question(
                text=results["documents"][0][i],
                type=results["metadatas"][0][i]["type"],
                difficulty=results["metadatas"][0][i]["difficulty"],
                answer=""  # Retrieved questions won't have answers
            )
            for i in range(len(results["documents"][0]))
        ]

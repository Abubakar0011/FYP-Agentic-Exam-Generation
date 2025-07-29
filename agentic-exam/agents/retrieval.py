import chromadb
from sentence_transformers import SentenceTransformer
from core.state import Question
from pathlib import Path
import logging


class RetrievalAgent:
    def __init__(self):
        self.client = chromadb.PersistentClient(path="data/chromadb")  # Local storage
        self.encoder = SentenceTransformer("all-MiniLM-L6-v2")
        self.collection = self.client.get_or_create_collection("exam_questions")
        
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

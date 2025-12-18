"""
Knowledge Base Module
Creates and manages vector embeddings for semantic search
"""
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Tuple
import pickle
import os

class KnowledgeBase:
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        """
        Initialize knowledge base with sentence transformer model
        Using a free, lightweight model that runs locally
        """
        self.model = SentenceTransformer(model_name)
        self.index = None
        self.documents = []
        self.embeddings = None
    
    def create_embeddings(self, documents: List[Dict[str, str]]):
        """Create embeddings for all documents"""
        self.documents = documents
        texts = [doc['text'] for doc in documents]
        
        print("Creating embeddings... This may take a few minutes.")
        self.embeddings = self.model.encode(texts, show_progress_bar=True)
        
        # Create FAISS index
        dimension = self.embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(self.embeddings.astype('float32'))
        print(f"Created index with {len(documents)} documents")
    
    def search(self, query: str, top_k: int = 5, min_similarity: float = 0.3) -> List[Dict[str, str]]:
        """Search for similar documents"""
        if self.index is None or len(self.documents) == 0:
            return []
        
        if not query or not query.strip():
            return []
        
        try:
            # Encode query
            query_embedding = self.model.encode([query])
            
            # Search
            distances, indices = self.index.search(query_embedding.astype('float32'), top_k)
            
            # Return results with similarity filtering
            results = []
            for idx, distance in zip(indices[0], distances[0]):
                if idx < len(self.documents) and idx >= 0:
                    similarity = float(1 / (1 + distance))
                    # Filter by minimum similarity threshold
                    if similarity >= min_similarity:
                        results.append({
                            **self.documents[idx],
                            'similarity_score': similarity
                        })
            return results
        except Exception as e:
            print(f"Error during search: {e}")
            return []
    
    def save(self, filepath: str):
        """Save the knowledge base to disk"""
        data = {
            'documents': self.documents,
            'embeddings': self.embeddings
        }
        with open(filepath, 'wb') as f:
            pickle.dump(data, f)
        
        # Save FAISS index separately
        faiss.write_index(self.index, filepath.replace('.pkl', '.index'))
    
    def load(self, filepath: str):
        """Load the knowledge base from disk"""
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
        
        self.documents = data['documents']
        self.embeddings = data['embeddings']
        
        # Load FAISS index
        self.index = faiss.read_index(filepath.replace('.pkl', '.index'))


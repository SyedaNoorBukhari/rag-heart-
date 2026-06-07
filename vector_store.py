import numpy as np
from typing import List, Dict, Tuple
from sentence_transformers import SentenceTransformer
import faiss
import pickle
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VectorStore:
    """
    Manages vector embeddings and similarity search using FAISS.
    """
    
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        """Initialize with sentence transformer model."""
        self.model = SentenceTransformer(model_name)
        self.index = None
        self.documents = []
        self.embeddings = None
        logger.info(f"Initialized VectorStore with model: {model_name}")
    
    def add_documents(self, documents: List[Dict[str, str]]) -> None:
        """Add documents and create embeddings."""
        self.documents = documents
        
        # Extract content for embedding
        texts = [doc['content'] for doc in documents]
        
        # Create embeddings
        logger.info(f"Creating embeddings for {len(texts)} documents...")
        self.embeddings = self.model.encode(texts, show_progress_bar=True)
        
        # Create FAISS index
        dimension = self.embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(self.embeddings.astype('float32'))
        
        logger.info(f"Created FAISS index with {len(self.documents)} documents")
    
    def search(self, query: str, k: int = 5) -> List[Dict[str, str]]:
        """
        Search for similar documents.
        
        Args:
            query: Search query string
            k: Number of results to return
            
        Returns:
            List of similar documents with scores
        """
        if self.index is None:
            raise ValueError("No documents indexed. Call add_documents() first.")
        
        # Embed query
        query_embedding = self.model.encode([query])
        
        # Search
        distances, indices = self.index.search(query_embedding.astype('float32'), k)
        
        # Prepare results
        results = []
        for i, (dist, idx) in enumerate(zip(distances[0], indices[0])):
            if idx < len(self.documents):
                doc = self.documents[idx].copy()
                doc['score'] = float(dist)
                doc['rank'] = i + 1
                results.append(doc)
        
        return results
    
    def save(self, path: str) -> None:
        """Save index and documents to disk."""
        try:
            # Save FAISS index
            faiss.write_index(self.index, f"{path}/faiss.index")
            
            # Save documents and embeddings
            with open(f"{path}/documents.pkl", 'wb') as f:
                pickle.dump(self.documents, f)
            
            with open(f"{path}/embeddings.npy", 'wb') as f:
                np.save(f, self.embeddings)
            
            logger.info(f"Saved vector store to {path}")
        except Exception as e:
            logger.error(f"Error saving vector store: {e}")
            raise
    
    def load(self, path: str) -> None:
        """Load index and documents from disk."""
        try:
            # Load FAISS index
            self.index = faiss.read_index(f"{path}/faiss.index")
            
            # Load documents
            with open(f"{path}/documents.pkl", 'rb') as f:
                self.documents = pickle.load(f)
            
            # Load embeddings
            with open(f"{path}/embeddings.npy", 'rb') as f:
                self.embeddings = np.load(f)
            
            logger.info(f"Loaded vector store from {path}")
        except Exception as e:
            logger.error(f"Error loading vector store: {e}")
            raise

"""
Initialization script for the RAG Heart Disease system.
Run this to set up the vector store and prepare the system.
"""

import os
import sys
from pathlib import Path
from data_loader import HeartDiseaseDataLoader
from vector_store import VectorStore
from rag_pipeline import RAGPipeline

def initialize_system(csv_path: str, index_dir: str = './data/indices'):
    """
    Initialize the RAG system.
    
    Args:
        csv_path: Path to the heart disease CSV file
        index_dir: Directory to store vector indices
    """
    print("=" * 60)
    print("RAG Heart Disease System Initialization")
    print("=" * 60)
    
    # Create index directory
    os.makedirs(index_dir, exist_ok=True)
    print(f"\n✓ Created index directory: {index_dir}")
    
    # Load data
    print("\n[1/3] Loading heart disease dataset...")
    try:
        data_loader = HeartDiseaseDataLoader(csv_path)
        df = data_loader.load_data()
        stats = data_loader.get_statistics()
        print(f"✓ Loaded {stats['total_records']} patient records")
        if stats['target_distribution']:
            print(f"  - With disease: {stats['target_distribution'].get(1, 0)}")
            print(f"  - Without disease: {stats['target_distribution'].get(0, 0)}")
    except Exception as e:
        print(f"✗ Error loading data: {e}")
        return None, None, None
    
    # Create documents
    print("\n[2/3] Creating documents from dataset...")
    try:
        documents = data_loader.create_documents()
        print(f"✓ Created {len(documents)} documents")
    except Exception as e:
        print(f"✗ Error creating documents: {e}")
        return None, None, None
    
    # Build vector store
    print("\n[3/3] Building vector store (this may take a minute)...")
    try:
        vector_store = VectorStore()
        vector_store.add_documents(documents)
        vector_store.save(index_dir)
        print("✓ Vector store built and saved successfully")
    except Exception as e:
        print(f"✗ Error building vector store: {e}")
        return None, None, None
    
    # Initialize RAG pipeline
    rag_pipeline = RAGPipeline(vector_store, data_loader)
    
    print("\n" + "=" * 60)
    print("Initialization Complete!")
    print("=" * 60)
    print("\nSystem is ready for queries. Use rag_app.py to start the web interface.")
    
    return data_loader, vector_store, rag_pipeline


if __name__ == "__main__":
    # Use the dataset path
    csv_path = os.environ.get("CSV_PATH", "./data/heart_disease.csv")
    
    if not os.path.exists(csv_path):
        print(f"Error: CSV file not found at {csv_path}")
        sys.exit(1)
    
    initialize_system(csv_path)

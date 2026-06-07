"""
Test script to verify RAG system functionality.
Run this to test all components before running the web app.
"""

import os
import sys
from pathlib import Path

def test_imports():
    """Test that all required modules can be imported."""
    print("Testing imports...")
    try:
        import pandas
        import numpy
        import torch
        import sentence_transformers
        import faiss
        import flask
        print("✓ All imports successful")
        return True
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False

def test_data_loader():
    """Test data loading functionality."""
    print("\nTesting data loader...")
    try:
        from data_loader import HeartDiseaseDataLoader
        
        csv_path = r"c:\Users\EMERSON\Downloads\archive (6)\heart_disease.csv"
        if not os.path.exists(csv_path):
            print(f"✗ Dataset not found at {csv_path}")
            return False
        
        loader = HeartDiseaseDataLoader(csv_path)
        df = loader.load_data()
        stats = loader.get_statistics()
        
        print(f"✓ Loaded {stats['total_records']} records")
        print(f"  Features: {len(stats['features'])}")
        print(f"  Disease distribution: {stats['target_distribution']}")
        
        # Test document creation
        docs = loader.create_documents()
        print(f"✓ Created {len(docs)} documents")
        
        return True
    except Exception as e:
        print(f"✗ Data loader test failed: {e}")
        return False

def test_vector_store():
    """Test vector store functionality."""
    print("\nTesting vector store...")
    try:
        from data_loader import HeartDiseaseDataLoader
        from vector_store import VectorStore
        
        csv_path = r"c:\Users\EMERSON\Downloads\archive (6)\heart_disease.csv"
        loader = HeartDiseaseDataLoader(csv_path)
        docs = loader.create_documents()[:100]  # Test with subset
        
        # Create vector store
        vs = VectorStore()
        vs.add_documents(docs)
        
        # Test search
        results = vs.search("heart disease", k=5)
        print(f"✓ Vector store created and searched")
        print(f"  Found {len(results)} results for test query")
        
        return True
    except Exception as e:
        print(f"✗ Vector store test failed: {e}")
        return False

def test_rag_pipeline():
    """Test RAG pipeline functionality."""
    print("\nTesting RAG pipeline...")
    try:
        from data_loader import HeartDiseaseDataLoader
        from vector_store import VectorStore
        from rag_pipeline import RAGPipeline
        
        csv_path = r"c:\Users\EMERSON\Downloads\archive (6)\heart_disease.csv"
        loader = HeartDiseaseDataLoader(csv_path)
        docs = loader.create_documents()[:100]
        
        vs = VectorStore()
        vs.add_documents(docs)
        
        rag = RAGPipeline(vs, loader)
        
        # Test query
        result = rag.answer("How many patients have heart disease?", k=3)
        
        print(f"✓ RAG pipeline working")
        print(f"  Query: {result['query']}")
        print(f"  Retrieved: {result['num_retrieved']} documents")
        print(f"  Answer preview: {result['answer'][:100]}...")
        
        return True
    except Exception as e:
        print(f"✗ RAG pipeline test failed: {e}")
        return False

def run_all_tests():
    """Run all tests."""
    print("=" * 60)
    print("RAG Heart Disease System - Test Suite")
    print("=" * 60)
    
    results = {
        'Imports': test_imports(),
        'Data Loader': test_data_loader(),
        'Vector Store': test_vector_store(),
        'RAG Pipeline': test_rag_pipeline()
    }
    
    print("\n" + "=" * 60)
    print("Test Results Summary")
    print("=" * 60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for name, passed_test in results.items():
        status = "✓ PASSED" if passed_test else "✗ FAILED"
        print(f"{name}: {status}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! System is ready to use.")
        print("\nNext steps:")
        print("1. Run: python initialize.py (to create full vector index)")
        print("2. Run: python app.py (to start web server)")
        print("3. Open: http://localhost:5000 in your browser")
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)

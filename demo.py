"""
Demo script showing how to use the RAG Heart Disease System
Run this to see example queries and responses
"""

import sys
from pathlib import Path

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")

def demo_basic_usage():
    """Demonstrate basic RAG system usage"""
    print_header("Demo 1: Basic RAG System Usage")
    
    try:
        from data_loader import HeartDiseaseDataLoader
        from vector_store import VectorStore
        from rag_pipeline import RAGPipeline
        
        print("Loading heart disease dataset...")
        loader = HeartDiseaseDataLoader(r"c:\Users\EMERSON\Downloads\archive (6)\heart_disease.csv")
        docs = loader.create_documents()[:500]  # Use subset for demo
        print(f"✓ Loaded {len(docs)} documents\n")
        
        print("Building vector store...")
        vs = VectorStore()
        vs.add_documents(docs)
        print("✓ Vector store ready\n")
        
        print("Initializing RAG pipeline...")
        rag = RAGPipeline(vs, loader)
        print("✓ RAG pipeline ready\n")
        
        return rag
    except Exception as e:
        print(f"✗ Error: {e}")
        return None

def demo_queries(rag):
    """Demonstrate various query types"""
    
    queries = [
        ("How many patients have heart disease?", "Statistical Query"),
        ("What are the risk factors for heart disease?", "Risk Factor Query"),
        ("What about patient demographics?", "Demographic Query"),
        ("How is heart disease diagnosed?", "Disease Information Query"),
    ]
    
    for query, query_type in queries:
        print_header(f"{query_type}: {query}")
        
        try:
            result = rag.answer(query, k=3)
            print(f"Answer:\n{result['answer']}\n")
            print(f"Retrieved {result['num_retrieved']} relevant patient records")
            
            print("\nTop retrieved documents:")
            for i, doc in enumerate(result['retrieved_documents'][:2], 1):
                score = (100 - doc.get('score', 0))
                print(f"\n  [{i}] Match Score: {score:.1f}%")
                print(f"      {doc['content'][:150]}...")
                
        except Exception as e:
            print(f"✗ Error: {e}")
        
        input("\nPress Enter to continue...")

def demo_dataset_analysis(rag):
    """Demonstrate dataset analysis"""
    print_header("Demo 2: Dataset Analysis")
    
    try:
        stats = rag.data_loader.get_statistics()
        
        print(f"Total Records: {stats['total_records']}")
        print(f"Number of Features: {len(stats['features'])}")
        print(f"\nFeatures:")
        for i, feature in enumerate(stats['features'], 1):
            desc = rag.data_loader.get_feature_info(feature)
            print(f"  {i}. {feature}: {desc}")
        
        print(f"\nDisease Distribution:")
        if stats['target_distribution']:
            total = stats['total_records']
            disease = stats['target_distribution'].get(1, 0)
            healthy = stats['target_distribution'].get(0, 0)
            disease_pct = (disease / total * 100) if total > 0 else 0
            
            print(f"  - With heart disease: {disease} ({disease_pct:.1f}%)")
            print(f"  - Without heart disease: {healthy} ({100-disease_pct:.1f}%)")
        
    except Exception as e:
        print(f"✗ Error: {e}")

def demo_vector_search():
    """Demonstrate vector search capability"""
    print_header("Demo 3: Semantic Vector Search")
    
    try:
        from data_loader import HeartDiseaseDataLoader
        from vector_store import VectorStore
        
        loader = HeartDiseaseDataLoader(r"c:\Users\EMERSON\Downloads\archive (6)\heart_disease.csv")
        docs = loader.create_documents()[:200]
        
        vs = VectorStore()
        vs.add_documents(docs)
        
        # Demonstrate semantic similarity
        search_terms = [
            "high cholesterol and blood pressure",
            "exercise and heart rate",
            "elderly patients with symptoms"
        ]
        
        for term in search_terms:
            print(f"\nSearching for: '{term}'")
            results = vs.search(term, k=2)
            
            for i, doc in enumerate(results, 1):
                match = (100 - doc.get('score', 0))
                print(f"  [{i}] Match: {match:.1f}%")
                print(f"      {doc['content'][:80]}...")
                
    except Exception as e:
        print(f"✗ Error: {e}")

def demo_custom_pipeline():
    """Demonstrate custom RAG pipeline usage"""
    print_header("Demo 4: Custom Pipeline - Risk Assessment")
    
    try:
        from data_loader import HeartDiseaseDataLoader
        from vector_store import VectorStore
        from rag_pipeline import RAGPipeline
        import numpy as np
        
        loader = HeartDiseaseDataLoader(r"c:\Users\EMERSON\Downloads\archive (6)\heart_disease.csv")
        docs = loader.create_documents()[:300]
        
        vs = VectorStore()
        vs.add_documents(docs)
        
        rag = RAGPipeline(vs, loader)
        
        # Custom analysis
        print("Analyzing disease patterns in retrieved records...\n")
        
        # Query for older patients
        result = rag.answer("elderly patients over 60", k=5)
        
        # Analyze patterns
        disease_count = sum(1 for d in result['retrieved_documents'] 
                          if d.get('metadata', {}).get('has_heart_disease') == 'Yes')
        avg_age = np.mean([d.get('metadata', {}).get('age', 0) 
                          for d in result['retrieved_documents'] 
                          if isinstance(d.get('metadata', {}).get('age'), (int, float))])
        
        print(f"Sample Analysis Results:")
        print(f"  - Average age: {avg_age:.1f} years")
        print(f"  - Disease prevalence: {disease_count}/{len(result['retrieved_documents'])} " +
              f"({disease_count/len(result['retrieved_documents'])*100:.1f}%)")
        print(f"  - Retrieved documents: {result['num_retrieved']}")
        
    except Exception as e:
        print(f"✗ Error: {e}")

def main():
    """Run all demos"""
    print("\n" + "="*70)
    print("  RAG Heart Disease System - Interactive Demo")
    print("="*70)
    print("\nThis demo will showcase the main features of the RAG system.\n")
    
    demos = [
        ("1", "Basic RAG System Usage", lambda rag: demo_queries(rag)),
        ("2", "Dataset Analysis", lambda rag: demo_dataset_analysis(rag)),
        ("3", "Vector Search Capabilities", lambda rag: demo_vector_search()),
        ("4", "Custom Pipeline Example", lambda rag: demo_custom_pipeline()),
        ("5", "All Demos", None),
        ("6", "Exit", None),
    ]
    
    while True:
        print("\n" + "="*70)
        print("  Available Demos:")
        print("="*70)
        for key, name, _ in demos:
            print(f"  {key}. {name}")
        
        choice = input("\nSelect demo (1-6): ").strip()
        
        if choice == "6":
            print("\n✓ Exiting demo. Thank you!")
            break
        elif choice == "5":
            # Run all demos with basic RAG
            rag = demo_basic_usage()
            if rag:
                demo_dataset_analysis(rag)
                demo_queries(rag)
                demo_vector_search()
                demo_custom_pipeline()
            break
        else:
            # Find and run selected demo
            for key, name, func in demos[:-2]:  # Exclude "All" and "Exit"
                if key == choice:
                    if choice == "1":
                        rag = demo_basic_usage()
                        if rag:
                            func(rag)
                    elif choice == "3":
                        func(None)
                    elif choice == "4":
                        func(None)
                    else:
                        rag = demo_basic_usage()
                        if rag:
                            func(rag)
                    break
            else:
                print("✗ Invalid choice. Please select 1-6.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n✓ Demo interrupted by user")
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        sys.exit(1)

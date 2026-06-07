"""
Flask web application for the RAG Heart Disease System.
Provides REST API and web interface for querying the dataset.
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
import json
from pathlib import Path
from data_loader import HeartDiseaseDataLoader
from vector_store import VectorStore
from rag_pipeline import RAGPipeline
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Global variables
data_loader = None
vector_store = None
rag_pipeline = None
index_dir = './data/indices'

def initialize_from_saved():
    """Initialize system from saved indices."""
    global data_loader, vector_store, rag_pipeline
    
    try:
        csv_path = os.environ.get("CSV_PATH", "./data/heart_disease.csv")
        
        # Load data
        data_loader = HeartDiseaseDataLoader(csv_path)
        data_loader.load_data()
        
        # Load vector store
        vector_store = VectorStore()
        if os.path.exists(index_dir):
            vector_store.load(index_dir)
        else:
            # Create fresh index
            documents = data_loader.create_documents()
            vector_store.add_documents(documents)
            os.makedirs(index_dir, exist_ok=True)
            vector_store.save(index_dir)
        
        # Initialize RAG pipeline
        rag_pipeline = RAGPipeline(vector_store, data_loader)
        
        logger.info("System initialized successfully")
        return True
    except Exception as e:
        logger.error(f"Initialization error: {e}")
        return False

@app.route('/')
def index():
    """Serve the main page."""
    return render_template('index.html')

@app.route('/api/query', methods=['POST'])
def query_endpoint():
    """Handle RAG queries."""
    try:
        data = request.json
        query = data.get('query', '').strip()
        
        if not query:
            return jsonify({'error': 'Query cannot be empty'}), 400
        
        if not rag_pipeline:
            return jsonify({'error': 'System not initialized'}), 500
        
        # Get answer
        result = rag_pipeline.answer(query, k=5)
        
        # Format response
        response = {
            'query': result['query'],
            'answer': result['answer'],
            'num_documents': result['num_retrieved'],
            'documents': [
                {
                    'id': doc.get('id', 'N/A'),
                    'content': doc.get('content', 'N/A')[:300] + '...',
                    'metadata': doc.get('metadata', {}),
                    'score': doc.get('score', 0)
                }
                for doc in result['retrieved_documents']
            ]
        }
        
        return jsonify(response)
    
    except Exception as e:
        logger.error(f"Query error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def stats_endpoint():
    """Get dataset statistics."""
    try:
        if not data_loader:
            return jsonify({'error': 'System not initialized'}), 500
        
        stats = data_loader.get_statistics()
        
        return jsonify({
            'total_records': stats['total_records'],
            'num_features': len(stats['features']),
            'features': stats['features'],
            'disease_distribution': stats['target_distribution'],
            'records_with_disease': stats['target_distribution'].get(1, 0) if stats['target_distribution'] else 0,
            'records_without_disease': stats['target_distribution'].get(0, 0) if stats['target_distribution'] else 0
        })
    
    except Exception as e:
        logger.error(f"Stats error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/examples', methods=['GET'])
def examples_endpoint():
    """Get example queries."""
    examples = [
        "How many patients have heart disease?",
        "What are the risk factors for heart disease?",
        "Show me demographics of patients in the dataset",
        "What heart disease diagnostic criteria are used?",
        "How does age affect heart disease prevalence?"
    ]
    return jsonify({'examples': examples})

@app.route('/api/health', methods=['GET'])
def health_endpoint():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy' if rag_pipeline else 'initializing',
        'initialized': rag_pipeline is not None
    })

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors."""
    return jsonify({'error': 'Server error'}), 500

if __name__ == '__main__':
    # Initialize system
    print("Initializing RAG Heart Disease System...")
    if initialize_from_saved():
        print("✓ System ready!")
        print("Starting Flask app on http://localhost:5000")
        app.run(debug=True, host='0.0.0.0', port=5000)
    else:
        print("✗ Failed to initialize system")

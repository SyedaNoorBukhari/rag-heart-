from flask import Flask, request, jsonify
from flask_cors import CORS
from rag import RAGSystem
import os

app = Flask(__name__)
CORS(app)

# Initialize RAG system
rag = RAGSystem()

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy"}), 200

@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Endpoint for RAG-based heart health queries
    Expected payload: {"message": "user question"}
    """
    data = request.json
    user_message = data.get('message', '')
    
    if not user_message:
        return jsonify({"error": "Message required"}), 400
    
    try:
        response = rag.query(user_message)
        return jsonify({
            "response": response,
            "message": user_message
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/initialize', methods=['POST'])
def initialize():
    """Initialize RAG system with heart dataset"""
    try:
        rag.initialize_from_csv('data/heart_dataset.csv')
        return jsonify({"status": "RAG system initialized"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

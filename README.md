# ❤️ Heart Health RAG Project

An AI-powered Retrieval Augmented Generation (RAG) system for heart health insights with an interactive 3D visualization.

## Project Structure

```
heart-rag-project/
├── backend/                      # Flask + RAG API
│   ├── app.py                   # Flask application
│   ├── rag.py                   # RAG logic (ChromaDB + LangChain)
│   ├── data/
│   │    └── heart_dataset.csv   # Heart health dataset
│   ├── chroma_db/               # Vector database storage
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/                    # React + Three.js UI
│   ├── src/
│   │    ├── App.jsx            # Main app component
│   │    ├── Chat.jsx           # Chat interface
│   │    ├── main.jsx           # React entry point
│   │    ├── App.css
│   │    ├── Chat.css
│   │    └── components/
│   │         └── Heart3D.jsx   # 3D heart visualization
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── .gitignore
│
└── README.md
```

## Features

- **RAG System**: Retrieves relevant heart health information from a CSV dataset using ChromaDB
- **LLM Integration**: Uses Ollama (Llama2) for natural language queries
- **3D Visualization**: Interactive rotating heart built with Three.js
- **Real-time Chat**: Ask health-related questions and get AI-powered responses
- **Responsive Design**: Works on desktop and mobile devices

## Prerequisites

- Python 3.9+
- Node.js 16+
- Ollama (for LLM) - Download from [ollama.ai](https://ollama.ai)

## Setup Instructions

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a Python virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Start the Flask server:
```bash
python app.py
```

The backend will run on `http://localhost:5000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will run on `http://localhost:3000`

## API Endpoints

- `GET /api/health` - Health check
- `POST /api/initialize` - Initialize RAG system with CSV data
- `POST /api/chat` - Send a query to the RAG system

**Example Chat Request:**
```json
{
  "message": "What are the risk factors for heart disease?"
}
```

## Docker Deployment

Build and run with Docker:

```bash
docker build -t heart-rag-backend ./backend
docker run -p 5000:5000 heart-rag-backend
```

## Technologies Used

### Backend
- **Flask**: Web framework
- **ChromaDB**: Vector database
- **LangChain**: RAG framework
- **Ollama**: Local LLM
- **Pandas**: Data processing

### Frontend
- **React**: UI library
- **Three.js**: 3D graphics
- **Vite**: Build tool
- **CSS3**: Styling

## Future Enhancements

- [ ] Add more heart health datasets
- [ ] Implement user authentication
- [ ] Add data visualization charts
- [ ] Support multiple languages
- [ ] Add voice input/output
- [ ] Implement session history

## License

MIT License - Feel free to use this project

## Support

For issues and questions, please create an issue in the repository.

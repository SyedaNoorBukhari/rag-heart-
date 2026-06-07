import chromadb
import pandas as pd
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.llms import Ollama
from langchain.chains import RetrievalQA
from langchain.vectorstores import Chroma
from langchain.document_loaders.csv_loader import CSVLoader
from langchain.text_splitter import CharacterTextSplitter

class RAGSystem:
    def __init__(self):
        """Initialize RAG system with embeddings and LLM"""
        self.embeddings = HuggingFaceEmbeddings()
        self.llm = Ollama(model="llama2")  # or use any LLM
        self.vectorstore = None
        self.qa_chain = None
        self.db_path = "chroma_db"
    
    def initialize_from_csv(self, csv_path):
        """Load CSV data and create vector store"""
        # Load CSV
        df = pd.read_csv(csv_path)
        
        # Create documents from CSV
        documents = []
        for idx, row in df.iterrows():
            doc_content = " ".join([f"{col}: {val}" for col, val in row.items()])
            documents.append({"page_content": doc_content})
        
        # Split and create embeddings
        self.vectorstore = Chroma.from_documents(
            documents=documents,
            embedding=self.embeddings,
            persist_directory=self.db_path
        )
        
        # Create QA chain
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.vectorstore.as_retriever()
        )
    
    def query(self, question):
        """Query the RAG system"""
        if not self.qa_chain:
            return "RAG system not initialized. Please initialize first."
        
        try:
            response = self.qa_chain.run(question)
            return response
        except Exception as e:
            return f"Error processing query: {str(e)}"

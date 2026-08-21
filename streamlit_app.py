"""
Streamlit app for the Heart Health RAG System.
Reuses the existing data_loader.py, vector_store.py, and rag_pipeline.py
(FAISS + sentence-transformers retrieval, template-based generation — no
Ollama / external LLM required, so this deploys cleanly on Streamlit Cloud).
"""

import streamlit as st
import os
from data_loader import HeartDiseaseDataLoader
from vector_store import VectorStore
from rag_pipeline import RAGPipeline

st.set_page_config(page_title="Heart Health RAG", page_icon="❤️", layout="centered")


@st.cache_resource(show_spinner="Loading dataset and building the index...")
def load_system():
    csv_path = os.path.join(os.path.dirname(__file__), "data", "heart_disease.csv")
    data_loader = HeartDiseaseDataLoader(csv_path)
    data_loader.load_data()

    documents = data_loader.create_documents()
    vector_store = VectorStore()
    vector_store.add_documents(documents)

    rag_pipeline = RAGPipeline(vector_store, data_loader)
    return data_loader, rag_pipeline


data_loader, rag_pipeline = load_system()

st.title("❤️ Heart Health RAG")
st.caption("Ask questions about the heart disease dataset — powered by a FAISS retrieval + RAG pipeline.")

examples = [
    "How many patients have heart disease?",
    "What are the risk factors for heart disease?",
    "Show me demographics of patients in the dataset",
    "How does age affect heart disease prevalence?",
]

with st.sidebar:
    st.subheader("Try an example")
    for ex in examples:
        if st.button(ex, use_container_width=True):
            st.session_state["pending_query"] = ex

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

query = st.chat_input("Ask about the heart disease dataset...")
if "pending_query" in st.session_state:
    query = st.session_state.pop("pending_query")

if query:
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    with st.chat_message("assistant"):
        with st.spinner("Retrieving relevant records..."):
            result = rag_pipeline.answer(query, k=5)
        st.markdown(result["answer"])
        with st.expander(f"Retrieved {result['num_retrieved']} records"):
            for doc in result["retrieved_documents"]:
                st.text(doc.get("content", ""))
    st.session_state.messages.append({"role": "assistant", "content": result["answer"]})

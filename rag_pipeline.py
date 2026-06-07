from typing import List, Dict, Any
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RAGPipeline:
    """
    Retrieval-Augmented Generation pipeline for heart disease data.
    Combines document retrieval with generation for Q&A.
    """
    
    def __init__(self, vector_store, data_loader):
        """
        Initialize RAG pipeline.
        
        Args:
            vector_store: VectorStore instance for retrieval
            data_loader: HeartDiseaseDataLoader instance for data info
        """
        self.vector_store = vector_store
        self.data_loader = data_loader
        self.query_templates = self._initialize_query_templates()
    
    def _initialize_query_templates(self) -> Dict[str, str]:
        """Initialize common query templates and patterns."""
        return {
            'symptoms': 'symptoms chest pain angina',
            'risk_factors': 'age cholesterol blood pressure',
            'demographics': 'age gender male female',
            'heart_disease': 'heart disease diagnosis cardiovascular',
            'statistics': 'statistics patients count percentage'
        }
    
    def retrieve(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents for a query.
        
        Args:
            query: User query
            k: Number of documents to retrieve
            
        Returns:
            List of relevant documents
        """
        logger.info(f"Retrieving documents for query: {query}")
        results = self.vector_store.search(query, k=k)
        logger.info(f"Retrieved {len(results)} documents")
        return results
    
    def generate_answer(self, query: str, retrieved_docs: List[Dict[str, Any]]) -> str:
        """
        Generate an answer based on retrieved documents.
        
        Args:
            query: Original user query
            retrieved_docs: Retrieved documents
            
        Returns:
            Generated answer string
        """
        if not retrieved_docs:
            return "No relevant documents found for your query."
        
        # Build context from retrieved documents
        context = self._build_context(retrieved_docs, query)
        
        # Generate response based on query type
        response = self._generate_response(query, context, retrieved_docs)
        
        return response
    
    def _build_context(self, docs: List[Dict[str, Any]], query: str) -> str:
        """Build context string from retrieved documents."""
        context_parts = [f"Based on {len(docs)} relevant patient records:\n"]
        
        for i, doc in enumerate(docs, 1):
            confidence = f"({100 - doc.get('score', 0):.1f}% match)" if 'score' in doc else ""
            context_parts.append(f"\n[Record {i}] {confidence}")
            context_parts.append(doc.get('content', 'N/A')[:500])
        
        return "\n".join(context_parts)
    
    def _generate_response(self, query: str, context: str, docs: List[Dict[str, Any]]) -> str:
        """Generate response based on query and context."""
        query_lower = query.lower()
        
        # Analyze retrieved documents
        disease_count = sum(1 for doc in docs if doc.get('metadata', {}).get('has_heart_disease') == 'Yes')
        healthy_count = len(docs) - disease_count
        avg_age = np.mean([doc.get('metadata', {}).get('age', 0) for doc in docs if isinstance(doc.get('metadata', {}).get('age'), (int, float))])
        
        # Generate type-specific responses
        if any(word in query_lower for word in ['how many', 'count', 'percentage', 'statistics']):
            return self._answer_statistical_query(docs, disease_count, healthy_count)
        elif any(word in query_lower for word in ['risk', 'factor', 'symptoms', 'sign']):
            return self._answer_risk_query(docs, disease_count, avg_age)
        elif any(word in query_lower for word in ['disease', 'diagnosis', 'heart']):
            return self._answer_disease_query(docs, disease_count, healthy_count)
        elif any(word in query_lower for word in ['age', 'demographic', 'gender']):
            return self._answer_demographic_query(docs, avg_age)
        else:
            return self._answer_general_query(query, context, docs)
    
    def _answer_statistical_query(self, docs: List[Dict], disease_count: int, healthy_count: int) -> str:
        """Answer statistical queries."""
        total = len(docs)
        disease_pct = (disease_count / total * 100) if total > 0 else 0
        
        return f"""
Based on the retrieved patient records ({total} patients):
- Patients with heart disease: {disease_count} ({disease_pct:.1f}%)
- Patients without heart disease: {healthy_count} ({100-disease_pct:.1f}%)

This data is from a sample of the heart disease dataset. The overall disease prevalence 
in the dataset provides insights into cardiac health patterns.
"""
    
    def _answer_risk_query(self, docs: List[Dict], disease_count: int, avg_age: float) -> str:
        """Answer risk factor queries."""
        return f"""
Risk Factor Analysis from Retrieved Records:
- Average age of patients: {avg_age:.1f} years
- Patients with disease in sample: {disease_count}
- Key monitored factors: blood pressure, cholesterol, heart rate, chest pain type

Common risk factors for heart disease include:
1. Age (typically increases with age)
2. High cholesterol and blood pressure
3. Smoking and sedentary lifestyle
4. Diabetes and family history
5. Obesity and stress

Consider consulting medical professionals for personalized risk assessment.
"""
    
    def _answer_disease_query(self, docs: List[Dict], disease_count: int, healthy_count: int) -> str:
        """Answer disease diagnosis queries."""
        return f"""
Heart Disease Analysis:
- Records with disease detected: {disease_count}
- Records without disease: {healthy_count}

Heart disease is typically diagnosed through:
1. Physical examination and medical history
2. Electrocardiogram (ECG)
3. Stress tests
4. Cardiac imaging (CT, MRI)
5. Blood tests and cholesterol screening

Early detection through regular screening is crucial for effective treatment and management.
"""
    
    def _answer_demographic_query(self, docs: List[Dict], avg_age: float) -> str:
        """Answer demographic queries."""
        male_count = sum(1 for doc in docs if doc.get('metadata', {}).get('sex') == 'Male')
        female_count = len(docs) - male_count
        
        return f"""
Demographic Information from Retrieved Records:
- Average age: {avg_age:.1f} years
- Male patients: {male_count}
- Female patients: {female_count}

Demographics play a role in heart disease prevalence. The dataset includes a diverse
range of ages and genders, reflecting real-world patient populations.
"""
    
    def _answer_general_query(self, query: str, context: str, docs: List[Dict]) -> str:
        """Answer general queries."""
        return f"""
Query: {query}

Found {len(docs)} relevant patient records:
{context}

The retrieved records show various cardiac health profiles. For specific medical advice,
please consult with a qualified healthcare provider.
"""
    
    def answer(self, query: str, k: int = 5) -> Dict[str, Any]:
        """
        Complete RAG pipeline: retrieve and generate answer.
        
        Args:
            query: User question
            k: Number of documents to retrieve
            
        Returns:
            Dictionary with query, retrieved docs, and generated answer
        """
        # Retrieve
        retrieved_docs = self.retrieve(query, k=k)
        
        # Generate
        answer = self.generate_answer(query, retrieved_docs)
        
        return {
            'query': query,
            'answer': answer,
            'retrieved_documents': retrieved_docs,
            'num_retrieved': len(retrieved_docs)
        }


# Import numpy for calculations
import numpy as np

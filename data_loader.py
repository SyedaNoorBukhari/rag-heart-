import pandas as pd
import numpy as np
from typing import List, Dict, Any
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HeartDiseaseDataLoader:
    """
    Loads and preprocesses the heart disease dataset.
    """
    
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self.df = None
        self.feature_descriptions = {
            'age': 'Age in years',
            'sex': 'Sex (1=male, 0=female)',
            'cp': 'Chest pain type (1-4)',
            'trestbps': 'Resting blood pressure (mmHg)',
            'chol': 'Serum cholesterol (mg/dl)',
            'fbs': 'Fasting blood sugar (1 if >120 mg/dl, 0 otherwise)',
            'restecg': 'Resting electrocardiographic results',
            'thalach': 'Maximum heart rate achieved',
            'exang': 'Exercise induced angina (1=yes, 0=no)',
            'oldpeak': 'ST depression induced by exercise',
            'slope': 'Slope of peak exercise ST segment',
            'ca': 'Number of major vessels colored by fluoroscopy',
            'thal': 'Thalassemia type',
            'num': 'Diagnosis of heart disease (0=none, 1-4=increasing severity)',
            'target_binary': 'Heart disease present (1=yes, 0=no)'
        }
        
    def load_data(self) -> pd.DataFrame:
        """Load the CSV file."""
        try:
            self.df = pd.read_csv(self.csv_path)
            logger.info(f"Loaded {len(self.df)} records from {self.csv_path}")
            logger.info(f"Columns: {list(self.df.columns)}")
            return self.df
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            raise
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get basic statistics about the dataset."""
        if self.df is None:
            self.load_data()
        
        stats = {
            'total_records': len(self.df),
            'features': list(self.df.columns),
            'missing_values': self.df.isnull().sum().to_dict(),
            'target_distribution': self.df['target_binary'].value_counts().to_dict() if 'target_binary' in self.df else None,
            'numerical_summary': self.df.describe().to_dict()
        }
        return stats
    
    def get_feature_info(self, feature_name: str) -> str:
        """Get description for a specific feature."""
        return self.feature_descriptions.get(feature_name, f"Information about {feature_name}")
    
    def create_documents(self) -> List[Dict[str, str]]:
        """
        Convert dataframe rows into document format for RAG.
        Each row becomes a document with patient information.
        """
        documents = []
        
        for idx, row in self.df.iterrows():
            # Create a document for each patient
            doc_text = self._format_patient_record(row)
            documents.append({
                'id': str(idx),
                'content': doc_text,
                'metadata': {
                    'record_index': idx,
                    'age': row.get('age', 'N/A'),
                    'sex': 'Male' if row.get('sex') == 1 else 'Female',
                    'target_binary': int(row.get('target_binary', 0)),
                    'has_heart_disease': 'Yes' if row.get('target_binary') == 1 else 'No'
                }
            })
        
        logger.info(f"Created {len(documents)} documents from dataset")
        return documents
    
    def _format_patient_record(self, row: pd.Series) -> str:
        """Format a single patient record as text."""
        text_parts = [
            f"Patient Record #{row.name}",
            f"Age: {row.get('age', 'Unknown')} years",
            f"Sex: {'Male' if row.get('sex') == 1 else 'Female'}",
            f"Chest Pain Type: {row.get('cp', 'Unknown')}",
            f"Resting Blood Pressure: {row.get('trestbps', 'Unknown')} mmHg",
            f"Serum Cholesterol: {row.get('chol', 'Unknown')} mg/dl",
            f"Fasting Blood Sugar: {'High (>120)' if row.get('fbs') == 1 else 'Normal'}",
            f"Maximum Heart Rate: {row.get('thalach', 'Unknown')} bpm",
            f"Exercise Induced Angina: {'Yes' if row.get('exang') == 1 else 'No'}",
            f"ST Depression: {row.get('oldpeak', 'Unknown')}",
            f"Heart Disease Present: {'Yes' if row.get('target_binary') == 1 else 'No'}"
        ]
        return "\n".join(text_parts)
    
    def get_patients_with_disease(self) -> pd.DataFrame:
        """Get records of patients with heart disease."""
        if self.df is None:
            self.load_data()
        return self.df[self.df['target_binary'] == 1]
    
    def get_patients_without_disease(self) -> pd.DataFrame:
        """Get records of patients without heart disease."""
        if self.df is None:
            self.load_data()
        return self.df[self.df['target_binary'] == 0]

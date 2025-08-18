import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import joblib
import os
import logging

class HeartDiseaseModel:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.model_path = 'heart_disease_model.pkl'
        self.scaler_path = 'heart_disease_scaler.pkl'
        self._load_or_train_model()
    
    def _create_synthetic_data(self):
        """Create synthetic training data for the heart disease model"""
        np.random.seed(42)
        n_samples = 1000
        
        # Generate synthetic data based on Cleveland Heart Disease dataset structure
        data = {
            'age': np.random.randint(29, 80, n_samples),
            'sex': np.random.choice([0, 1], n_samples),
            'cp': np.random.choice([0, 1, 2, 3], n_samples),
            'trestbps': np.random.randint(90, 200, n_samples),
            'chol': np.random.randint(120, 600, n_samples),
            'fbs': np.random.choice([0, 1], n_samples, p=[0.85, 0.15]),
            'restecg': np.random.choice([0, 1, 2], n_samples, p=[0.5, 0.4, 0.1]),
            'thalach': np.random.randint(71, 202, n_samples),
            'exang': np.random.choice([0, 1], n_samples, p=[0.7, 0.3]),
            'oldpeak': np.random.uniform(0, 6.2, n_samples),
            'slope': np.random.choice([0, 1, 2], n_samples),
            'ca': np.random.choice([0, 1, 2, 3], n_samples, p=[0.6, 0.25, 0.1, 0.05]),
            'thal': np.random.choice([1, 2, 3], n_samples, p=[0.2, 0.6, 0.2])
        }
        
        df = pd.DataFrame(data)
        
        # Create target variable with realistic correlations
        # Higher risk factors increase probability of heart disease
        risk_score = (
            (df['age'] > 60) * 0.3 +
            (df['sex'] == 1) * 0.2 +  # Male higher risk
            (df['cp'].isin([1, 2])) * 0.4 +  # Chest pain types
            (df['trestbps'] > 140) * 0.3 +
            (df['chol'] > 240) * 0.2 +
            (df['fbs'] == 1) * 0.1 +
            (df['exang'] == 1) * 0.3 +
            (df['oldpeak'] > 2) * 0.4 +
            (df['ca'] > 0) * 0.5 +
            (df['thal'] == 2) * 0.3
        )
        
        # Add some randomness
        risk_score += np.random.normal(0, 0.2, n_samples)
        target = (risk_score > 1.5).astype(int)
        
        df['target'] = target
        return df
    
    def _load_or_train_model(self):
        """Load existing model or train a new one"""
        if os.path.exists(self.model_path) and os.path.exists(self.scaler_path):
            try:
                self.model = joblib.load(self.model_path)
                self.scaler = joblib.load(self.scaler_path)
                logging.info("Modelo de machine learning carregado com sucesso.")
                return
            except Exception as e:
                logging.warning(f"Erro ao carregar modelo: {e}. Treinando novo modelo.")
        
        # Train new model
        logging.info("Treinando novo modelo de machine learning...")
        df = self._create_synthetic_data()
        
        X = df.drop('target', axis=1)
        y = df['target']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            class_weight='balanced'
        )
        self.model.fit(X_train_scaled, y_train)
        
        # Save model and scaler
        joblib.dump(self.model, self.model_path)
        joblib.dump(self.scaler, self.scaler_path)
        
        # Log performance
        train_score = self.model.score(X_train_scaled, y_train)
        test_score = self.model.score(X_test_scaled, y_test)
        logging.info(f"Modelo treinado - Score treino: {train_score:.3f}, Score teste: {test_score:.3f}")
    
    def predict_risk(self, user_data):
        """Predict heart disease risk based on user data"""
        try:
            if self.model is None or self.scaler is None:
                logging.error("Modelo não carregado")
                return None

            # Create DataFrame with all expected columns
            default_values = {
                'age': 50,
                'sex': 1,
                'cp': 0,
                'trestbps': 120,
                'chol': 200,
                'fbs': 0,
                'restecg': 0,
                'thalach': 150,
                'exang': 0,
                'oldpeak': 1.0,
                'slope': 1,
                'ca': 0,
                'thal': 2
            }

            # Update with user data
            default_values.update(user_data)

            # Convert to DataFrame
            df = pd.DataFrame([default_values])

            # Convert strings to numbers if needed
            for col in ['cp', 'fbs', 'restecg', 'exang', 'slope', 'ca', 'thal']:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')

            # Scale the features
            scaled_data = self.scaler.transform(df)

            # Make prediction - get probability of heart disease (class 1)
            prediction_proba = self.model.predict_proba(scaled_data)[0][1]
            
            # Convert numpy float to regular Python float and round
            risk_percentage = float(round(prediction_proba * 100, 2))
            
            return risk_percentage

        except Exception as e:
            logging.error(f"Erro na predição: {str(e)}")
            return None
    
    def get_risk_category(self, risk_percentage):
        """Get risk category based on percentage"""
        if risk_percentage < 30:
            return 'baixo'
        elif risk_percentage < 70:
            return 'moderado'
        else:
            return 'alto'
    
    def generate_feedback(self, risk_percentage, user_data):
        """Generate personalized feedback based on risk assessment"""
        category = self.get_risk_category(risk_percentage)
        
        if category == 'baixo':
            feedback = (
                "Baixo risco de doença cardíaca. Continue mantendo seus hábitos saudáveis! "
                "Recomendamos manter uma dieta equilibrada, exercitar-se regularmente e "
                "fazer check-ups médicos anuais."
            )
        elif category == 'moderado':
            feedback = (
                "Risco moderado de doença cardíaca. Recomendamos algumas melhorias no estilo de vida: "
                "consulte um cardiologista, melhore a dieta, aumente a atividade física e "
                "monitore regularmente a pressão arterial e colesterol."
            )
        else:
            feedback = (
                "Alto risco de doença cardíaca. É importante procurar um cardiologista "
                "imediatamente para avaliação detalhada. Não ignore sintomas como dor no peito, "
                "falta de ar ou fadiga excessiva."
            )
        
        # Add specific recommendations based on user data
        recommendations = []
        
        if user_data.get('trestbps', 0) > 140:
            recommendations.append("Monitore sua pressão arterial regularmente")
        
        if user_data.get('chol', 0) > 240:
            recommendations.append("Considere reduzir o colesterol através de dieta e exercícios")
        
        if user_data.get('exang', 0) == 1:
            recommendations.append("Evite exercícios intensos sem supervisão médica")
        
        if recommendations:
            feedback += f"\n\nRecomendações específicas: {', '.join(recommendations)}."
        
        return feedback

# Global model instance
heart_model = HeartDiseaseModel()

"""
Machine Learning Pipeline for Gene Expression Classification
Uses PCA for dimensionality reduction and XGBoost for classification
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.decomposition import PCA
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import xgboost as xgb
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

class GeneExpressionMLPipeline:
    def __init__(self, data_file="processed_data.csv", labels_file="labels.csv"):
        self.data_file = data_file
        self.labels_file = labels_file
        self.X = None
        self.y = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.scaler = StandardScaler()
        self.pca = None
        self.model = None
        self.label_encoder = LabelEncoder()
        self.gene_names = None
        self.feature_names = None
        
    def load_data(self):
        """Load processed data and labels"""
        print("Loading data...")
        self.X = pd.read_csv(self.data_file, index_col=0)
        labels_df = pd.read_csv(self.labels_file, index_col=0)
        self.y = labels_df['Condition'].values
        
        # Encode labels
        self.y = self.label_encoder.fit_transform(self.y)
        
        self.gene_names = self.X.columns.tolist()
        
        print(f"Data shape: {self.X.shape}")
        print(f"Number of classes: {len(np.unique(self.y))}")
        print(f"Classes: {self.label_encoder.classes_}")
        print(f"Class distribution: {pd.Series(self.y).value_counts().to_dict()}")
        
        return self.X, self.y
    
    def split_data(self, test_size=0.2, random_state=42):
        """Split data into train and test sets"""
        print(f"\nSplitting data (test_size={test_size})...")
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            self.X, self.y, test_size=test_size, random_state=random_state, stratify=self.y
        )
        print(f"Train set: {self.X_train.shape}")
        print(f"Test set: {self.X_test.shape}")
        return self.X_train, self.X_test, self.y_train, self.y_test
    
    def apply_pca(self, n_components=0.95, fit_on_train=True):
        """Apply PCA for dimensionality reduction"""
        print(f"\nApplying PCA (n_components={n_components})...")
        
        # Scale the data
        if fit_on_train:
            X_train_scaled = self.scaler.fit_transform(self.X_train)
            X_test_scaled = self.scaler.transform(self.X_test)
        else:
            X_scaled = self.scaler.fit_transform(self.X)
            X_train_scaled = self.scaler.transform(self.X_train)
            X_test_scaled = self.scaler.transform(self.X_test)
        
        # Apply PCA
        if isinstance(n_components, float):
            # Use variance explained
            self.pca = PCA(n_components=n_components)
        else:
            self.pca = PCA(n_components=min(n_components, X_train_scaled.shape[1]))
        
        self.X_train = self.pca.fit_transform(X_train_scaled)
        self.X_test = self.pca.transform(X_test_scaled)
        
        # Convert to DataFrame for easier handling
        self.X_train = pd.DataFrame(
            self.X_train,
            columns=[f'PC{i+1}' for i in range(self.X_train.shape[1])]
        )
        self.X_test = pd.DataFrame(
            self.X_test,
            columns=[f'PC{i+1}' for i in range(self.X_test.shape[1])]
        )
        
        self.feature_names = self.X_train.columns.tolist()
        
        explained_variance = self.pca.explained_variance_ratio_
        print(f"Number of components: {len(explained_variance)}")
        print(f"Variance explained: {explained_variance.sum():.4f}")
        print(f"First 5 components explain: {explained_variance[:5].sum():.4f}")
        
        return self.X_train, self.X_test
    
    def train_xgboost(self, n_estimators=200, max_depth=6, learning_rate=0.1, 
                     random_state=42, use_gpu=False):
        """Train XGBoost classifier"""
        print(f"\nTraining XGBoost...")
        print(f"Parameters: n_estimators={n_estimators}, max_depth={max_depth}, learning_rate={learning_rate}")
        
        # Convert to numpy arrays
        X_train_array = self.X_train.values
        X_test_array = self.X_test.values
        
        # Create XGBoost model
        params = {
            'objective': 'multi:softprob',
            'num_class': len(np.unique(self.y_train)),
            'max_depth': max_depth,
            'learning_rate': learning_rate,
            'n_estimators': n_estimators,
            'random_state': random_state,
            'eval_metric': 'mlogloss',
            'tree_method': 'hist'
        }
        
        if use_gpu:
            params['tree_method'] = 'gpu_hist'
        
        self.model = xgb.XGBClassifier(**params)
        
        # Train with early stopping (XGBoost 2.0+ uses different syntax)
        try:
            # Try new XGBoost 2.0+ syntax
            self.model.fit(
                X_train_array, self.y_train,
                eval_set=[(X_test_array, self.y_test)],
                early_stopping_rounds=20,
                verbose=False
            )
        except TypeError:
            # Fall back to older syntax or without early stopping
            self.model.fit(
                X_train_array, self.y_train,
                eval_set=[(X_test_array, self.y_test)],
                verbose=False
            )
        
        print("Training complete!")
        return self.model
    
    def evaluate_model(self):
        """Evaluate the trained model"""
        print("\nEvaluating model...")
        
        # Predictions
        y_train_pred = self.model.predict(self.X_train.values)
        y_test_pred = self.model.predict(self.X_test.values)
        
        # Calculate accuracies
        train_accuracy = accuracy_score(self.y_train, y_train_pred)
        test_accuracy = accuracy_score(self.y_test, y_test_pred)
        
        print(f"\nTrain Accuracy: {train_accuracy:.4f} ({train_accuracy*100:.2f}%)")
        print(f"Test Accuracy: {test_accuracy:.4f} ({test_accuracy*100:.2f}%)")
        
        # Classification report
        print("\nClassification Report (Test Set):")
        print(classification_report(
            self.y_test, y_test_pred,
            target_names=self.label_encoder.classes_
        ))
        
        # Confusion matrix
        cm = confusion_matrix(self.y_test, y_test_pred)
        print("\nConfusion Matrix:")
        print(cm)
        
        # Cross-validation
        print("\nPerforming cross-validation...")
        cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
        cv_scores = cross_val_score(
            self.model, self.X_train.values, self.y_train,
            cv=cv, scoring='accuracy'
        )
        print(f"CV Accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std()*2:.4f})")
        
        return {
            'train_accuracy': train_accuracy,
            'test_accuracy': test_accuracy,
            'cv_accuracy': cv_scores.mean(),
            'cv_std': cv_scores.std()
        }
    
    def get_feature_importance(self, top_n=20):
        """Get feature importance from XGBoost"""
        importance = self.model.feature_importances_
        feature_importance = pd.DataFrame({
            'feature': self.feature_names,
            'importance': importance
        }).sort_values('importance', ascending=False)
        
        print(f"\nTop {top_n} Most Important Features:")
        print(feature_importance.head(top_n))
        
        return feature_importance
    
    def save_model(self, model_dir="models"):
        """Save the trained model and preprocessors"""
        import os
        os.makedirs(model_dir, exist_ok=True)
        
        print(f"\nSaving model to {model_dir}...")
        joblib.dump(self.model, f"{model_dir}/xgboost_model.pkl")
        joblib.dump(self.scaler, f"{model_dir}/scaler.pkl")
        joblib.dump(self.pca, f"{model_dir}/pca.pkl")
        joblib.dump(self.label_encoder, f"{model_dir}/label_encoder.pkl")
        
        # Save feature names and gene names
        pd.Series(self.feature_names).to_csv(f"{model_dir}/feature_names.csv")
        pd.Series(self.gene_names).to_csv(f"{model_dir}/gene_names.csv")
        
        print("Model saved successfully!")
    
    def load_model(self, model_dir="models"):
        """Load a saved model and preprocessors"""
        print(f"Loading model from {model_dir}...")
        self.model = joblib.load(f"{model_dir}/xgboost_model.pkl")
        self.scaler = joblib.load(f"{model_dir}/scaler.pkl")
        self.pca = joblib.load(f"{model_dir}/pca.pkl")
        self.label_encoder = joblib.load(f"{model_dir}/label_encoder.pkl")
        self.feature_names = pd.read_csv(f"{model_dir}/feature_names.csv", index_col=0).iloc[:, 0].tolist()
        self.gene_names = pd.read_csv(f"{model_dir}/gene_names.csv", index_col=0).iloc[:, 0].tolist()
        print("Model loaded successfully!")
    
    def predict(self, X):
        """Make predictions on new data"""
        # Scale
        X_scaled = self.scaler.transform(X)
        # Apply PCA
        X_pca = self.pca.transform(X_scaled)
        # Predict
        predictions = self.model.predict(X_pca)
        probabilities = self.model.predict_proba(X_pca)
        
        # Convert back to class names
        predicted_classes = self.label_encoder.inverse_transform(predictions)
        
        return predicted_classes, probabilities

if __name__ == "__main__":
    # Initialize pipeline
    pipeline = GeneExpressionMLPipeline()
    
    # Load data
    pipeline.load_data()
    
    # Split data
    pipeline.split_data()
    
    # Apply PCA
    pipeline.apply_pca(n_components=0.95)
    
    # Train XGBoost
    pipeline.train_xgboost(n_estimators=300, max_depth=8, learning_rate=0.05)
    
    # Evaluate
    results = pipeline.evaluate_model()
    
    # Get feature importance
    pipeline.get_feature_importance()
    
    # Save model
    pipeline.save_model()
    
    print("\n" + "="*50)
    print("Pipeline execution complete!")
    print(f"Final Test Accuracy: {results['test_accuracy']*100:.2f}%")
    print("="*50)


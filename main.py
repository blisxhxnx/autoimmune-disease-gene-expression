"""
Main script to run the complete ML pipeline
"""

import os
import sys
from data_preprocessing import GeneExpressionPreprocessor
from ml_pipeline import GeneExpressionMLPipeline

def main():
    print("="*60)
    print("Gene Expression Classification Pipeline")
    print("="*60)
    
    # Step 1: Data Preprocessing
    print("\n[STEP 1] Data Preprocessing")
    print("-"*60)
    preprocessor = GeneExpressionPreprocessor()
    preprocessor.load_metadata()
    
    # Load data (you can adjust max_datasets based on your needs)
    # For faster processing, start with fewer datasets
    # max_genes_per_dataset filters out datasets with >50K genes (too large/incompatible)
    preprocessor.load_gene_expression_data(max_datasets=15, max_genes_per_dataset=50000)
    preprocessor.preprocess_data(min_samples_per_class=3)
    preprocessor.save_processed_data()
    
    # Step 2: ML Pipeline
    print("\n[STEP 2] Machine Learning Pipeline")
    print("-"*60)
    pipeline = GeneExpressionMLPipeline()
    pipeline.load_data()
    pipeline.split_data(test_size=0.2)
    
    # Apply PCA - using 0.95 to retain 95% variance
    pipeline.apply_pca(n_components=0.95)
    
    # Train XGBoost with optimized parameters
    pipeline.train_xgboost(
        n_estimators=300,
        max_depth=8,
        learning_rate=0.05,
        random_state=42
    )
    
    # Evaluate model
    results = pipeline.evaluate_model()
    
    # Get feature importance
    feature_importance = pipeline.get_feature_importance(top_n=30)
    
    # Save model
    pipeline.save_model()
    
    # Step 3: Generate summary
    print("\n[STEP 3] Summary")
    print("-"*60)
    print(f"[OK] Data preprocessing complete")
    print(f"[OK] Model trained successfully")
    print(f"[OK] Test Accuracy: {results['test_accuracy']*100:.2f}%")
    print(f"[OK] Cross-validation Accuracy: {results['cv_accuracy']*100:.2f}% (+/- {results['cv_std']*100:.2f}%)")
    
    if results['test_accuracy'] >= 0.80:
        print(f"\nSUCCESS: Model achieved target accuracy of 80%+!")
    else:
        print(f"\nModel accuracy is below 80%. Consider:")
        print("   - Loading more datasets")
        print("   - Adjusting hyperparameters")
        print("   - Trying different feature selection methods")
    
    print("\n" + "="*60)
    print("Pipeline execution complete!")
    print("="*60)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\nError: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


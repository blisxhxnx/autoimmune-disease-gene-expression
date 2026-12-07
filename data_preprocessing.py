"""
Data Preprocessing Script for Gene Expression Analysis
This script loads, processes, and prepares gene expression data for ML modeling
"""

import pandas as pd
import numpy as np
import zipfile
import os
from pathlib import Path
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.impute import SimpleImputer
import warnings
warnings.filterwarnings('ignore')

class GeneExpressionPreprocessor:
    def __init__(self, data_dir="ADEx_data(1)", metadata_file="ADEx_data(1)/metadata.tsv"):
        self.data_dir = data_dir
        self.metadata_file = metadata_file
        self.metadata = None
        self.raw_data = []
        self.processed_data = None
        self.labels = None
        self.gene_names = None
        
    def load_metadata(self):
        """Load metadata file containing sample information"""
        print("Loading metadata...")
        self.metadata = pd.read_csv(self.metadata_file, sep='\t')
        print(f"Loaded {len(self.metadata)} samples from metadata")
        print(f"Conditions: {self.metadata['Condition'].value_counts().to_dict()}")
        return self.metadata
    
    def load_gene_expression_data(self, max_datasets=None, max_genes_per_dataset=50000):
        """Load gene expression data from zip files"""
        print("\nLoading gene expression data...")
        zip_files = [f for f in os.listdir(self.data_dir) if f.endswith('.zip')]
        
        if max_datasets:
            zip_files = zip_files[:max_datasets]
        
        print(f"Processing {len(zip_files)} datasets...")
        print(f"Filtering out datasets with more than {max_genes_per_dataset} genes for efficiency...")
        
        all_data = []
        sample_to_condition = {}
        skipped_large = 0
        
        for zip_file in zip_files:
            try:
                zip_path = os.path.join(self.data_dir, zip_file)
                with zipfile.ZipFile(zip_path, 'r') as z:
                    # Get the TSV file inside
                    tsv_files = [f for f in z.namelist() if f.endswith('.tsv')]
                    if not tsv_files:
                        continue
                    
                    # Read the TSV file
                    with z.open(tsv_files[0]) as f:
                        df = pd.read_csv(f, sep='\t', index_col=0)
                        
                        # Transpose so samples are rows and genes are columns
                        df = df.T
                        
                        # Skip datasets with too many genes (likely incompatible)
                        if df.shape[1] > max_genes_per_dataset:
                            skipped_large += 1
                            print(f"  Skipped {zip_file}: Too many genes ({df.shape[1]}), likely incompatible")
                            continue
                        
                        # Get sample IDs (GSM numbers)
                        sample_ids = df.index.tolist()
                        
                        # Map samples to conditions from metadata
                        for sample_id in sample_ids:
                            meta_row = self.metadata[self.metadata['Sample'] == sample_id]
                            if not meta_row.empty:
                                condition = meta_row['Condition'].iloc[0]
                                sample_to_condition[sample_id] = condition
                        
                        all_data.append(df)
                        print(f"  Loaded {zip_file}: {df.shape[0]} samples, {df.shape[1]} genes")
                        
            except Exception as e:
                print(f"  Error loading {zip_file}: {str(e)}")
                continue
        
        if skipped_large > 0:
            print(f"\nSkipped {skipped_large} datasets with too many genes (for efficiency)")
        
        if not all_data:
            raise ValueError("No data loaded!")
        
        # Find common genes across all datasets (more efficient approach)
        print("\nFinding common genes across datasets...")
        if len(all_data) == 1:
            common_genes = list(all_data[0].columns)
        else:
            # Start with first dataset's genes
            common_genes = set(all_data[0].columns)
            print(f"  Starting with {len(common_genes)} genes from first dataset...")
            
            # Intersect with each subsequent dataset
            for i, df in enumerate(all_data[1:], 1):
                print(f"  Intersecting with dataset {i+1}/{len(all_data)} ({len(common_genes)} genes)...")
                common_genes = common_genes.intersection(set(df.columns))
                if len(common_genes) == 0:
                    break
        
        print(f"Found {len(common_genes)} common genes across all datasets")
        
        if len(common_genes) == 0:
            print("Warning: No common genes found. Using genes from dataset with most samples...")
            # Use genes from the dataset with most samples
            largest_df = max(all_data, key=lambda x: x.shape[0])
            common_genes = list(largest_df.columns)
            # Filter all datasets to use only these genes (fill missing with 0)
            print(f"Using {len(common_genes)} genes from largest dataset...")
            for i, df in enumerate(all_data):
                print(f"  Processing dataset {i+1}/{len(all_data)}...")
                df_filtered = df.reindex(columns=common_genes, fill_value=0)
                all_data[i] = df_filtered
        else:
            # Filter all datasets to common genes only
            common_genes = sorted(list(common_genes))
            print(f"Filtering all datasets to {len(common_genes)} common genes...")
            for i, df in enumerate(all_data):
                print(f"  Processing dataset {i+1}/{len(all_data)}...")
                all_data[i] = df[common_genes]
        
        # Combine all datasets
        print("\nCombining datasets...")
        combined_data = pd.concat(all_data, axis=0, join='outer', sort=False)
        # Fill any remaining NaN with 0 (shouldn't happen if we did it right, but just in case)
        combined_data = combined_data.fillna(0)
        print(f"Combined shape: {combined_data.shape}")
        
        # Create labels - only for samples that exist in combined_data
        labels = []
        valid_samples = []
        for sample_id in combined_data.index:
            if sample_id in sample_to_condition:
                labels.append(sample_to_condition[sample_id])
                valid_samples.append(sample_id)
            else:
                # Try to find in metadata with partial match
                meta_match = self.metadata[self.metadata['Sample'].str.contains(sample_id, na=False)]
                if not meta_match.empty:
                    labels.append(meta_match['Condition'].iloc[0])
                    valid_samples.append(sample_id)
        
        # Filter to only samples with labels - ensure alignment
        if len(valid_samples) < len(combined_data.index):
            print(f"Filtering: {len(combined_data.index)} samples -> {len(valid_samples)} samples with labels")
            combined_data = combined_data.loc[valid_samples]
        
        self.labels = pd.Series(labels, index=valid_samples)
        
        # Final check: ensure X and y are aligned
        assert len(combined_data) == len(self.labels), f"Data and labels mismatch: {len(combined_data)} vs {len(self.labels)}"
        assert list(combined_data.index) == list(self.labels.index), "Data and label indices don't match"
        
        # Store gene names
        self.gene_names = combined_data.columns.tolist()
        
        print(f"\nFinal dataset: {combined_data.shape[0]} samples, {combined_data.shape[1]} genes")
        print(f"Label distribution:\n{self.labels.value_counts()}")
        
        self.raw_data = combined_data
        return combined_data, self.labels
    
    def preprocess_data(self, min_samples_per_class=5):
        """Preprocess the gene expression data"""
        print("\nPreprocessing data...")
        
        # Filter classes with too few samples
        label_counts = self.labels.value_counts()
        valid_classes = label_counts[label_counts >= min_samples_per_class].index
        mask = self.labels.isin(valid_classes)
        self.raw_data = self.raw_data[mask]
        self.labels = self.labels[mask]
        
        print(f"After filtering: {self.raw_data.shape[0]} samples")
        print(f"Classes: {self.labels.value_counts().to_dict()}")
        
        # Handle missing values
        print("Handling missing values...")
        imputer = SimpleImputer(strategy='median')
        self.processed_data = pd.DataFrame(
            imputer.fit_transform(self.raw_data),
            index=self.raw_data.index,
            columns=self.raw_data.columns
        )
        
        # Log transform (gene expression data is often log-normal)
        print("Applying log transformation...")
        self.processed_data = np.log1p(self.processed_data - self.processed_data.min().min() + 1)
        
        # Remove genes with zero variance
        print("Removing zero-variance genes...")
        variance = self.processed_data.var()
        non_zero_var = variance[variance > 0].index
        self.processed_data = self.processed_data[non_zero_var]
        self.gene_names = self.processed_data.columns.tolist()
        
        print(f"After preprocessing: {self.processed_data.shape[0]} samples, {self.processed_data.shape[1]} genes")
        
        return self.processed_data, self.labels
    
    def get_top_genes(self, n=1000, method='variance'):
        """Get top N genes by variance or other criteria"""
        if method == 'variance':
            variance = self.processed_data.var().sort_values(ascending=False)
            top_genes = variance.head(n).index.tolist()
        else:
            top_genes = self.processed_data.columns[:n].tolist()
        
        return top_genes
    
    def save_processed_data(self, output_file="processed_data.csv", labels_file="labels.csv"):
        """Save processed data to CSV files"""
        print(f"\nSaving processed data to {output_file}...")
        self.processed_data.to_csv(output_file)
        self.labels.to_csv(labels_file, header=['Condition'])
        print("Data saved successfully!")

if __name__ == "__main__":
    # Initialize preprocessor
    preprocessor = GeneExpressionPreprocessor()
    
    # Load metadata
    preprocessor.load_metadata()
    
    # Load gene expression data (limit to first 10 datasets for faster processing)
    # max_genes_per_dataset filters out datasets with >50K genes (too large/incompatible)
    preprocessor.load_gene_expression_data(max_datasets=10, max_genes_per_dataset=50000)
    
    # Preprocess data
    preprocessor.preprocess_data()
    
    # Save processed data
    preprocessor.save_processed_data()
    
    print("\nPreprocessing complete!")


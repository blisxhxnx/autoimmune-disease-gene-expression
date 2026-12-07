"""
Update genetic markers with actual genes from the dataset including cardiovascular markers
"""

import pandas as pd
import json

# Load actual genes from the model
gene_names = pd.read_csv('models/gene_names.csv', index_col=0).iloc[:, 0].tolist()

# Comprehensive gene information database
gene_info_db = {
    # Autoimmune and Immune System Genes
    'IFNG': {
        'name': 'Interferon Gamma',
        'function': 'Key cytokine involved in immune response and inflammation',
        'disease_association': 'Associated with autoimmune diseases including SLE, RA, and T1D',
        'role': 'Regulates immune cell activation and inflammation',
        'category': 'Immune System'
    },
    'TNF': {
        'name': 'Tumor Necrosis Factor Alpha',
        'function': 'Pro-inflammatory cytokine',
        'disease_association': 'Strongly associated with rheumatoid arthritis and other autoimmune conditions',
        'role': 'Mediates inflammation and immune response',
        'category': 'Immune System'
    },
    'IL6': {
        'name': 'Interleukin 6',
        'function': 'Pro-inflammatory cytokine',
        'disease_association': 'Elevated in RA, SLE, and other autoimmune diseases',
        'role': 'Regulates immune response and inflammation',
        'category': 'Immune System'
    },
    'IL10': {
        'name': 'Interleukin 10',
        'function': 'Anti-inflammatory cytokine',
        'disease_association': 'Dysregulation linked to autoimmune diseases',
        'role': 'Modulates immune response and inflammation',
        'category': 'Immune System'
    },
    'CD4': {
        'name': 'CD4 T-cell marker',
        'function': 'T-cell surface protein',
        'disease_association': 'Key marker in autoimmune disease pathogenesis',
        'role': 'T-cell activation and differentiation',
        'category': 'Immune System'
    },
    'CD8A': {
        'name': 'CD8 T-cell marker',
        'function': 'Cytotoxic T-cell marker',
        'disease_association': 'Involved in autoimmune tissue damage',
        'role': 'Cytotoxic T-cell function',
        'category': 'Immune System'
    },
    'CD19': {
        'name': 'CD19 B-cell marker',
        'function': 'B-cell surface protein',
        'disease_association': 'B-cell dysfunction in SLE and other autoimmune diseases',
        'role': 'B-cell activation and antibody production',
        'category': 'Immune System'
    },
    'STAT1': {
        'name': 'Signal Transducer and Activator of Transcription 1',
        'function': 'Transcription factor',
        'disease_association': 'Activated in SLE and other interferon-related diseases',
        'role': 'Interferon signaling pathway',
        'category': 'Immune System'
    },
    'IRF5': {
        'name': 'Interferon Regulatory Factor 5',
        'function': 'Transcription factor',
        'disease_association': 'Strong genetic association with SLE',
        'role': 'Regulates type I interferon production',
        'category': 'Immune System'
    },
    'PTPN22': {
        'name': 'Protein Tyrosine Phosphatase Non-Receptor Type 22',
        'function': 'Immune cell signaling',
        'disease_association': 'Risk gene for multiple autoimmune diseases',
        'role': 'T-cell receptor signaling',
        'category': 'Immune System'
    },
    
    # Cardiovascular-Related Genes
    'ACE': {
        'name': 'Angiotensin Converting Enzyme',
        'function': 'Regulates blood pressure and cardiovascular function',
        'disease_association': 'Associated with cardiovascular disease and autoimmune conditions',
        'role': 'Angiotensin system regulation',
        'category': 'Cardiovascular'
    },
    'AGT': {
        'name': 'Angiotensinogen',
        'function': 'Precursor of angiotensin, regulates blood pressure',
        'disease_association': 'Linked to hypertension and cardiovascular disease',
        'role': 'Blood pressure regulation',
        'category': 'Cardiovascular'
    },
    'NOS3': {
        'name': 'Nitric Oxide Synthase 3',
        'function': 'Produces nitric oxide for vascular function',
        'disease_association': 'Important in cardiovascular health and inflammation',
        'role': 'Vascular function and blood flow regulation',
        'category': 'Cardiovascular'
    },
    'VEGFA': {
        'name': 'Vascular Endothelial Growth Factor A',
        'function': 'Promotes blood vessel formation',
        'disease_association': 'Elevated in autoimmune diseases with vascular involvement',
        'role': 'Angiogenesis and vascular repair',
        'category': 'Cardiovascular'
    },
    'ICAM1': {
        'name': 'Intercellular Adhesion Molecule 1',
        'function': 'Cell adhesion molecule',
        'disease_association': 'Elevated in cardiovascular and autoimmune diseases',
        'role': 'Inflammation and vascular adhesion',
        'category': 'Cardiovascular'
    },
    'VCAM1': {
        'name': 'Vascular Cell Adhesion Molecule 1',
        'function': 'Vascular adhesion molecule',
        'disease_association': 'Associated with atherosclerosis and autoimmune vasculitis',
        'role': 'Leukocyte adhesion to endothelium',
        'category': 'Cardiovascular'
    },
    'SELE': {
        'name': 'Selectin E',
        'function': 'Endothelial adhesion molecule',
        'disease_association': 'Involved in cardiovascular and inflammatory diseases',
        'role': 'Leukocyte rolling and adhesion',
        'category': 'Cardiovascular'
    },
    'EDN1': {
        'name': 'Endothelin 1',
        'function': 'Vasoconstrictor peptide',
        'disease_association': 'Elevated in cardiovascular disease and some autoimmune conditions',
        'role': 'Vascular tone regulation',
        'category': 'Cardiovascular'
    },
    'ADM': {
        'name': 'Adrenomedullin',
        'function': 'Vasodilator peptide',
        'disease_association': 'Cardiovascular protection and inflammation',
        'role': 'Vascular relaxation and blood pressure',
        'category': 'Cardiovascular'
    },
    'FGF2': {
        'name': 'Fibroblast Growth Factor 2',
        'function': 'Growth factor for vascular cells',
        'disease_association': 'Involved in vascular repair and inflammation',
        'role': 'Angiogenesis and tissue repair',
        'category': 'Cardiovascular'
    },
    'PDGFB': {
        'name': 'Platelet Derived Growth Factor Subunit B',
        'function': 'Growth factor for vascular smooth muscle',
        'disease_association': 'Cardiovascular disease and fibrosis',
        'role': 'Vascular smooth muscle proliferation',
        'category': 'Cardiovascular'
    },
    'TGFB1': {
        'name': 'Transforming Growth Factor Beta 1',
        'function': 'Multifunctional cytokine',
        'disease_association': 'Cardiovascular fibrosis and autoimmune disease',
        'role': 'Tissue remodeling and fibrosis',
        'category': 'Cardiovascular'
    },
    'MMP9': {
        'name': 'Matrix Metallopeptidase 9',
        'function': 'Extracellular matrix degradation',
        'disease_association': 'Cardiovascular disease and inflammation',
        'role': 'Tissue remodeling and inflammation',
        'category': 'Cardiovascular'
    },
    'TIMP1': {
        'name': 'TIMP Metallopeptidase Inhibitor 1',
        'function': 'MMP inhibitor',
        'disease_association': 'Cardiovascular disease and fibrosis',
        'role': 'Tissue remodeling regulation',
        'category': 'Cardiovascular'
    },
    'SERPINE1': {
        'name': 'Serpin Family E Member 1',
        'function': 'Plasminogen activator inhibitor',
        'disease_association': 'Cardiovascular disease and thrombosis',
        'role': 'Fibrinolysis regulation',
        'category': 'Cardiovascular'
    },
    'F3': {
        'name': 'Coagulation Factor III (Tissue Factor)',
        'function': 'Initiation of blood coagulation',
        'disease_association': 'Thrombosis and cardiovascular disease',
        'role': 'Blood clotting cascade',
        'category': 'Cardiovascular'
    },
    'PLAT': {
        'name': 'Plasminogen Activator, Tissue Type',
        'function': 'Fibrinolytic enzyme',
        'disease_association': 'Cardiovascular disease',
        'role': 'Blood clot dissolution',
        'category': 'Cardiovascular'
    },
    'APOE': {
        'name': 'Apolipoprotein E',
        'function': 'Lipid transport protein',
        'disease_association': 'Cardiovascular disease and lipid metabolism',
        'role': 'Cholesterol transport',
        'category': 'Cardiovascular'
    },
    'LDLR': {
        'name': 'Low Density Lipoprotein Receptor',
        'function': 'Cholesterol receptor',
        'disease_association': 'Cardiovascular disease and lipid metabolism',
        'role': 'Cholesterol uptake',
        'category': 'Cardiovascular'
    },
    'PPARA': {
        'name': 'Peroxisome Proliferator Activated Receptor Alpha',
        'function': 'Nuclear receptor',
        'disease_association': 'Cardiovascular and metabolic disease',
        'role': 'Lipid metabolism regulation',
        'category': 'Cardiovascular'
    },
    'IL1B': {
        'name': 'Interleukin 1 Beta',
        'function': 'Pro-inflammatory cytokine',
        'disease_association': 'Cardiovascular disease, RA, and inflammation',
        'role': 'Inflammation and immune response',
        'category': 'Cardiovascular'
    },
    'IL18': {
        'name': 'Interleukin 18',
        'function': 'Pro-inflammatory cytokine',
        'disease_association': 'Cardiovascular disease and autoimmune conditions',
        'role': 'Inflammation and immune activation',
        'category': 'Cardiovascular'
    },
    'CRP': {
        'name': 'C-Reactive Protein',
        'function': 'Acute phase protein',
        'disease_association': 'Cardiovascular disease and inflammation marker',
        'role': 'Inflammation marker',
        'category': 'Cardiovascular'
    },
    'SAA1': {
        'name': 'Serum Amyloid A1',
        'function': 'Acute phase protein',
        'disease_association': 'Cardiovascular disease and inflammation',
        'role': 'Inflammation marker',
        'category': 'Cardiovascular'
    }
}

# Create markers list with actual genes
markers = []
gene_upper_list = [g.upper() for g in gene_names]

# First, add all genes from database that are in the dataset (prioritize known genes)
known_genes_added = []
for gene_upper, info in gene_info_db.items():
    if gene_upper in gene_upper_list:
        idx = gene_upper_list.index(gene_upper)
        markers.append({
            'id': gene_names[idx],
            'name': info['name'],
            'function': info['function'],
            'disease_association': info['disease_association'],
            'role': info['role'],
            'category': info['category'],
            'importance_rank': idx + 1
        })
        known_genes_added.append(gene_upper)

# Then add top 100 genes (including those already added, but we'll deduplicate)
for i, gene in enumerate(gene_names[:100]):
    gene_upper = gene.upper()
    
    # Skip if already added
    if gene_upper in known_genes_added:
        continue
    
    if gene_upper in gene_info_db:
        info = gene_info_db[gene_upper]
        markers.append({
            'id': gene,
            'name': info['name'],
            'function': info['function'],
            'disease_association': info['disease_association'],
            'role': info['role'],
            'category': info['category'],
            'importance_rank': i + 1
        })
    else:
        # Generic information for genes not in database
        markers.append({
            'id': gene,
            'name': f'{gene} Gene',
            'function': 'Gene expression marker used in autoimmune disease classification',
            'disease_association': 'Expression levels may differ between healthy and disease states',
            'role': 'May play a role in disease pathogenesis or immune system regulation',
            'category': 'Other',
            'importance_rank': i + 1
        })

# Sort by importance rank
markers.sort(key=lambda x: x['importance_rank'])

# Save to JSON
with open('genetic_markers.json', 'w') as f:
    json.dump(markers, f, indent=2)

print(f"Generated genetic markers for {len(markers)} genes")
print(f"Categories: {set(m['category'] for m in markers)}")
cardiovascular_count = sum(1 for m in markers if m.get('category') == 'Cardiovascular')
print(f"Cardiovascular markers: {cardiovascular_count}")


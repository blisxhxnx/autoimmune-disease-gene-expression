// Tab switching functionality
function showTab(tabName, buttonElement) {
    // Hide all tabs
    const tabs = document.querySelectorAll('.tab-content');
    tabs.forEach(tab => tab.classList.remove('active'));
    
    // Remove active class from all buttons
    const buttons = document.querySelectorAll('.tab-button');
    buttons.forEach(btn => btn.classList.remove('active'));
    
    // Show selected tab
    document.getElementById(tabName).classList.add('active');
    
    // Add active class to clicked button
    if (buttonElement) {
        buttonElement.classList.add('active');
    }
    
    // Load markers if markers tab is selected
    if (tabName === 'markers') {
        loadMarkers();
    }
}

// Load genetic markers from JSON file
async function loadMarkers() {
    const markersList = document.getElementById('markersList');
    
    try {
        const response = await fetch('genetic_markers.json');
        if (!response.ok) {
            throw new Error('Markers file not found');
        }
        
        const markers = await response.json();
        displayMarkers(markers);
    } catch (error) {
        markersList.innerHTML = `
            <div class="card">
                <p>⚠️ Genetic markers data not found. Please run generate_genetic_markers.py first.</p>
                <p style="margin-top: 10px; color: #666;">For demo purposes, showing sample markers:</p>
            </div>
        `;
        displaySampleMarkers();
    }
}

// Display markers
function displayMarkers(markers) {
    const markersList = document.getElementById('markersList');
    
    if (markers.length === 0) {
        markersList.innerHTML = '<p>No markers found.</p>';
        return;
    }
    
    // Group by category
    const byCategory = {};
    markers.forEach(marker => {
        const cat = marker.category || 'Other';
        if (!byCategory[cat]) {
            byCategory[cat] = [];
        }
        byCategory[cat].push(marker);
    });
    
    let html = '';
    Object.keys(byCategory).sort().forEach(category => {
        html += `<h3 style="margin-top: 20px; color: #764ba2; border-bottom: 2px solid #667eea; padding-bottom: 10px;">${category} Markers</h3>`;
        html += byCategory[category].map(marker => `
            <div class="marker-card">
                <div class="marker-id">${marker.id}</div>
                <h4>${marker.name}</h4>
                <div class="marker-info">
                    <p><strong>Function:</strong> ${marker.function}</p>
                    <p><strong>Disease Association:</strong> ${marker.disease_association}</p>
                    <p><strong>Role:</strong> ${marker.role}</p>
                    <p style="margin-top: 10px; color: #667eea; font-size: 0.9em;">
                        <strong>Category:</strong> ${marker.category || 'Other'} | 
                        <strong>Importance Rank:</strong> #${marker.importance_rank}
                    </p>
                </div>
            </div>
        `).join('');
    });
    
    markersList.innerHTML = html;
}

// Display sample markers if JSON file is not available
function displaySampleMarkers() {
    const sampleMarkers = [
        {
            id: 'IFNG',
            name: 'Interferon Gamma',
            function: 'Key cytokine involved in immune response and inflammation',
            disease_association: 'Associated with autoimmune diseases including SLE, RA, and T1D',
            role: 'Regulates immune cell activation and inflammation',
            importance_rank: 1
        },
        {
            id: 'TNF',
            name: 'Tumor Necrosis Factor Alpha',
            function: 'Pro-inflammatory cytokine',
            disease_association: 'Strongly associated with rheumatoid arthritis and other autoimmune conditions',
            role: 'Mediates inflammation and immune response',
            importance_rank: 2
        },
        {
            id: 'IL6',
            name: 'Interleukin 6',
            function: 'Pro-inflammatory cytokine',
            disease_association: 'Elevated in RA, SLE, and other autoimmune diseases',
            role: 'Regulates immune response and inflammation',
            importance_rank: 3
        },
        {
            id: 'CD4',
            name: 'CD4 T-cell marker',
            function: 'T-cell surface protein',
            disease_association: 'Key marker in autoimmune disease pathogenesis',
            role: 'T-cell activation and differentiation',
            importance_rank: 4
        },
        {
            id: 'IRF5',
            name: 'Interferon Regulatory Factor 5',
            function: 'Transcription factor',
            disease_association: 'Strong genetic association with SLE',
            role: 'Regulates type I interferon production',
            importance_rank: 5
        }
    ];
    
    displayMarkers(sampleMarkers);
}

// Filter markers based on search
function filterMarkers() {
    const searchTerm = document.getElementById('markerSearch').value.toLowerCase();
    const markerCards = document.querySelectorAll('.marker-card');
    
    markerCards.forEach(card => {
        const text = card.textContent.toLowerCase();
        if (text.includes(searchTerm)) {
            card.style.display = 'block';
        } else {
            card.style.display = 'none';
        }
    });
}

// Handle file upload
function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    const reader = new FileReader();
    reader.onload = function(e) {
        try {
            const text = e.target.result;
            const lines = text.split('\n');
            const headers = lines[0].split(',');
            
            // Display file info
            document.getElementById('results').style.display = 'block';
            document.getElementById('predictionResult').innerHTML = `
                <div class="loading">Processing file: ${file.name}</div>
            `;
            
            // Simulate prediction (in real implementation, this would call a backend API)
            setTimeout(() => {
                simulatePrediction();
            }, 1500);
            
        } catch (error) {
            alert('Error reading file: ' + error.message);
        }
    };
    reader.readAsText(file);
}

// Simulate prediction (for demo purposes)
function simulatePrediction() {
    const conditions = ['Healthy', 'SLE', 'RA', 'T1D', 'SSc'];
    const probabilities = {};
    
    // Generate random probabilities that sum to 1
    let remaining = 1.0;
    for (let i = 0; i < conditions.length - 1; i++) {
        const prob = Math.random() * remaining * 0.6;
        probabilities[conditions[i]] = prob;
        remaining -= prob;
    }
    probabilities[conditions[conditions.length - 1]] = remaining;
    
    // Sort by probability
    const sorted = Object.entries(probabilities)
        .sort((a, b) => b[1] - a[1]);
    
    const predicted = sorted[0][0];
    const confidence = sorted[0][1];
    
    // Display results
    document.getElementById('predictionResult').innerHTML = `
        <div class="prediction-box">
            <div class="prediction-label">Predicted Condition: ${predicted}</div>
            <p>Confidence: ${(confidence * 100).toFixed(2)}%</p>
        </div>
    `;
    
    // Display probability chart
    let chartHTML = '<h4>Probability Distribution:</h4>';
    sorted.forEach(([condition, prob]) => {
        chartHTML += `
            <div style="margin: 10px 0;">
                <div style="display: flex; justify-content: space-between; margin-bottom: 5px;">
                    <span><strong>${condition}</strong></span>
                    <span>${(prob * 100).toFixed(2)}%</span>
                </div>
                <div class="probability-bar">
                    <div class="probability-fill" style="width: ${prob * 100}%">
                        ${(prob * 100).toFixed(1)}%
                    </div>
                </div>
            </div>
        `;
    });
    
    document.getElementById('probabilityChart').innerHTML = chartHTML;
}

// Run demo classification
function runDemo() {
    document.getElementById('results').style.display = 'block';
    document.getElementById('predictionResult').innerHTML = `
        <div class="loading">Running demo classification</div>
    `;
    
    setTimeout(() => {
        simulatePrediction();
    }, 1500);
}

// Show input method (upload vs manual)
function showInputMethod(method) {
    const uploadSection = document.getElementById('uploadSection');
    const manualSection = document.getElementById('manualSection');
    const tabs = document.querySelectorAll('.input-tab');
    
    tabs.forEach(tab => tab.classList.remove('active'));
    event.target.classList.add('active');
    
    if (method === 'upload') {
        uploadSection.style.display = 'block';
        manualSection.style.display = 'none';
    } else {
        uploadSection.style.display = 'none';
        manualSection.style.display = 'block';
        initializeManualInput();
    }
}

// Initialize manual input with key genes
let keyGenes = [];
async function initializeManualInput() {
    if (keyGenes.length > 0) return; // Already initialized
    
    try {
        // Load gene names from the model (we'll use a subset of important genes)
        const response = await fetch('models/gene_names.csv');
        if (response.ok) {
            const text = await response.text();
            const lines = text.split('\n').slice(1); // Skip header
            keyGenes = lines
                .filter(line => line.trim())
                .map(line => line.split(',')[1]?.trim())
                .filter(gene => gene)
                .slice(0, 20); // Top 20 genes for manual input
        }
    } catch (e) {
        // Fallback to common genes
        keyGenes = ['IFNG', 'TNF', 'IL6', 'IL10', 'CD4', 'CD8A', 'CD19', 'STAT1', 'IRF5', 
                   'TIMP1', 'LDLR', 'ACTB', 'GAPDH', 'TUBB', 'HPRT1', 'PPIA', 'RPL13A', 
                   'B2M', 'UBC', 'YWHAZ'];
    }
    
    const geneInputs = document.getElementById('geneInputs');
    geneInputs.innerHTML = keyGenes.map((gene, idx) => `
        <div class="gene-input-row">
            <label for="gene_${idx}">${gene}:</label>
            <input type="number" id="gene_${idx}" 
                   data-gene="${gene}" 
                   step="0.001" 
                   placeholder="Enter expression value"
                   class="gene-input">
        </div>
    `).join('');
}

// Load sample values for manual input
function loadSampleValues() {
    // Generate sample values (simulating gene expression data)
    keyGenes.forEach((gene, idx) => {
        const input = document.getElementById(`gene_${idx}`);
        if (input) {
            // Generate random values in typical gene expression range (log-transformed)
            const value = (Math.random() * 10 + 2).toFixed(3);
            input.value = value;
        }
    });
}

// Clear manual input
function clearManualInput() {
    keyGenes.forEach((gene, idx) => {
        const input = document.getElementById(`gene_${idx}`);
        if (input) {
            input.value = '';
        }
    });
}

// Classify using manual input
function classifyManualInput() {
    const values = {};
    let allFilled = true;
    
    keyGenes.forEach((gene, idx) => {
        const input = document.getElementById(`gene_${idx}`);
        if (input && input.value) {
            values[gene] = parseFloat(input.value);
        } else {
            allFilled = false;
        }
    });
    
    if (!allFilled) {
        alert('Please fill in all gene expression values, or use "Load Sample Values" to fill with example data.');
        return;
    }
    
    // Show results section
    document.getElementById('results').style.display = 'block';
    document.getElementById('predictionResult').innerHTML = `
        <div class="loading">Processing gene expression values...</div>
    `;
    
    // Simulate classification (in real implementation, this would call a backend API)
    setTimeout(() => {
        simulatePrediction();
    }, 1000);
}

// Initialize: Load markers if markers tab is active
document.addEventListener('DOMContentLoaded', function() {
    // Check if markers tab should be loaded
    const activeTab = document.querySelector('.tab-content.active');
    if (activeTab && activeTab.id === 'markers') {
        loadMarkers();
    }
});


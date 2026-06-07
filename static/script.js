// Load statistics on page load
document.addEventListener('DOMContentLoaded', async () => {
    await loadStats();
    await loadExamples();
    setupEventListeners();
});

// Setup event listeners
function setupEventListeners() {
    const queryInput = document.getElementById('queryInput');
    const queryBtn = document.getElementById('queryBtn');
    const clearBtn = document.getElementById('clearBtn');

    // Search button click
    queryBtn.addEventListener('click', () => performSearch());

    // Enter key in input
    queryInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') performSearch();
    });

    // Clear button
    clearBtn.addEventListener('click', clearResults);

    // Example queries
    document.addEventListener('click', (e) => {
        if (e.target.classList.contains('example-btn')) {
            document.getElementById('queryInput').value = e.target.textContent;
            performSearch();
        }
    });
}

// Load and display statistics
async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const data = await response.json();

        document.getElementById('totalRecords').textContent = data.total_records.toLocaleString();
        document.getElementById('diseaseCases').textContent = data.records_with_disease.toLocaleString();
        document.getElementById('healthyCases').textContent = data.records_without_disease.toLocaleString();

        const diseaseRate = ((data.records_with_disease / data.total_records) * 100).toFixed(1);
        document.getElementById('diseaseRate').textContent = diseaseRate + '%';
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Load example queries
async function loadExamples() {
    try {
        const response = await fetch('/api/examples');
        const data = await response.json();

        const examplesGrid = document.getElementById('examplesGrid');
        examplesGrid.innerHTML = '';

        data.examples.forEach(example => {
            const btn = document.createElement('button');
            btn.className = 'example-btn';
            btn.textContent = example;
            examplesGrid.appendChild(btn);
        });
    } catch (error) {
        console.error('Error loading examples:', error);
    }
}

// Perform search
async function performSearch() {
    const query = document.getElementById('queryInput').value.trim();

    if (!query) {
        showError('Please enter a query');
        return;
    }

    // Show loading
    document.getElementById('loading').style.display = 'flex';
    document.getElementById('resultsSection').style.display = 'none';
    document.getElementById('errorMessage').style.display = 'none';

    try {
        const response = await fetch('/api/query', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ query })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Server error');
        }

        const result = await response.json();
        displayResults(result);
    } catch (error) {
        showError(error.message || 'An error occurred during search');
    } finally {
        document.getElementById('loading').style.display = 'none';
    }
}

// Display search results
function displayResults(result) {
    // Display answer
    document.getElementById('answerContent').textContent = result.answer;

    // Display documents
    const docCount = document.getElementById('docCount');
    docCount.textContent = result.documents.length;

    const documentsList = document.getElementById('documentsList');
    documentsList.innerHTML = '';

    result.documents.forEach((doc, index) => {
        const docCard = createDocumentCard(doc, index + 1);
        documentsList.appendChild(docCard);
    });

    // Show results section
    document.getElementById('resultsSection').style.display = 'block';
    document.querySelector('.results-section').scrollIntoView({ behavior: 'smooth' });
}

// Create document card
function createDocumentCard(doc, index) {
    const card = document.createElement('div');
    card.className = 'document-card';

    const matchScore = Math.round((100 - doc.score) * 10) / 10;

    let metadataHTML = '';
    if (doc.metadata) {
        const age = doc.metadata.age;
        const sex = doc.metadata.sex;
        const hasDisease = doc.metadata.has_heart_disease;

        metadataHTML = `
            <div class="document-metadata">
                ${age ? `<span class="metadata-item">📅 Age: ${age}</span>` : ''}
                ${sex ? `<span class="metadata-item">👤 ${sex}</span>` : ''}
                ${hasDisease ? `<span class="metadata-item">💓 Disease: ${hasDisease}</span>` : ''}
            </div>
        `;
    }

    card.innerHTML = `
        <div class="document-header">
            <span class="document-id">Record #${doc.id} (${index})</span>
            <span class="document-score">${matchScore}% Match</span>
        </div>
        <div class="document-content">${escapeHtml(doc.content)}</div>
        ${metadataHTML}
    `;

    return card;
}

// Clear results
function clearResults() {
    document.getElementById('queryInput').value = '';
    document.getElementById('resultsSection').style.display = 'none';
    document.getElementById('errorMessage').style.display = 'none';
    document.querySelector('.query-input').focus();
}

// Show error message
function showError(message) {
    const errorDiv = document.getElementById('errorMessage');
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';
}

// Escape HTML special characters
function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

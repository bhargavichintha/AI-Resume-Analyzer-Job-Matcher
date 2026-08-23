// ============= Global Utilities =============

const API_BASE = '/api';

// Hide/Show functions
function showError(message) {
    const errorElement = document.getElementById('errorMessage');
    if (errorElement) {
        document.getElementById('errorText').textContent = message;
        errorElement.style.display = 'block';
        window.scrollTo(0, 0);
    }
}

function showSuccess(message) {
    const successElement = document.getElementById('successMessage');
    if (successElement) {
        document.getElementById('successText').textContent = message;
        successElement.style.display = 'block';
        window.scrollTo(0, 0);
    }
}

function hideMessages() {
    const errorElement = document.getElementById('errorMessage');
    const successElement = document.getElementById('successMessage');
    if (errorElement) errorElement.style.display = 'none';
    if (successElement) successElement.style.display = 'none';
}

// API helper
async function fetchAPI(endpoint, method = 'GET', body = null) {
    try {
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json'
            }
        };

        if (body) {
            options.body = JSON.stringify(body);
        }

        const response = await fetch(`${API_BASE}${endpoint}`, options);
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'API request failed');
        }

        return data;
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

// Format text for display
function truncateText(text, maxLength = 100) {
    return text.length > maxLength ? text.substring(0, maxLength) + '...' : text;
}

// Create skill tags
function createSkillTag(skill, type = 'normal') {
    const tag = document.createElement('span');
    tag.className = `skill-item ${type}`;
    tag.textContent = skill;
    return tag;
}

// Create keyword tag
function createKeywordTag(keyword) {
    const tag = document.createElement('span');
    tag.className = 'keyword-tag';
    tag.textContent = keyword;
    return tag;
}

// Format score interpretation
function getScoreInterpretation(score) {
    if (score >= 80) return 'Excellent match! Your resume is well-aligned with the job requirements.';
    if (score >= 60) return 'Good match! Your resume meets most requirements with minor improvements needed.';
    if (score >= 40) return 'Fair match! Consider the suggestions to improve your alignment.';
    return 'Poor match! Review the analysis and make significant improvements.';
}

// Store resume data in session
function storeResumeData(data) {
    sessionStorage.setItem('resumeData', JSON.stringify(data));
}

// Retrieve resume data from session
function getResumeData() {
    const data = sessionStorage.getItem('resumeData');
    return data ? JSON.parse(data) : null;
}

// Clear resume data
function clearResumeData() {
    sessionStorage.removeItem('resumeData');
}

// Format date
function formatDate(dateString) {
    const options = { year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' };
    return new Date(dateString).toLocaleDateString('en-US', options);
}

// Download as JSON
function downloadJSON(data, filename) {
    const json = JSON.stringify(data, null, 2);
    const blob = new Blob([json], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
}

// Download as CSV
function downloadCSV(data, filename) {
    let csv = 'Analysis Results\n\n';
    csv += 'Resume,Job Description,Matching Score\n';
    csv += `"${data.resume_name}","${data.job_description.substring(0, 50)}","${data.matching_score}"\n\n`;
    
    csv += 'Matched Skills\n';
    data.matched_skills.forEach(skill => csv += `"${skill}"\n`);
    
    csv += '\nMissing Skills\n';
    data.missing_skills.forEach(skill => csv += `"${skill}"\n`);

    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
}

// Initialize charts (placeholder)
let myChart = null;

function initChart(canvasId, chartType, chartData, chartOptions) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    if (myChart) {
        myChart.destroy();
    }

    myChart = new Chart(ctx, {
        type: chartType,
        data: chartData,
        options: chartOptions
    });
}

// Update character count
function updateCharCount(textareaId, counterId, maxLength = 1000000) {
    const textarea = document.getElementById(textareaId);
    const counter = document.getElementById(counterId);

    if (textarea && counter) {
        textarea.addEventListener('input', function() {
            const current = this.value.length;
            counter.textContent = current;

            if (current > maxLength) {
                this.value = this.value.substring(0, maxLength);
                counter.textContent = maxLength;
            }
        });
    }
}

// Validate email
function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

// Validate phone
function isValidPhone(phone) {
    const phoneRegex = /^[\d\s\-\+\(\)]{10,}$/;
    return phoneRegex.test(phone);
}

// Copy to clipboard
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showSuccess('Copied to clipboard!');
    }).catch(err => {
        console.error('Failed to copy:', err);
    });
}

// Dark mode toggle (optional feature)
function toggleDarkMode() {
    document.body.classList.toggle('dark-mode');
    localStorage.setItem('darkMode', document.body.classList.contains('dark-mode'));
}

// Load dark mode preference
function loadDarkModePreference() {
    if (localStorage.getItem('darkMode') === 'true') {
        document.body.classList.add('dark-mode');
    }
}

// Initialize on document ready
document.addEventListener('DOMContentLoaded', function() {
    // Initialize character counters if present
    updateCharCount('resumeText', 'charCount', 1000000);
    updateCharCount('jobDescription', 'jobCharCount', 500000);
    
    // Load dark mode preference
    loadDarkModePreference();
});

// Export functions for use in other files
window.showError = showError;
window.showSuccess = showSuccess;
window.hideMessages = hideMessages;
window.fetchAPI = fetchAPI;
window.storeResumeData = storeResumeData;
window.getResumeData = getResumeData;
window.clearResumeData = clearResumeData;
window.getScoreInterpretation = getScoreInterpretation;
window.formatDate = formatDate;
window.downloadJSON = downloadJSON;
window.downloadCSV = downloadCSV;
window.initChart = initChart;
window.createSkillTag = createSkillTag;
window.createKeywordTag = createKeywordTag;
window.copyToClipboard = copyToClipboard;
window.toggleDarkMode = toggleDarkMode;

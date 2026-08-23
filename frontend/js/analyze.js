// ============= Resume Analysis Functionality =============

let currentAnalysisData = null;

// Load resume data on page load
document.addEventListener('DOMContentLoaded', function() {
    const resumeData = getResumeData();
    
    if (resumeData && resumeData.resume_text) {
        // Populate form with existing resume data
        const resumeTextarea = document.getElementById('resumeText');
        if (resumeTextarea) {
            resumeTextarea.value = resumeData.resume_text;
        }

        // Set resume name
        const resumeName = document.getElementById('resumeName');
        if (resumeName && resumeData.filename) {
            resumeName.value = resumeData.filename.replace(/\.[^/.]+$/, '');
        }
    }

    // Update character counters
    updateCharCount('resumeText', 'charCount', 1000000);
    updateCharCount('jobDescription', 'jobCharCount', 500000);

    // Check for sample parameter
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.get('sample') === 'true') {
        loadSampleData();
    }
});

async function loadSampleData() {
    try {
        // Load sample resume
        const resumeResponse = await fetch('/api/sample-resume');
        const resumeData = await resumeResponse.json();
        
        // Load sample job description
        const jobResponse = await fetch('/api/sample-job');
        const jobData = await jobResponse.json();

        if (resumeResponse.ok && jobResponse.ok) {
            document.getElementById('resumeText').value = resumeData.content;
            document.getElementById('jobDescription').value = jobData.content;
            document.getElementById('resumeName').value = 'Sample_Resume';
            
            showSuccess('Sample data loaded! Click "Analyze Resume" to see results.');
        }
    } catch (error) {
        showError('Failed to load sample data');
    }
}

async function startAnalysis() {
    hideMessages();

    const resumeText = document.getElementById('resumeText').value.trim();
    const jobDescription = document.getElementById('jobDescription').value.trim();
    const resumeName = document.getElementById('resumeName').value.trim() || 'resume';
    
    const analyzeBtn = document.getElementById('analyzeBtn');
    const analyzeBtnText = document.getElementById('analyzeBtnText');
    const analyzeSpinner = document.getElementById('analyzeSpinner');
    const analysisForm = document.getElementById('analysisForm');
    const loadingState = document.getElementById('loadingState');
    const analysisResults = document.getElementById('analysisResults');

    // Validation
    if (!resumeText) {
        showError('Please upload or paste a resume');
        return;
    }

    if (!jobDescription) {
        showError('Please enter a job description');
        return;
    }

    // Show loading state
    analyzeBtnText.style.display = 'none';
    analyzeSpinner.style.display = 'inline-block';
    analyzeBtn.disabled = true;
    loadingState.style.display = 'flex';
    analysisForm.style.display = 'none';
    analysisResults.style.display = 'none';

    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                resume_text: resumeText,
                job_description: jobDescription,
                resume_name: resumeName
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Analysis failed');
        }

        currentAnalysisData = data.analysis;

        // Display results
        displayAnalysisResults(data.analysis);

        showSuccess('Analysis completed successfully!');

    } catch (error) {
        showError(error.message);
        analysisForm.style.display = 'block';
        loadingState.style.display = 'none';
    } finally {
        analyzeBtnText.style.display = 'inline';
        analyzeSpinner.style.display = 'none';
        analyzeBtn.disabled = false;
    }
}

function displayAnalysisResults(analysis) {
    const analysisForm = document.getElementById('analysisForm');
    const loadingState = document.getElementById('loadingState');
    const analysisResults = document.getElementById('analysisResults');

    // Hide form and loading
    analysisForm.style.display = 'none';
    loadingState.style.display = 'none';
    analysisResults.style.display = 'block';

    // Score Card
    const scoreValue = document.getElementById('scoreValue');
    const scoreInterpretation = document.getElementById('scoreInterpretation');
    
    scoreValue.textContent = analysis.matching_score;
    scoreInterpretation.textContent = getScoreInterpretation(analysis.matching_score);

    // Summary Section
    document.getElementById('summaryName').textContent = analysis.resume_data.name || '-';
    document.getElementById('summaryEmail').textContent = analysis.resume_data.email || '-';
    document.getElementById('summaryPhone').textContent = analysis.resume_data.phone || '-';

    // Matched Skills
    const matchedSkillsContainer = document.getElementById('matchedSkills');
    matchedSkillsContainer.innerHTML = '';
    if (analysis.matched_skills.length > 0) {
        analysis.matched_skills.forEach(skill => {
            const tag = document.createElement('span');
            tag.className = 'skill-item matched';
            tag.innerHTML = `✓ ${skill}`;
            matchedSkillsContainer.appendChild(tag);
        });
    } else {
        matchedSkillsContainer.innerHTML = '<p style="color: var(--text-secondary);">No matched skills found</p>';
    }
    document.getElementById('matchedCount').textContent = `${analysis.matched_skills.length} skills matched`;

    // Missing Skills
    const missingSkillsContainer = document.getElementById('missingSkills');
    missingSkillsContainer.innerHTML = '';
    if (analysis.missing_skills.length > 0) {
        analysis.missing_skills.forEach(skill => {
            const tag = document.createElement('span');
            tag.className = 'skill-item missing';
            tag.innerHTML = `✗ ${skill}`;
            missingSkillsContainer.appendChild(tag);
        });
    } else {
        missingSkillsContainer.innerHTML = '<p style="color: var(--text-secondary);">No missing skills</p>';
    }
    document.getElementById('missingCount').textContent = `${analysis.missing_skills.length} skills missing`;

    // Missing Keywords
    const missingKeywordsContainer = document.getElementById('missingKeywords');
    missingKeywordsContainer.innerHTML = '';
    if (analysis.missing_keywords.length > 0) {
        analysis.missing_keywords.forEach(keyword => {
            const tag = document.createElement('span');
            tag.className = 'keyword-tag';
            tag.textContent = keyword;
            missingKeywordsContainer.appendChild(tag);
        });
    } else {
        missingKeywordsContainer.innerHTML = '<p style="color: var(--text-secondary);">No missing keywords</p>';
    }

    // Strengths
    const strengthsList = document.getElementById('strengthsList');
    strengthsList.innerHTML = '';
    if (analysis.strengths.length > 0) {
        analysis.strengths.forEach(strength => {
            const li = document.createElement('li');
            li.textContent = strength;
            strengthsList.appendChild(li);
        });
    } else {
        strengthsList.innerHTML = '<li>No specific strengths identified</li>';
    }

    // Weaknesses
    const weaknessList = document.getElementById('weaknessList');
    weaknessList.innerHTML = '';
    if (analysis.weaknesses.length > 0) {
        analysis.weaknesses.forEach(weakness => {
            const li = document.createElement('li');
            li.textContent = weakness;
            weaknessList.appendChild(li);
        });
    } else {
        weaknessList.innerHTML = '<li>No specific weaknesses identified</li>';
    }

    // Suggestions
    const suggestionsList = document.getElementById('suggestionsList');
    suggestionsList.innerHTML = '';
    if (analysis.suggestions.length > 0) {
        analysis.suggestions.forEach(suggestion => {
            const li = document.createElement('li');
            li.textContent = suggestion;
            suggestionsList.appendChild(li);
        });
    } else {
        suggestionsList.innerHTML = '<li>No suggestions available</li>';
    }

    // Rewritten Bullets
    const bulletsList = document.getElementById('bulletsList');
    bulletsList.innerHTML = '';
    if (analysis.rewritten_bullets.length > 0) {
        analysis.rewritten_bullets.forEach(bullet => {
            const li = document.createElement('li');
            li.textContent = bullet;
            bulletsList.appendChild(li);
        });
    } else {
        bulletsList.innerHTML = '<li>No bullet points to rewrite</li>';
    }

    // Recommended Roles
    const rolesList = document.getElementById('rolesList');
    rolesList.innerHTML = '';
    if (analysis.recommended_roles.length > 0) {
        analysis.recommended_roles.forEach(role => {
            const card = document.createElement('div');
            card.className = 'role-card';
            card.innerHTML = `<h4>👔 ${role}</h4><p>Recommended based on your skills</p>`;
            rolesList.appendChild(card);
        });
    } else {
        rolesList.innerHTML = '<p style="text-align: center; color: var(--text-secondary);">No recommendations available</p>';
    }

    // Scroll to results
    window.scrollTo(0, analysisResults.offsetTop - 100);
}

async function saveAnalysis() {
    if (!currentAnalysisData) {
        showError('No analysis to save');
        return;
    }

    try {
        // Data is already saved to database during analysis
        showSuccess('✓ Analysis has been saved to history!');
        
        // Show analysis ID
        if (currentAnalysisData.id) {
            console.log('Analysis ID:', currentAnalysisData.id);
        }
    } catch (error) {
        showError('Failed to save analysis');
    }
}

function downloadResults() {
    if (!currentAnalysisData) {
        showError('No analysis to download');
        return;
    }

    // Generate filename
    const timestamp = new Date().toISOString().split('T')[0];
    const filename = `resume_analysis_${timestamp}.json`;

    // Download as JSON
    downloadJSON(currentAnalysisData, filename);
    showSuccess('Analysis downloaded successfully!');
}

// Update character counters
document.addEventListener('DOMContentLoaded', function() {
    const jobDescriptionTextarea = document.getElementById('jobDescription');
    const jobCharCount = document.getElementById('jobCharCount');

    if (jobDescriptionTextarea && jobCharCount) {
        jobDescriptionTextarea.addEventListener('input', function() {
            const current = this.value.length;
            jobCharCount.textContent = current;

            if (current > 500000) {
                this.value = this.value.substring(0, 500000);
                jobCharCount.textContent = 500000;
            }
        });
    }
});

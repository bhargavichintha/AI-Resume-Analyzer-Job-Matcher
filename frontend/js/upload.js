// ============= Resume Upload Functionality =============

let uploadedResumeData = null;

// File upload drag and drop
const dropZone = document.getElementById('dropZone');
const fileInput = document.getElementById('fileInput');

if (dropZone && fileInput) {
    // Drag and drop events
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.style.borderColor = 'var(--primary-color)';
        dropZone.style.backgroundColor = 'rgba(37, 99, 235, 0.05)';
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.style.borderColor = 'var(--border-color)';
        dropZone.style.backgroundColor = 'transparent';
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.style.borderColor = 'var(--border-color)';
        dropZone.style.backgroundColor = 'transparent';
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            displayFileName(files[0].name);
        }
    });

    // File input change
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            displayFileName(e.target.files[0].name);
        }
    });

    // Click to open file picker
    dropZone.addEventListener('click', () => {
        fileInput.click();
    });
}

function displayFileName(fileName) {
    const fileInfo = document.getElementById('fileInfo');
    const fileNameSpan = document.getElementById('fileName');
    
    if (fileInfo && fileNameSpan) {
        fileNameSpan.textContent = fileName;
        fileInfo.style.display = 'block';
    }
}

function clearFile() {
    const fileInput = document.getElementById('fileInput');
    const fileInfo = document.getElementById('fileInfo');
    
    if (fileInput) {
        fileInput.value = '';
    }
    if (fileInfo) {
        fileInfo.style.display = 'none';
    }
    uploadedResumeData = null;
}

// Extract resume data
async function extractResume() {
    hideMessages();

    const fileInput = document.getElementById('fileInput');
    const resumeText = document.getElementById('resumeText');
    const extractBtn = document.getElementById('extractBtn');
    const extractBtnText = document.getElementById('extractBtnText');
    const extractSpinner = document.getElementById('extractSpinner');

    let textToProcess = '';

    // Check file upload
    if (fileInput && fileInput.files.length > 0) {
        const file = fileInput.files[0];
        
        // Validate file type
        const allowedTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'application/msword', 'text/plain'];
        if (!allowedTypes.includes(file.type) && !file.name.match(/\.(pdf|docx|doc|txt)$/i)) {
            showError('Please upload a valid file (PDF, DOCX, DOC, or TXT)');
            return;
        }

        // Check file size (max 16MB)
        if (file.size > 16 * 1024 * 1024) {
            showError('File size exceeds 16MB limit');
            return;
        }

        // Show loading
        extractBtnText.style.display = 'none';
        extractSpinner.style.display = 'inline-block';
        extractBtn.disabled = true;

        try {
            // Upload file and extract text
            const formData = new FormData();
            formData.append('file', file);

            const response = await fetch('/api/upload-resume', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'File upload failed');
            }

            uploadedResumeData = data;
            textToProcess = data.resume_text;

            // Display in textarea
            if (resumeText) {
                resumeText.value = textToProcess;
            }

        } catch (error) {
            showError(error.message);
            extractBtnText.style.display = 'inline';
            extractSpinner.style.display = 'none';
            extractBtn.disabled = false;
            return;
        }
    } else if (resumeText && resumeText.value.trim()) {
        // Use pasted text
        textToProcess = resumeText.value.trim();
    } else {
        showError('Please upload a file or paste resume text');
        return;
    }

    // Show loading
    extractBtnText.style.display = 'none';
    extractSpinner.style.display = 'inline-block';
    extractBtn.disabled = true;

    try {
        // Extract resume data using API
        const response = await fetch('/api/extract-resume', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                resume_text: textToProcess
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Extraction failed');
        }

        // Store data
        uploadedResumeData = {
            resume_text: textToProcess,
            resume_data: data.resume_data,
            filename: fileInput && fileInput.files.length > 0 ? fileInput.files[0].name : 'resume'
        };

        // Store in session
        storeResumeData(uploadedResumeData);

        // Display extracted data
        displayExtractedData(data.resume_data);

        showSuccess('Resume extracted successfully!');

    } catch (error) {
        showError(error.message);
    } finally {
        extractBtnText.style.display = 'inline';
        extractSpinner.style.display = 'none';
        extractBtn.disabled = false;
    }
}

function displayExtractedData(resumeData) {
    const extractedSection = document.getElementById('extractedData');
    if (!extractedSection) return;

    // Display basic info
    document.getElementById('extractedName').textContent = resumeData.name || '-';
    document.getElementById('extractedEmail').textContent = resumeData.email || '-';
    document.getElementById('extractedPhone').textContent = resumeData.phone || '-';

    // Display skills
    const skillsContainer = document.getElementById('extractedSkills');
    if (skillsContainer) {
        skillsContainer.innerHTML = '';
        if (resumeData.skills && resumeData.skills.length > 0) {
            resumeData.skills.forEach(skill => {
                const tag = document.createElement('span');
                tag.className = 'skill-tag';
                tag.textContent = skill;
                skillsContainer.appendChild(tag);
            });
        } else {
            skillsContainer.innerHTML = '<p style="color: var(--text-secondary);">No skills detected</p>';
        }
    }

    // Display education
    const educationList = document.getElementById('extractedEducation');
    if (educationList) {
        educationList.innerHTML = '';
        if (resumeData.education && resumeData.education.length > 0) {
            resumeData.education.forEach(edu => {
                const li = document.createElement('li');
                li.textContent = edu.text || edu;
                educationList.appendChild(li);
            });
        } else {
            educationList.innerHTML = '<li style="color: var(--text-secondary);">No education found</li>';
        }
    }

    // Display experience
    const experienceList = document.getElementById('extractedExperience');
    if (experienceList) {
        experienceList.innerHTML = '';
        if (resumeData.experience && resumeData.experience.length > 0) {
            resumeData.experience.forEach(exp => {
                const li = document.createElement('li');
                li.textContent = exp.text || exp;
                experienceList.appendChild(li);
            });
        } else {
            experienceList.innerHTML = '<li style="color: var(--text-secondary);">No experience found</li>';
        }
    }

    extractedSection.style.display = 'block';
    window.scrollTo(0, extractedSection.offsetTop - 100);
}

function proceedToAnalysis() {
    if (!uploadedResumeData) {
        showError('No resume data found. Please extract resume first.');
        return;
    }

    // Store data and redirect
    storeResumeData(uploadedResumeData);
    window.location.href = 'analyze.html';
}

function resetForm() {
    // Clear all inputs
    const fileInput = document.getElementById('fileInput');
    const resumeText = document.getElementById('resumeText');
    const extractedSection = document.getElementById('extractedData');

    if (fileInput) fileInput.value = '';
    if (resumeText) resumeText.value = '';
    if (extractedSection) extractedSection.style.display = 'none';

    const fileInfo = document.getElementById('fileInfo');
    if (fileInfo) fileInfo.style.display = 'none';

    uploadedResumeData = null;
    hideMessages();
}

// Initialize character counter for resume text
if (document.getElementById('resumeText')) {
    const textarea = document.getElementById('resumeText');
    const counter = document.getElementById('charCount');

    textarea.addEventListener('input', function() {
        counter.textContent = this.value.length;
    });
}

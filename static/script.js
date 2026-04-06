// Global variables
let resumeContent = '';
let currentResumeData = null; // Store generated resume data to avoid duplicate API calls

// DOM Elements
const uploadArea = document.getElementById('uploadArea');
const resumeFile = document.getElementById('resumeFile');
const uploadStatus = document.getElementById('uploadStatus');
const resumePreview = document.getElementById('resumePreview');
const resumeContentTextarea = document.getElementById('resumeContent');
const jobDescription = document.getElementById('jobDescription');
const generateBtn = document.getElementById('generateBtn');
const generateStatus = document.getElementById('generateStatus');
const previewSection = document.getElementById('previewSection');
const previewContent = document.getElementById('previewContent');
const readyDownloadBtn = document.getElementById('readyDownloadBtn');
const downloadSection = document.getElementById('downloadSection');
const downloadPdfBtn = document.getElementById('downloadPdfBtn');
const downloadDocxBtn = document.getElementById('downloadDocxBtn');
const feedbackInput = document.getElementById('feedbackInput');
const regenerateBtn = document.getElementById('regenerateBtn');

if (readyDownloadBtn && downloadSection) {
    readyDownloadBtn.addEventListener('click', () => {
        downloadSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
}

// Upload Area Events
uploadArea.addEventListener('click', () => {
    resumeFile.click();
});

uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('dragover');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('dragover');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('dragover');

    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFileUpload(files[0]);
    }
});

resumeFile.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        handleFileUpload(e.target.files[0]);
    }
});

// Handle File Upload
async function handleFileUpload(file) {
    if (!file.name.toLowerCase().endsWith('.pdf')) {
        showStatus(uploadStatus, 'Only PDF files are supported', 'error');
        return;
    }

    if (file.size > 16 * 1024 * 1024) {
        showStatus(uploadStatus, 'File size must be less than 16MB', 'error');
        return;
    }

    showStatus(uploadStatus, 'Uploading and extracting resume...', 'info');

    const formData = new FormData();
    formData.append('resume', file);

    try {
        const response = await fetch('/api/upload-resume', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            resumeContent = data.resume_content;
            resumeContentTextarea.value = resumeContent;
            resumePreview.style.display = 'block';
            showStatus(uploadStatus, 'Resume successfully extracted!', 'success');
        } else {
            showStatus(uploadStatus, `Error: ${data.error}`, 'error');
        }
    } catch (error) {
        showStatus(uploadStatus, `Error: ${error.message}`, 'error');
    }
}

// Generate Resume (single API call, then preview)
generateBtn.addEventListener('click', async () => {
    await generateResume();
});

// Regenerate with Feedback
regenerateBtn.addEventListener('click', async () => {
    const feedback = feedbackInput.value.trim();
    if (!feedback) {
        showStatus(generateStatus, 'Please enter feedback to improve the resume', 'error');
        return;
    }
    await generateResume(feedback);
});

// Main Generate Function
async function generateResume(feedback = '') {
    const oldResume = resumeContentTextarea.value.trim();
    const jobDesc = jobDescription.value.trim();

    if (!oldResume) {
        showStatus(generateStatus, 'Please upload a resume first', 'error');
        return;
    }

    if (!jobDesc) {
        showStatus(generateStatus, 'Please enter a job description', 'error');
        return;
    }

    // Show loading state
    const isRegenerate = feedback !== '';
    const btn = isRegenerate ? regenerateBtn : generateBtn;
    const originalText = btn.innerHTML;

    btn.disabled = true;
    btn.innerHTML = isRegenerate
        ? '<span class="btn-icon">🔄</span> Regenerating...'
        : '<span class="btn-icon">⏳</span> Generating...';

    showStatus(generateStatus, isRegenerate
        ? 'Regenerating resume with your feedback...'
        : 'Generating your optimized resume with AI...', 'info');

    try {
        const response = await fetch('/api/generate-resume', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                old_resume: oldResume,
                job_description: jobDesc,
                feedback: feedback
            })
        });

        const data = await response.json();

        if (response.ok) {
            // Store the generated data (no need for another API call on download)
            currentResumeData = data.resume_data;

            // Display preview
            displayPreview(currentResumeData);

            // Show preview section
            previewSection.style.display = 'block';

            // Clear feedback after successful regeneration
            if (isRegenerate) {
                feedbackInput.value = '';
            }

            showStatus(generateStatus, isRegenerate
                ? 'Resume regenerated successfully! Review and download below.'
                : 'Resume generated successfully! Review and download below.', 'success');

            // Scroll to preview
            previewSection.scrollIntoView({ behavior: 'smooth' });
        } else {
            showStatus(generateStatus, `Error: ${data.error}`, 'error');
        }
    } catch (error) {
        showStatus(generateStatus, `Error: ${error.message}`, 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = originalText;
    }
}

// Download PDF (using stored data - NO new API call)
downloadPdfBtn.addEventListener('click', async () => {
    await downloadResume('pdf');
});

// Download DOCX (using stored data - NO new API call)
downloadDocxBtn.addEventListener('click', async () => {
    await downloadResume('docx');
});

// Download Resume Function
async function downloadResume(format) {
    if (!currentResumeData) {
        showStatus(generateStatus, 'Please generate a resume first', 'error');
        return;
    }

    const btn = format === 'pdf' ? downloadPdfBtn : downloadDocxBtn;
    const originalText = btn.innerHTML;

    btn.disabled = true;
    btn.innerHTML = `<span class="btn-icon">⏳</span> Preparing...`;

    try {
        const response = await fetch('/api/download-resume', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                resume_data: currentResumeData,
                format: format
            })
        });

        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `optimized_resume.${format}`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);

            showStatus(generateStatus, `Resume downloaded as ${format.toUpperCase()}!`, 'success');
        } else {
            const data = await response.json();
            showStatus(generateStatus, `Error: ${data.error}`, 'error');
        }
    } catch (error) {
        showStatus(generateStatus, `Error: ${error.message}`, 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = originalText;
    }
}

// Display Preview
function displayPreview(resumeData) {
    let html = '';

    // Name
    if (resumeData.name) {
        html += `<div class="preview-name">${resumeData.name}</div>`;
    }

    // Contact
    if (resumeData.contact) {
        const c = resumeData.contact;
        const contactParts = [];
        if (c.email) contactParts.push(c.email);
        if (c.phone) contactParts.push(c.phone);
        if (c.location) contactParts.push(c.location);
        if (c.linkedin && c.linkedin !== 'null') contactParts.push(c.linkedin);
        if (c.portfolio && c.portfolio !== 'null') contactParts.push(c.portfolio);
        html += `<div class="preview-contact">${contactParts.join(' | ')}</div>`;
    }

    // Summary
    if (resumeData.summary) {
        html += `<div class="preview-section-block">`;
        html += `<h3 class="preview-heading">Professional Summary</h3>`;
        html += `<p class="preview-summary">${resumeData.summary}</p>`;
        html += `</div>`;
    }

    // Experience
    if (resumeData.experience && resumeData.experience.length > 0) {
        html += `<div class="preview-section-block">`;
        html += `<h3 class="preview-heading">Experience</h3>`;
        resumeData.experience.forEach(exp => {
            html += `<div class="preview-item">`;
            html += `<div class="preview-item-header">`;
            html += `<strong>${exp.title}</strong> at ${exp.company}`;
            html += `</div>`;
            html += `<div class="preview-item-meta">${exp.location || ''} | ${exp.dates || ''}</div>`;
            if (exp.achievements && exp.achievements.length > 0) {
                html += `<ul class="preview-achievements">`;
                exp.achievements.forEach(ach => {
                    html += `<li>${ach}</li>`;
                });
                html += `</ul>`;
            }
            html += `</div>`;
        });
        html += `</div>`;
    }

    // Education
    if (resumeData.education && resumeData.education.length > 0) {
        html += `<div class="preview-section-block">`;
        html += `<h3 class="preview-heading">Education</h3>`;
        resumeData.education.forEach(edu => {
            html += `<div class="preview-item">`;
            html += `<div class="preview-item-header"><strong>${edu.degree}</strong></div>`;
            html += `<div class="preview-item-meta">${edu.institution}${edu.location ? ', ' + edu.location : ''} | ${edu.graduation || ''}</div>`;
            if (edu.details && edu.details !== 'null') {
                html += `<p>${edu.details}</p>`;
            }
            html += `</div>`;
        });
        html += `</div>`;
    }

    // Skills
    if (resumeData.skills) {
        html += `<div class="preview-section-block">`;
        html += `<h3 class="preview-heading">Skills</h3>`;
        if (resumeData.skills.technical && resumeData.skills.technical.length > 0) {
            html += `<p><strong>Technical:</strong> ${resumeData.skills.technical.join(', ')}</p>`;
        }
        if (resumeData.skills.soft && resumeData.skills.soft.length > 0) {
            html += `<p><strong>Soft Skills:</strong> ${resumeData.skills.soft.join(', ')}</p>`;
        }
        html += `</div>`;
    }

    // Certifications
    if (resumeData.certifications && resumeData.certifications.length > 0) {
        html += `<div class="preview-section-block">`;
        html += `<h3 class="preview-heading">Certifications</h3>`;
        html += `<ul class="preview-list">`;
        resumeData.certifications.forEach(cert => {
            if (cert && cert !== 'null') {
                html += `<li>${cert}</li>`;
            }
        });
        html += `</ul>`;
        html += `</div>`;
    }

    // Projects
    if (resumeData.projects && resumeData.projects.length > 0) {
        html += `<div class="preview-section-block">`;
        html += `<h3 class="preview-heading">Projects</h3>`;
        resumeData.projects.forEach(project => {
            html += `<div class="preview-item">`;
            html += `<div class="preview-item-header"><strong>${project.name}</strong></div>`;
            html += `<p>${project.description}</p>`;
            if (project.technologies && project.technologies.length > 0) {
                html += `<p class="preview-tech">Technologies: ${project.technologies.join(', ')}</p>`;
            }
            html += `</div>`;
        });
        html += `</div>`;
    }

    previewContent.innerHTML = html;
}

// Show Status Message
function showStatus(element, message, type) {
    element.textContent = message;
    element.className = `status-message ${type}`;
    element.style.display = 'block';

    if (type === 'success') {
        setTimeout(() => {
            element.style.display = 'none';
        }, 5000);
    }
}

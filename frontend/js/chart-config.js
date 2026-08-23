// ============= Chart.js Configuration =============

// Initialize charts after page load
document.addEventListener('DOMContentLoaded', function() {
    initializeCharts();
});

function initializeCharts() {
    // Check if Chart.js is loaded
    if (typeof Chart === 'undefined') {
        console.warn('Chart.js not loaded');
        return;
    }

    // Set global options
    Chart.defaults.font.family = "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif";
    Chart.defaults.color = '#6b7280';
    Chart.defaults.borderColor = '#e2e8f0';
    Chart.defaults.responsive = true;
    Chart.defaults.maintainAspectRatio = true;
}

// Create skill match chart
function createSkillMatchChart(canvasId, matched, missing) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    const matchedCount = matched.length;
    const missingCount = missing.length;

    return new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Matched Skills', 'Missing Skills'],
            datasets: [{
                data: [matchedCount, missingCount],
                backgroundColor: ['#10b981', '#ef4444'],
                borderColor: ['#059669', '#dc2626'],
                borderWidth: 2,
                padding: 10
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 15,
                        font: {
                            size: 14,
                            weight: '600'
                        }
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const label = context.label || '';
                            const value = context.parsed || 0;
                            return label + ': ' + value;
                        }
                    }
                }
            }
        }
    });
}

// Create score breakdown chart
function createScoreBreakdownChart(canvasId, score) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    // Estimate breakdown based on score
    const skillMatching = Math.min(score * 0.4, 40);
    const keywordPresence = Math.min(score * 0.3, 30);
    const contentStructure = Math.min(score * 0.2, 20);
    const formatQuality = Math.min(score * 0.1, 10);

    return new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Skill Match', 'Keywords', 'Content', 'Format'],
            datasets: [{
                label: 'Score Breakdown',
                data: [skillMatching, keywordPresence, contentStructure, formatQuality],
                backgroundColor: [
                    'rgba(37, 99, 235, 0.8)',
                    'rgba(59, 130, 246, 0.8)',
                    'rgba(96, 165, 250, 0.8)',
                    'rgba(147, 197, 253, 0.8)'
                ],
                borderColor: [
                    'rgba(37, 99, 235, 1)',
                    'rgba(59, 130, 246, 1)',
                    'rgba(96, 165, 250, 1)',
                    'rgba(147, 197, 253, 1)'
                ],
                borderWidth: 1,
                borderRadius: 5
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    beginAtZero: true,
                    max: 50,
                    ticks: {
                        font: {
                            size: 12
                        }
                    }
                },
                y: {
                    ticks: {
                        font: {
                            size: 13,
                            weight: '600'
                        }
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return 'Score: ' + Math.round(context.parsed.x) + '/50';
                        }
                    }
                }
            }
        }
    });
}

// Create score trend chart (for history)
function createScoreTrendChart(canvasId, analyses) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    // Prepare data
    const labels = analyses.map(a => new Date(a.created_at).toLocaleDateString());
    const scores = analyses.map(a => a.matching_score);

    return new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Matching Score Trend',
                data: scores,
                borderColor: '#2563eb',
                backgroundColor: 'rgba(37, 99, 235, 0.05)',
                borderWidth: 3,
                tension: 0.4,
                fill: true,
                pointBackgroundColor: '#2563eb',
                pointBorderColor: '#ffffff',
                pointBorderWidth: 2,
                pointRadius: 5,
                pointHoverRadius: 7
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: function(value) {
                            return value + '/100';
                        }
                    }
                }
            },
            plugins: {
                legend: {
                    position: 'top',
                    labels: {
                        padding: 15,
                        font: {
                            size: 14,
                            weight: '600'
                        }
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return 'Score: ' + context.parsed.y + '/100';
                        }
                    }
                }
            }
        }
    });
}

// Create radar chart for skill distribution
function createSkillRadarChart(canvasId, categories) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    const categoryNames = ['Programming', 'Web Dev', 'Database', 'Cloud', 'Soft Skills'];
    const skillCounts = [5, 8, 4, 6, 7]; // Example counts

    return new Chart(ctx, {
        type: 'radar',
        data: {
            labels: categoryNames,
            datasets: [{
                label: 'Skill Proficiency',
                data: skillCounts,
                borderColor: '#2563eb',
                backgroundColor: 'rgba(37, 99, 235, 0.2)',
                borderWidth: 2,
                pointBackgroundColor: '#2563eb',
                pointBorderColor: '#ffffff',
                pointBorderWidth: 2,
                pointRadius: 5
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                r: {
                    beginAtZero: true,
                    max: 10,
                    ticks: {
                        stepSize: 2
                    }
                }
            },
            plugins: {
                legend: {
                    position: 'top',
                    labels: {
                        padding: 15,
                        font: {
                            size: 14,
                            weight: '600'
                        }
                    }
                }
            }
        }
    });
}

// Create horizontal bar chart for strengths/weaknesses
function createStrengthsWeaknessesChart(canvasId, strengths, weaknesses) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    return new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Strengths', 'Weaknesses'],
            datasets: [{
                label: 'Count',
                data: [strengths, weaknesses],
                backgroundColor: [
                    'rgba(16, 185, 129, 0.8)',
                    'rgba(239, 68, 68, 0.8)'
                ],
                borderColor: [
                    'rgba(16, 185, 129, 1)',
                    'rgba(239, 68, 68, 1)'
                ],
                borderWidth: 2,
                borderRadius: 5
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    beginAtZero: true,
                    max: 10,
                    ticks: {
                        stepSize: 2
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

// Create comparison chart
function createComparisonChart(canvasId, label1, value1, label2, value2) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    return new Chart(ctx, {
        type: 'bar',
        data: {
            labels: [label1, label2],
            datasets: [{
                label: 'Comparison',
                data: [value1, value2],
                backgroundColor: [
                    'rgba(37, 99, 235, 0.8)',
                    'rgba(250, 204, 21, 0.8)'
                ],
                borderColor: [
                    'rgba(37, 99, 235, 1)',
                    'rgba(250, 204, 21, 1)'
                ],
                borderWidth: 2,
                borderRadius: 5
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

// Export functions
window.createSkillMatchChart = createSkillMatchChart;
window.createScoreBreakdownChart = createScoreBreakdownChart;
window.createScoreTrendChart = createScoreTrendChart;
window.createSkillRadarChart = createSkillRadarChart;
window.createStrengthsWeaknessesChart = createStrengthsWeaknessesChart;
window.createComparisonChart = createComparisonChart;

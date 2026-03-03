document.addEventListener('DOMContentLoaded', () => {
    // UI Elements
    const analyzeBtn = document.getElementById('analyze-btn');
    const repoInput = document.getElementById('repo-input');
    const loader = document.getElementById('loader');
    const errorContainer = document.getElementById('error-container');
    const errorMessage = document.getElementById('error-message');

    const navLinks = document.querySelectorAll('.nav-link');
    const tabContents = document.querySelectorAll('.tab-content');

    const valStars = document.getElementById('val-stars');
    const valForks = document.getElementById('val-forks');
    const valLang = document.getElementById('val-lang');
    const valIssues = document.getElementById('val-issues');

    const issuesList = document.getElementById('issues-list');
    const summaryHealth = document.getElementById('summary-health');
    const summaryPoints = document.getElementById('summary-points');
    const severityFilter = document.getElementById('severity-filter');

    // Chat Elements
    const chatToggle = document.getElementById('chat-toggle');
    const chatWidget = document.getElementById('chat-widget');
    const chatClose = document.getElementById('chat-close');
    const chatSend = document.getElementById('chat-send');
    const chatInput = document.getElementById('chat-input');
    const chatMessages = document.getElementById('chat-messages');

    let currentCharts = {};
    let allIssues = [];
    let currentRepo = "python/cpython";
    const API_BASE = window.location.origin;

    // Chart.js Default Styles
    Chart.defaults.color = '#94a3b8';
    Chart.defaults.font.family = "'Plus Jakarta Sans', sans-serif";

    // ===== Tab Navigation =====
    navLinks.forEach(link => {
        link.addEventListener('click', () => {
            const target = link.getAttribute('data-tab');
            navLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');
            tabContents.forEach(content => {
                content.style.display = content.id === `${target}-tab` ? 'block' : 'none';
            });
        });
    });

    // ===== Chat Toggle =====
    chatToggle.addEventListener('click', () => chatWidget.classList.toggle('active'));
    chatClose.addEventListener('click', () => chatWidget.classList.remove('active'));

    // ===== Chat Logic =====
    async function sendChatMessage() {
        const query = chatInput.value.trim();
        if (!query) return;

        addChatMessage('user', query);
        chatInput.value = '';

        try {
            const res = await fetch(`${API_BASE}/chat`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query, repo: currentRepo })
            });
            if (!res.ok) throw new Error('Chat failed');
            const data = await res.json();
            addChatMessage('ai', data.response);
        } catch (err) {
            addChatMessage('ai', "I'm sorry, I'm having trouble connecting right now. Please sync the repository first.");
        }
    }

    function addChatMessage(role, text) {
        const msg = document.createElement('div');
        msg.className = `msg msg-${role}`;
        msg.innerText = text;
        chatMessages.appendChild(msg);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    chatSend.addEventListener('click', sendChatMessage);
    chatInput.addEventListener('keypress', (e) => { if (e.key === 'Enter') sendChatMessage(); });

    // ===== Auto-parse GitHub URLs =====
    function parseRepo(input) {
        let val = input.trim();
        val = val.replace(/^https?:\/\/(www\.)?github\.com\//, '');
        val = val.replace(/\.git\/?$/, '');
        val = val.replace(/\/+$/, '');
        return val;
    }

    // ===== Core Sync flow =====
    analyzeBtn.addEventListener('click', async () => {
        const repo = parseRepo(repoInput.value);
        repoInput.value = repo;
        currentRepo = repo;

        loader.style.display = 'flex';
        errorContainer.style.display = 'none';

        try {
            // 1. Repo Info
            const infoRes = await fetch(`${API_BASE}/repo-info?repo=${encodeURIComponent(repo)}`);
            if (!infoRes.ok) throw new Error('Repository recon failed.');
            const info = await infoRes.json();
            updateStatsUI(info);

            // 2. Issue Analysis
            const analysisRes = await fetch(`${API_BASE}/analyze?repo=${encodeURIComponent(repo)}&limit=10`);
            if (!analysisRes.ok) {
                const err = await analysisRes.json();
                throw new Error(err.detail || 'Analysis sequence failed.');
            }
            const analysis = await analysisRes.json();
            allIssues = analysis.data;

            renderIssueCards(allIssues);
            renderSeverityChart(allIssues);
            renderAnalytics(allIssues);
            renderSummary(analysis.summary);

        } catch (err) {
            showError(err.message);
        } finally {
            loader.style.display = 'none';
        }
    });

    // ===== UI Rendering =====

    function updateStatsUI(info) {
        valStars.innerText = info.stars.toLocaleString();
        valForks.innerText = info.forks.toLocaleString();
        valLang.innerText = info.language;
        valIssues.innerText = info.open_issues.toLocaleString();
    }

    function renderSummary(summary) {
        if (!summary) return;
        summaryHealth.innerText = summary.overall_health;

        summaryPoints.innerHTML = `
            <div class="summary-point"><i data-lucide="shield-alert" style="color:var(--gemini-accent)"></i> <div>${summary.primary_risks.join(', ')}</div></div>
            <div class="summary-point"><i data-lucide="lightbulb" style="color:var(--gemini-secondary)"></i> <div>${summary.top_recommendation}</div></div>
            <div class="summary-point"><i data-lucide="smile" style="color:#10b981"></i> <div>Sentiment: ${summary.sentiment}</div></div>
        `;
        lucide.createIcons();
    }

    function renderIssueCards(issues) {
        issuesList.innerHTML = '';
        if (!issues.length) {
            issuesList.innerHTML = '<p style="text-align:center;color:var(--text-dim);padding:2rem;">No data found.</p>';
            return;
        }

        issues.forEach(issue => {
            const card = document.createElement('div');
            card.className = 'issue-item';
            card.innerHTML = `
                <div style="display:flex; justify-content:space-between; margin-bottom:0.5rem;">
                    <span style="font-weight:700; font-size:0.9rem;">#${issue.issue_id} ${issue.title}</span>
                    <span class="badge ${issue.severity}">${issue.severity}</span>
                </div>
                <div style="font-size:0.75rem; color:var(--text-dim); margin-bottom:1rem; font-family:'JetBrains Mono', monospace;">Category: ${issue.category.toUpperCase()} | Files: ${issue.possible_files.join(', ') || 'N/A'}</div>
                <div style="font-size:0.85rem; color:var(--text-secondary); padding:0.8rem; background:rgba(255,255,255,0.03); border-radius:10px; border-left:3px solid var(--gemini-primary)">
                    ${issue.reasoning}
                </div>
            `;
            issuesList.appendChild(card);
        });
    }

    function renderSeverityChart(issues) {
        if (currentCharts.severity) currentCharts.severity.destroy();
        const counts = { critical: 0, high: 0, medium: 0, low: 0 };
        issues.forEach(i => counts[i.severity]++);

        const ctx = document.getElementById('overview-chart').getContext('2d');
        currentCharts.severity = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['Critical', 'High', 'Medium', 'Low'],
                datasets: [{
                    data: [counts.critical, counts.high, counts.medium, counts.low],
                    backgroundColor: ['#ef4444', '#f59e0b', '#0ea5e9', '#10b981'],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: '75%',
                plugins: { legend: { position: 'bottom', labels: { boxWidth: 12, padding: 15 } } }
            }
        });
    }

    function renderAnalytics(issues) {
        if (currentCharts.matrix) currentCharts.matrix.destroy();
        const cats = {};
        issues.forEach(i => {
            if (!cats[i.category]) cats[i.category] = { critical: 0, high: 0, medium: 0, low: 0 };
            cats[i.category][i.severity]++;
        });

        const labels = Object.keys(cats);
        const ctx = document.getElementById('analytics-matrix').getContext('2d');
        currentCharts.matrix = new Chart(ctx, {
            type: 'bar',
            data: {
                labels,
                datasets: [
                    { label: 'Critical', data: labels.map(l => cats[l].critical), backgroundColor: '#ef4444' },
                    { label: 'High', data: labels.map(l => cats[l].high), backgroundColor: '#f59e0b' },
                    { label: 'Medium', data: labels.map(l => cats[l].medium), backgroundColor: '#0ea5e9' },
                    { label: 'Low', data: labels.map(l => cats[l].low), backgroundColor: '#10b981' }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: { stacked: true, grid: { display: false } },
                    y: { stacked: true, grid: { color: 'rgba(255,255,255,0.05)' } }
                },
                plugins: { legend: { position: 'top' } }
            }
        });
    }

    severityFilter.addEventListener('change', () => {
        const val = severityFilter.value;
        const filtered = val === 'all' ? allIssues : allIssues.filter(i => i.severity === val);
        renderIssueCards(filtered);
    });

    function showError(msg) {
        errorMessage.innerText = msg;
        errorContainer.style.display = 'block';
        setTimeout(() => { errorContainer.style.display = 'none'; }, 5000);
    }
});

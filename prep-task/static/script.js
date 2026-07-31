/* ==========================================================================
   PREPTRACK - HANDCRAFTED STUDENT DEVELOPER SCRIPT
   ========================================================================== */

let authToken = localStorage.getItem('preptrack_token') || null;
let currentUser = JSON.parse(localStorage.getItem('preptrack_user') || 'null');
let currentNav = 'dashboard';

let chartInstances = {};

document.addEventListener('DOMContentLoaded', () => {
    checkAuthSession();
});

/* --------------------------------------------------------------------------
   1. AUTHENTICATION & API REQUEST HELPER
   -------------------------------------------------------------------------- */
async function fetchWithAuth(url, options = {}) {
    options.headers = options.headers || {};
    if (authToken) {
        options.headers['Authorization'] = `Bearer ${authToken}`;
    }
    options.headers['Content-Type'] = options.headers['Content-Type'] || 'application/json';

    try {
        const response = await fetch(url, options);
        if (response.status === 401) {
            handleLogout("Session expired. Please log in again.");
            throw new Error("Unauthorized");
        }
        return response;
    } catch (err) {
        console.error("API Error:", err);
        throw err;
    }
}

function checkAuthSession() {
    const authOverlay = document.getElementById('auth-modal-overlay');
    const appContainer = document.getElementById('app-container');

    if (authToken && currentUser) {
        authOverlay.classList.remove('active');
        appContainer.classList.remove('hidden');

        document.getElementById('user-display-name').textContent = currentUser.full_name || currentUser.username;
        document.getElementById('user-display-username').textContent = `@${currentUser.username}`;

        switchNav('dashboard');
    } else {
        authOverlay.classList.add('active');
        appContainer.classList.add('hidden');
    }
}

function switchAuthTab(tab) {
    const loginBtn = document.getElementById('tab-login-btn');
    const regBtn = document.getElementById('tab-register-btn');
    const resetBtn = document.getElementById('tab-reset-btn');
    const loginForm = document.getElementById('login-form');
    const regForm = document.getElementById('register-form');
    const resetForm = document.getElementById('reset-form');

    [loginBtn, regBtn, resetBtn].forEach(btn => btn && btn.classList.remove('active'));
    [loginForm, regForm, resetForm].forEach(form => form && form.classList.add('hidden'));

    if (tab === 'login') {
        loginBtn.classList.add('active');
        loginForm.classList.remove('hidden');
    } else if (tab === 'register') {
        regBtn.classList.add('active');
        regForm.classList.remove('hidden');
    } else if (tab === 'reset') {
        resetBtn.classList.add('active');
        resetForm.classList.remove('hidden');
    }
}

function togglePasswordVisibility(inputId, btn) {
    const input = document.getElementById(inputId);
    const icon = btn.querySelector('i');
    if (!input || !icon) return;

    if (input.type === 'password') {
        input.type = 'text';
        icon.className = 'fa-solid fa-eye-slash';
    } else {
        input.type = 'password';
        icon.className = 'fa-solid fa-eye';
    }
}

async function handleLogin(e) {
    e.preventDefault();
    const username = document.getElementById('login-username').value.trim();
    const password = document.getElementById('login-password').value;

    try {
        const res = await fetch('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });

        const data = await res.json();
        if (!res.ok) {
            showToast(data.detail || "Login failed.", "error");
            return;
        }

        authToken = data.access_token;
        currentUser = data.user;
        localStorage.setItem('preptrack_token', authToken);
        localStorage.setItem('preptrack_user', JSON.stringify(currentUser));

        showToast(`Welcome back, ${currentUser.username}!`, "success");
        checkAuthSession();
    } catch (err) {
        showToast("Error connecting to server.", "error");
    }
}

async function handleRegister(e) {
    e.preventDefault();
    const username = document.getElementById('reg-username').value.trim();
    const email = document.getElementById('reg-email').value.trim();
    const full_name = document.getElementById('reg-fullname').value.trim();
    const password = document.getElementById('reg-password').value;

    try {
        const res = await fetch('/api/auth/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, email, full_name, password })
        });

        const data = await res.json();
        if (!res.ok) {
            showToast(data.detail || "Registration failed.", "error");
            return;
        }

        authToken = data.access_token;
        currentUser = data.user;
        localStorage.setItem('preptrack_token', authToken);
        localStorage.setItem('preptrack_user', JSON.stringify(currentUser));

        showToast("Account created successfully!", "success");
        checkAuthSession();
    } catch (err) {
        showToast("Error connecting to server.", "error");
    }
}

async function handleResetPassword(e) {
    e.preventDefault();
    const username = document.getElementById('reset-username').value.trim();
    const new_password = document.getElementById('reset-new-password').value;
    const confirm_password = document.getElementById('reset-confirm-password').value;

    if (new_password !== confirm_password) {
        showToast("Passwords do not match!", "error");
        return;
    }

    try {
        const res = await fetch('/api/auth/reset-password', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, new_password })
        });

        const data = await res.json();
        if (!res.ok) {
            showToast(data.detail || "Password reset failed.", "error");
            return;
        }

        showToast(data.message || "Password updated successfully!", "success");
        document.getElementById('login-username').value = username;
        document.getElementById('login-password').value = '';
        switchAuthTab('login');
    } catch (err) {
        showToast("Error connecting to server.", "error");
    }
}

function handleLogout(message = "Logged out successfully.") {
    authToken = null;
    currentUser = null;
    localStorage.removeItem('preptrack_token');
    localStorage.removeItem('preptrack_user');
    showToast(message, "info");
    checkAuthSession();
}

/* --------------------------------------------------------------------------
   2. VIEW NAVIGATION SWITCHER
   -------------------------------------------------------------------------- */
function switchNav(targetNav) {
    currentNav = targetNav;

    const titles = {
        'dashboard': 'Dashboard Overview',
        'tasks': 'Daily Task Tracker',
        'problems': 'Coding Problem Tracker',
        'progress': 'Progress Log',
        'analytics': 'Performance Analytics'
    };
    document.getElementById('page-title').textContent = titles[targetNav] || 'PrepTrack';

    document.querySelectorAll('.sidebar-nav .nav-item').forEach(item => {
        item.classList.remove('active');
        if (item.getAttribute('href') === `#${targetNav}`) {
            item.classList.add('active');
        }
    });

    document.querySelectorAll('.view-section').forEach(sec => {
        sec.classList.remove('active');
        sec.classList.add('hidden');
    });

    const targetSection = document.getElementById(`view-${targetNav}`);
    if (targetSection) {
        targetSection.classList.remove('hidden');
        targetSection.classList.add('active');
    }

    loadGlobalStats();
    if (targetNav === 'dashboard') loadDashboard();
    if (targetNav === 'tasks') loadTasks();
    if (targetNav === 'problems') loadProblems();
    if (targetNav === 'progress') loadProgressView();
    if (targetNav === 'analytics') loadAnalytics();
}

function toggleSidebar() {
    document.querySelector('.sidebar').classList.toggle('active');
}

/* --------------------------------------------------------------------------
   3. DASHBOARD STATS & RECENT ACTIVITY
   -------------------------------------------------------------------------- */
async function loadGlobalStats() {
    try {
        const res = await fetchWithAuth('/api/progress/summary');
        if (!res.ok) return;
        const data = await res.json();

        document.getElementById('top-streak-count').textContent = data.current_streak;
        document.getElementById('top-study-hours').textContent = data.total_study_hours.toFixed(1);

        document.getElementById('kpi-total-tasks').textContent = data.total_tasks;
        document.getElementById('kpi-completed-tasks').textContent = data.completed_tasks;
        document.getElementById('kpi-pending-tasks').textContent = data.pending_tasks;
        document.getElementById('kpi-solved-problems').textContent = data.solved_problems;

        document.getElementById('dash-completion-pct').textContent = `${data.completion_percentage}%`;
        document.getElementById('dash-progress-fill').style.width = `${data.completion_percentage}%`;

        document.getElementById('dash-streak-badge').innerHTML = `<i class="fa-solid fa-fire"></i> ${data.current_streak} Days`;
        document.getElementById('dash-hours-badge').textContent = `${data.total_study_hours} Hours`;
        document.getElementById('dash-weekly-badge').textContent = `${data.weekly_solved_problems} Problems`;

        return data;
    } catch (err) {
        console.error("Error loading stats:", err);
    }
}

async function loadDashboard() {
    const summary = await loadGlobalStats();
    if (!summary) return;

    const recentContainer = document.getElementById('dash-recent-activity');
    if (!summary.recent_activity || summary.recent_activity.length === 0) {
        recentContainer.innerHTML = `
            <li class="empty-list-item">
                <i class="fa-solid fa-inbox"></i>
                <p>No activity logged yet. Add a daily task or solve a coding problem!</p>
            </li>`;
        return;
    }

    recentContainer.innerHTML = summary.recent_activity.map(act => `
        <li class="rich-list-item">
            <div class="item-icon-box ${act.type === 'problem' ? 'icon-problems' : 'icon-tasks'}">
                <i class="${act.type === 'problem' ? 'fa-solid fa-code' : 'fa-solid fa-list-check'}"></i>
            </div>
            <div style="flex:1; overflow:hidden;">
                <h4 style="font-size:0.85rem; font-weight:600;" class="truncate">${escapeHtml(act.title)}</h4>
                <p style="font-size:0.75rem; color:var(--text-muted);">${act.status} &bull; ${formatTimestamp(act.timestamp)}</p>
            </div>
            ${act.badge ? `<span class="badge badge-emerald">${escapeHtml(act.badge)}</span>` : ''}
        </li>
    `).join('');
}

/* --------------------------------------------------------------------------
   4. TASK MANAGEMENT MODULE
   -------------------------------------------------------------------------- */
async function loadTasks() {
    const topic = document.getElementById('task-topic-filter').value;
    const status = document.getElementById('task-status-filter').value;
    const search = document.getElementById('task-search-input').value.trim();

    let queryParams = new URLSearchParams();
    if (topic) queryParams.append('topic', topic);
    if (status !== "") queryParams.append('completed', status);
    if (search) queryParams.append('search', search);

    const container = document.getElementById('tasks-list-container');
    container.innerHTML = '<li class="empty-list-item" style="grid-column: 1 / -1;"><i class="fa-solid fa-spinner fa-spin"></i><p>Loading tasks...</p></li>';

    try {
        const res = await fetchWithAuth(`/api/tasks?${queryParams.toString()}`);
        const tasks = await res.json();

        if (tasks.length === 0) {
            container.innerHTML = `
                <li class="empty-list-item" style="grid-column: 1 / -1;">
                    <i class="fa-solid fa-clipboard-list"></i>
                    <h3 style="font-size:0.95rem; margin-bottom:0.25rem;">No Tasks Found</h3>
                    <p>Click "Create Task" to add your preparation goals.</p>
                </li>`;
            return;
        }

        container.innerHTML = tasks.map(task => `
            <li class="grid-card-item">
                <div>
                    <div class="card-top-row">
                        <div class="checkbox-custom ${task.completed ? 'checked' : ''}" onclick="toggleTaskComplete('${task.id}')">
                            ${task.completed ? '<i class="fa-solid fa-check" style="font-size:0.7rem;"></i>' : ''}
                        </div>
                        <h3 class="item-title ${task.completed ? 'completed' : ''}" style="flex:1;">${escapeHtml(task.title)}</h3>
                    </div>
                    ${task.description ? `<p class="item-desc" style="padding-left:1.75rem;">${escapeHtml(task.description)}</p>` : ''}
                </div>
                <div class="card-bottom-row">
                    <div class="tag-group">
                        <span class="badge badge-emerald">${escapeHtml(task.topic)}</span>
                        <span class="badge badge-sand">${escapeHtml(task.category || "Coding Practice")}</span>
                        <span class="priority-tag priority-${task.priority.toLowerCase()}">${task.priority}</span>
                        <span style="color:var(--text-muted); font-size:0.75rem;"><i class="fa-solid fa-clock"></i> ${task.study_time_minutes || 45}m</span>
                    </div>
                    <div style="display:flex; gap:0.25rem;">
                        <button class="icon-btn" title="Edit" onclick="editTask('${task.id}')"><i class="fa-solid fa-pen" style="font-size:0.75rem;"></i></button>
                        <button class="icon-btn" title="Delete" onclick="deleteTask('${task.id}')"><i class="fa-solid fa-trash" style="font-size:0.75rem;"></i></button>
                    </div>
                </div>
            </li>
        `).join('');
    } catch (err) {
        showToast("Failed to load tasks.", "error");
    }
}

function openTaskModal(task = null) {
    const modal = document.getElementById('task-modal');
    const form = document.getElementById('task-form');
    form.reset();

    if (task) {
        document.getElementById('task-modal-title').innerHTML = '<i class="fa-solid fa-pen"></i> Edit Task';
        document.getElementById('task-edit-id').value = task.id;
        document.getElementById('task-title-input').value = task.title;
        document.getElementById('task-topic-input').value = task.topic;
        document.getElementById('task-category-input').value = task.category || "Coding Practice";
        document.getElementById('task-time-input').value = task.study_time_minutes || 45;
        document.getElementById('task-priority-input').value = task.priority;
        document.getElementById('task-date-input').value = task.due_date || '';
        document.getElementById('task-desc-input').value = task.description || '';
    } else {
        document.getElementById('task-modal-title').innerHTML = '<i class="fa-solid fa-list-check"></i> Create Daily Task';
        document.getElementById('task-edit-id').value = '';
    }

    modal.classList.add('active');
}

function closeTaskModal() {
    document.getElementById('task-modal').classList.remove('active');
}

async function handleTaskSubmit(e) {
    e.preventDefault();
    const taskId = document.getElementById('task-edit-id').value;
    const payload = {
        title: document.getElementById('task-title-input').value.trim(),
        topic: document.getElementById('task-topic-input').value.trim(),
        category: document.getElementById('task-category-input').value,
        study_time_minutes: parseInt(document.getElementById('task-time-input').value) || 45,
        priority: document.getElementById('task-priority-input').value,
        due_date: document.getElementById('task-date-input').value || null,
        description: document.getElementById('task-desc-input').value.trim()
    };

    try {
        const url = taskId ? `/api/tasks/${taskId}` : '/api/tasks';
        const method = taskId ? 'PUT' : 'POST';

        const res = await fetchWithAuth(url, {
            method: method,
            body: JSON.stringify(payload)
        });

        if (!res.ok) throw new Error();

        showToast(taskId ? "Task updated." : "Task created successfully.", "success");
        closeTaskModal();
        loadGlobalStats();
        if (currentNav === 'tasks') loadTasks();
        if (currentNav === 'dashboard') loadDashboard();
    } catch (err) {
        showToast("Error saving task.", "error");
    }
}

async function toggleTaskComplete(taskId) {
    try {
        const res = await fetchWithAuth(`/api/tasks/${taskId}/complete`, { method: 'PATCH' });
        if (!res.ok) throw new Error();
        loadGlobalStats();
        loadTasks();
    } catch (err) {
        showToast("Could not toggle task status.", "error");
    }
}

async function editTask(taskId) {
    try {
        const res = await fetchWithAuth(`/api/tasks/${taskId}`);
        if (!res.ok) throw new Error();
        const task = await res.json();
        openTaskModal(task);
    } catch (err) {
        showToast("Error fetching task details.", "error");
    }
}

async function deleteTask(taskId) {
    if (!confirm("Are you sure you want to delete this task?")) return;
    try {
        const res = await fetchWithAuth(`/api/tasks/${taskId}`, { method: 'DELETE' });
        if (!res.ok) throw new Error();
        showToast("Task deleted.", "success");
        loadGlobalStats();
        loadTasks();
    } catch (err) {
        showToast("Failed to delete task.", "error");
    }
}

/* --------------------------------------------------------------------------
   5. CODING PROBLEM TRACKER MODULE
   -------------------------------------------------------------------------- */
async function loadProblems() {
    const diff = document.getElementById('prob-diff-filter').value;
    const platform = document.getElementById('prob-platform-filter').value;
    const search = document.getElementById('prob-search-input').value.trim();

    let queryParams = new URLSearchParams();
    if (diff) queryParams.append('difficulty', diff);
    if (platform) queryParams.append('platform', platform);
    if (search) queryParams.append('search', search);

    const container = document.getElementById('problems-list-container');
    container.innerHTML = '<li class="empty-list-item" style="grid-column: 1 / -1;"><i class="fa-solid fa-spinner fa-spin"></i><p>Loading problems...</p></li>';

    try {
        const res = await fetchWithAuth(`/api/problems?${queryParams.toString()}`);
        const problems = await res.json();

        if (problems.length === 0) {
            container.innerHTML = `
                <li class="empty-list-item" style="grid-column: 1 / -1;">
                    <i class="fa-solid fa-laptop-code"></i>
                    <h3 style="font-size:0.95rem; margin-bottom:0.25rem;">No Coding Problems Found</h3>
                    <p>Click "Log Problem" to record solved LeetCode or HackerRank questions.</p>
                </li>`;
            return;
        }

        container.innerHTML = problems.map(prob => `
            <li class="grid-card-item">
                <div>
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
                        <span class="platform-tag">${escapeHtml(prob.platform)}</span>
                        <span class="diff-${prob.difficulty.toLowerCase()}">${prob.difficulty}</span>
                    </div>
                    <h3 style="font-size:0.98rem; font-weight:700; margin-bottom:0.35rem;">${escapeHtml(prob.title)}</h3>
                    ${prob.problem_url ? `<a href="${escapeHtml(prob.problem_url)}" target="_blank" class="problem-link"><i class="fa-solid fa-arrow-up-right-from-square" style="font-size:0.7rem;"></i> Open Problem</a>` : ''}
                    ${prob.notes ? `<p class="item-desc">${escapeHtml(prob.notes)}</p>` : ''}
                </div>
                <div class="card-bottom-row">
                    <div class="tag-group">
                        <span class="badge badge-emerald">${escapeHtml(prob.topic)}</span>
                        <span style="color:var(--text-muted); font-size:0.75rem;"><i class="fa-solid fa-stopwatch"></i> ${prob.time_taken_minutes}m</span>
                    </div>
                    <div style="display:flex; gap:0.25rem;">
                        <button class="icon-btn" title="Edit" onclick="editProblem('${prob.id}')"><i class="fa-solid fa-pen" style="font-size:0.75rem;"></i></button>
                        <button class="icon-btn" title="Delete" onclick="deleteProblem('${prob.id}')"><i class="fa-solid fa-trash" style="font-size:0.75rem;"></i></button>
                    </div>
                </div>
            </li>
        `).join('');
    } catch (err) {
        showToast("Failed to load coding problems.", "error");
    }
}

function openProblemModal(problem = null) {
    const modal = document.getElementById('problem-modal');
    const form = document.getElementById('problem-form');
    form.reset();

    if (problem) {
        document.getElementById('problem-modal-title').innerHTML = '<i class="fa-solid fa-pen"></i> Edit Solved Problem';
        document.getElementById('prob-edit-id').value = problem.id;
        document.getElementById('prob-title-input').value = problem.title;
        document.getElementById('prob-platform-input').value = problem.platform;
        document.getElementById('prob-diff-input').value = problem.difficulty;
        document.getElementById('prob-topic-input').value = problem.topic;
        document.getElementById('prob-time-input').value = problem.time_taken_minutes;
        document.getElementById('prob-url-input').value = problem.problem_url || '';
        document.getElementById('prob-notes-input').value = problem.notes || '';
    } else {
        document.getElementById('problem-modal-title').innerHTML = '<i class="fa-solid fa-laptop-code"></i> Log Solved Problem';
        document.getElementById('prob-edit-id').value = '';
    }

    modal.classList.add('active');
}

function closeProblemModal() {
    document.getElementById('problem-modal').classList.remove('active');
}

async function handleProblemSubmit(e) {
    e.preventDefault();
    const probId = document.getElementById('prob-edit-id').value;
    const payload = {
        title: document.getElementById('prob-title-input').value.trim(),
        platform: document.getElementById('prob-platform-input').value,
        difficulty: document.getElementById('prob-diff-input').value,
        topic: document.getElementById('prob-topic-input').value.trim(),
        time_taken_minutes: parseInt(document.getElementById('prob-time-input').value),
        problem_url: document.getElementById('prob-url-input').value.trim() || null,
        notes: document.getElementById('prob-notes-input').value.trim()
    };

    try {
        const url = probId ? `/api/problems/${probId}` : '/api/problems';
        const method = probId ? 'PUT' : 'POST';

        const res = await fetchWithAuth(url, {
            method: method,
            body: JSON.stringify(payload)
        });

        if (!res.ok) throw new Error();

        showToast(probId ? "Problem record updated." : "Problem logged successfully!", "success");
        closeProblemModal();
        loadGlobalStats();
        if (currentNav === 'problems') loadProblems();
        if (currentNav === 'dashboard') loadDashboard();
    } catch (err) {
        showToast("Error saving problem record.", "error");
    }
}

async function editProblem(probId) {
    try {
        const res = await fetchWithAuth(`/api/problems/${probId}`);
        if (!res.ok) throw new Error();
        const problem = await res.json();
        openProblemModal(problem);
    } catch (err) {
        showToast("Error fetching problem details.", "error");
    }
}

async function deleteProblem(probId) {
    if (!confirm("Are you sure you want to delete this problem log?")) return;
    try {
        const res = await fetchWithAuth(`/api/problems/${probId}`, { method: 'DELETE' });
        if (!res.ok) throw new Error();
        showToast("Problem log deleted.", "success");
        loadGlobalStats();
        loadProblems();
    } catch (err) {
        showToast("Failed to delete problem.", "error");
    }
}

/* --------------------------------------------------------------------------
   6. PROGRESS VIEW & TIMELINE LOG
   -------------------------------------------------------------------------- */
async function loadProgressView() {
    const summary = await loadGlobalStats();
    if (!summary) return;

    document.getElementById('progress-streak-val').textContent = summary.current_streak;
    document.getElementById('progress-hours-val').textContent = summary.total_study_hours.toFixed(1);
    document.getElementById('progress-solved-val').textContent = summary.solved_problems;

    const timelineContainer = document.getElementById('full-activity-log');
    if (!summary.recent_activity || summary.recent_activity.length === 0) {
        timelineContainer.innerHTML = '<li class="empty-list-item"><p>No progress records logged yet.</p></li>';
        return;
    }

    timelineContainer.innerHTML = summary.recent_activity.map(act => `
        <li class="rich-list-item">
            <div class="item-icon-box ${act.type === 'problem' ? 'icon-problems' : 'icon-completed'}">
                <i class="${act.type === 'problem' ? 'fa-solid fa-laptop-code' : 'fa-solid fa-circle-check'}"></i>
            </div>
            <div style="flex:1; overflow:hidden;">
                <h4 style="font-size:0.85rem; font-weight:600;" class="truncate">${escapeHtml(act.title)}</h4>
                <p style="font-size:0.75rem; color:var(--text-muted);">${act.status} &bull; ${formatTimestamp(act.timestamp)}</p>
            </div>
            ${act.badge ? `<span class="badge badge-emerald">${escapeHtml(act.badge)}</span>` : ''}
        </li>
    `).join('');
}

/* --------------------------------------------------------------------------
   7. ANALYTICS MODULE & CHART.JS
   -------------------------------------------------------------------------- */
async function loadAnalytics() {
    try {
        const res = await fetchWithAuth('/api/analytics/charts');
        if (!res.ok) return;
        const data = await res.json();

        // 1. Topic Pie Chart
        renderChart('chart-topic-pie', 'pie', {
            labels: data.topic_distribution.labels,
            datasets: [{
                data: data.topic_distribution.data,
                backgroundColor: ['#387a5c', '#d96b43', '#e6ccb2', '#f59e0b', '#2a4d3e', '#e07a5f']
            }]
        });

        // 2. Difficulty Breakdown
        renderChart('chart-difficulty-doughnut', 'doughnut', {
            labels: data.difficulty_distribution.labels,
            datasets: [{
                data: data.difficulty_distribution.data,
                backgroundColor: ['#10b981', '#f59e0b', '#e63946']
            }]
        });

        // 3. Platform Breakdown
        renderChart('chart-platform-bar', 'bar', {
            labels: data.platform_distribution.labels,
            datasets: [{
                label: 'Solved Problems',
                data: data.platform_distribution.data,
                backgroundColor: '#387a5c'
            }]
        }, {
            scales: { y: { beginAtZero: true, ticks: { precision: 0 } } }
        });

        // 4. Activity Line Chart
        renderChart('chart-timeline-line', 'line', {
            labels: data.activity_timeline.labels,
            datasets: [
                {
                    label: 'Problems Solved',
                    data: data.activity_timeline.solved_problems,
                    borderColor: '#387a5c',
                    backgroundColor: 'rgba(56, 122, 92, 0.1)',
                    fill: true,
                    tension: 0.3
                },
                {
                    label: 'Tasks Completed',
                    data: data.activity_timeline.completed_tasks,
                    borderColor: '#d96b43',
                    backgroundColor: 'rgba(217, 107, 67, 0.1)',
                    fill: true,
                    tension: 0.3
                }
            ]
        }, {
            scales: { y: { beginAtZero: true, ticks: { precision: 0 } } }
        });

    } catch (err) {
        showToast("Error loading analytics charts.", "error");
    }
}

function renderChart(canvasId, type, chartData, customOptions = {}) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    if (chartInstances[canvasId]) {
        chartInstances[canvasId].destroy();
    }

    chartInstances[canvasId] = new Chart(ctx, {
        type: type,
        data: chartData,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: { color: '#94a39b', font: { family: 'Plus Jakarta Sans' } }
                }
            },
            ...customOptions
        }
    });
}

/* --------------------------------------------------------------------------
   8. UTILITIES (TOAST NOTIFICATIONS & ESCAPING)
   -------------------------------------------------------------------------- */
function showToast(message, type = "info") {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;

    const iconMap = {
        'success': 'fa-solid fa-circle-check',
        'error': 'fa-solid fa-triangle-exclamation',
        'info': 'fa-solid fa-circle-info'
    };

    toast.innerHTML = `
        <i class="${iconMap[type] || iconMap.info}"></i>
        <span>${escapeHtml(message)}</span>
    `;

    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(30px)';
        setTimeout(() => toast.remove(), 300);
    }, 3500);
}

function escapeHtml(str) {
    if (!str) return '';
    return str.replace(/[&<>"']/g, match => ({
        '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
    }[match]));
}

function formatTimestamp(isoStr) {
    if (!isoStr) return '';
    try {
        const d = new Date(isoStr);
        return d.toLocaleDateString(undefined, { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
    } catch {
        return isoStr;
    }
}

// Auto-refresh jobs every 2 seconds
let refreshInterval;

function loadJobs() {
    fetch('/jobs')
        .then(response => response.json())
        .then(jobs => {
            renderJobs(jobs);
            updateStats(jobs);
        })
        .catch(error => console.error('Error loading jobs:', error));
}

function renderJobs(jobs) {
    const tbody = document.getElementById('jobsTableBody');

    if (jobs.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="no-jobs">No jobs yet...</td></tr>';
        return;
    }

    tbody.innerHTML = '';

    jobs.forEach(job => {
        const row = document.createElement('tr');
        row.className = `status-${job.status.toLowerCase()}`;

        // Build files summary
        const filesSummary = job.files.map(f => {
            const type = f.color === 'color' ? '🎨' : '⬛';
            return `${type} ${f.original_name} (${f.pages}, ${f.copies}x)`;
        }).join('<br>');

        row.innerHTML = `
            <td><span class="otp-badge">${job.otp}</span></td>
            <td class="files-cell">
                <strong>${job.file_count} file(s)</strong><br>
                <small>${filesSummary}</small>
            </td>
            <td><strong>₹${job.total_cost.toFixed(2)}</strong></td>
            <td><span class="status-badge status-${job.status.toLowerCase()}">${job.status}</span></td>
            <td>
                ${job.status === 'Waiting' ? 
                    `<button class="btn-confirm" onclick="confirmJob('${job.otp}')">Confirm ✅</button>` : 
                    '-'}
            </td>
        `;

        tbody.appendChild(row);
    });
}

function updateStats(jobs) {
    const total = jobs.reduce((sum, job) => sum + job.total_cost, 0);
    document.getElementById('jobCount').textContent = jobs.length;
    document.getElementById('totalEarned').textContent = `₹${total.toFixed(2)}`;
}

async function confirmJob(otp) {
    try {
        const response = await fetch(`/confirm/${otp}`, {
            method: 'POST'
        });

        if (response.ok) {
            loadJobs(); // Reload to show updated status
        }
    } catch (error) {
        console.error('Error confirming job:', error);
    }
}

// Start auto-refresh
loadJobs();
refreshInterval = setInterval(loadJobs, 2000);

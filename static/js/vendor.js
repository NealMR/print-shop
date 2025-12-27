let currentJobs = [];

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    fetchJobs();
    setInterval(fetchJobs, 5000); // Auto-refresh every 5 seconds
});

async function fetchJobs() {
    try {
        const response = await fetch('/jobs');
        const jobs = await response.json();

        // Only re-render if visible changes (simplified check)
        // For now, just render to ensure status updates
        currentJobs = jobs;
        renderJobs(jobs);
        updateStats(jobs);

        // Pulse indicator
        const indicator = document.getElementById('refreshIndicator');
        indicator.style.opacity = '1';
        setTimeout(() => indicator.style.opacity = '0.5', 500);

    } catch (error) {
        console.error('Error fetching jobs:', error);
    }
}

function renderJobs(jobs) {
    const tbody = document.getElementById('jobsTableBody');

    if (jobs.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="no-jobs">No jobs yet...</td></tr>';
        return;
    }

    tbody.innerHTML = jobs.map(job => {
        const fileList = job.files.map(f =>
            `<div style="font-size: 0.9em;">
                ${f.color === 'color' ? '🎨' : '⬛'} 
                ${f.original_name} 
                <span style="color:#888">(${f.pages}p x ${f.copies})</span>
             </div>`
        ).join('');

        let actions = '';

        if (job.status === 'Waiting') {
            actions = `
                <button class="btn-primary btn-action" onclick="confirmAndPrint('${job.otp}')">Confirm</button>
                <button class="btn-danger-small btn-action" onclick="updateStatus('${job.otp}', 'Cancelled')">Cancel</button>
            `;
        } else if (job.status === 'Confirmed') {
            actions = `
                <button class="btn-primary btn-action" onclick="printJob('${job.otp}')">🖨️ Print</button>
                <button class="btn-secondary-small btn-action" onclick="updateStatus('${job.otp}', 'Printing')">Mark Printing</button>
                <button class="btn-icon" onclick="updateStatus('${job.otp}', 'Cancelled')" title="Cancel">❌</button>
            `;
        } else if (job.status === 'Printing') {
            actions = `
                <button class="btn-submit btn-action" onclick="updateStatus('${job.otp}', 'Done')">✔️ Done</button>
                <button class="btn-icon" onclick="printJob('${job.otp}')" title="Reprint">🔄</button>
            `;
        } else if (job.status === 'Done' || job.status === 'Cancelled') {
            actions = `<button class="btn-icon" onclick="printJob('${job.otp}')" title="Reprint">🔄</button>`;
        } else {
            actions = '<span style="color:#888">-</span>';
        }

        const badgeClass = `badge-${job.status.toLowerCase()}`;
        const rowClass = `status-${job.status.toLowerCase()}`;

        return `
            <tr class="${rowClass}">
                <td><strong>${job.otp}</strong></td>
                <td>${fileList}</td>
                <td><strong>₹${job.total_cost.toFixed(2)}</strong></td>
                <td><span class="badge ${badgeClass}">${job.status}</span></td>
                <td>${actions}</td>
            </tr>
        `;
    }).join('');
}

function updateStats(jobs) {
    // Filter for today's jobs (created today) - simplified logic
    // Assuming API returns all recent jobs
    const count = jobs.length;
    const earned = jobs.reduce((sum, job) => sum + job.total_cost, 0);

    document.getElementById('jobCount').textContent = count;
    document.getElementById('totalEarned').textContent = `₹${earned.toFixed(2)}`;
}

async function updateStatus(otp, status) {
    try {
        const res = await fetch(`/api/job/${otp}/status`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ status: status })
        });
        if (res.ok) fetchJobs();
    } catch (e) { alert('Error updating status'); }
}

async function confirmAndPrint(otp) {
    // 1. Update status to Printing
    await updateStatus(otp, 'Confirmed'); // Set to Confirmed first or directly Printing? User asked confirm logic. 
    // Wait, User said "confirm and print just say confirm". I will set to Printing to indicate action.
    await updateStatus(otp, 'Printing');

    // 2. Send to printer
    printJob(otp, false);
}

async function printJob(otp, confirmPrompt = true) {
    if (confirmPrompt && !confirm('Send to physical printer?')) return;

    if (confirmPrompt) updateStatus(otp, 'Printing');

    try {
        const res = await fetch(`/print_job/${otp}`, { method: 'POST' });
        const data = await res.json();

        // Success - no alert needed
        if (data.results) {
            // Auto-transition to Done after 5 seconds
            setTimeout(() => {
                updateStatus(otp, 'Done');
            }, 5000);
        }
    } catch (e) {
        alert('Print command failed');
    }
}

async function clearAllData() {
    if (!confirm('⚠️ ARE YOU SURE?\n\nThis will delete ALL jobs, files, and reset history.\nThis cannot be undone.')) return;

    try {
        const res = await fetch('/api/clear_data', { method: 'POST' });
        const data = await res.json();
        if (data.success) {
            alert('All data cleared successfully');
            fetchJobs(); // Refresh table
        } else {
            alert('Failed to clear data');
        }
    } catch (e) {
        alert('Error clearing data');
    }
}

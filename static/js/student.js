let selectedFiles = [];
let filesData = [];

// File input change handler
document.getElementById('fileInput').addEventListener('change', function(e) {
    const files = Array.from(e.target.files);

    if (files.length === 0) return;

    // Add new files
    files.forEach(file => {
        if (file.type === 'application/pdf') {
            selectedFiles.push(file);
            filesData.push({
                name: file.name,
                color: 'bw',
                pages: 'all',
                duplex: 'single',
                copies: 1,
                cost: 0
            });
        }
    });

    renderFiles();
    updateTotal();
});

function renderFiles() {
    const container = document.getElementById('filesContainer');
    const placeholder = document.getElementById('uploadPlaceholder');
    const totalSection = document.getElementById('totalSection');

    if (selectedFiles.length === 0) {
        container.style.display = 'none';
        placeholder.style.display = 'flex';
        totalSection.style.display = 'none';
        return;
    }

    placeholder.style.display = 'none';
    container.style.display = 'block';
    totalSection.style.display = 'block';

    container.innerHTML = `
        <div class="files-header">
            <h3>Selected Files (${selectedFiles.length})</h3>
            <button type="button" class="btn-secondary-small" onclick="addMoreFiles()">+ Add More</button>
        </div>
    `;

    selectedFiles.forEach((file, index) => {
        const fileCard = createFileCard(file, index);
        container.innerHTML += fileCard;
    });

    // Re-attach event listeners after rendering
    attachFileCardListeners();
}

function createFileCard(file, index) {
    const data = filesData[index];
    return `
        <div class="file-card" data-index="${index}">
            <div class="file-header">
                <div class="file-info">
                    <span class="file-icon">📄</span>
                    <div class="file-details">
                        <div class="file-name">${file.name}</div>
                        <div class="file-size">${formatFileSize(file.size)}</div>
                    </div>
                </div>
                <button type="button" class="btn-remove" onclick="removeFile(${index})">✕</button>
            </div>

            <div class="file-options">
                <div class="form-row">
                    <div class="form-field">
                        <label>Type</label>
                        <select class="file-option" data-index="${index}" data-field="color">
                            <option value="bw" ${data.color === 'bw' ? 'selected' : ''}>Black & White</option>
                            <option value="color" ${data.color === 'color' ? 'selected' : ''}>Color</option>
                        </select>
                    </div>

                    <div class="form-field">
                        <label>Pages</label>
                        <input type="text" 
                               class="file-option" 
                               data-index="${index}" 
                               data-field="pages" 
                               value="${data.pages}" 
                               placeholder="e.g., 1-10 or all">
                    </div>
                </div>

                <div class="form-row">
                    <div class="form-field">
                        <label>Sides</label>
                        <select class="file-option" data-index="${index}" data-field="duplex">
                            <option value="single" ${data.duplex === 'single' ? 'selected' : ''}>Single Sided</option>
                            <option value="double" ${data.duplex === 'double' ? 'selected' : ''}>Double Sided</option>
                        </select>
                    </div>

                    <div class="form-field">
                        <label>Copies</label>
                        <input type="number" 
                               class="file-option" 
                               data-index="${index}" 
                               data-field="copies" 
                               value="${data.copies}" 
                               min="1" 
                               max="100">
                    </div>
                </div>
            </div>

            <div class="file-cost">
                Cost: <span class="cost-value" id="cost-${index}">₹${data.cost.toFixed(2)}</span>
            </div>
        </div>
    `;
}

function attachFileCardListeners() {
    const options = document.querySelectorAll('.file-option');
    options.forEach(option => {
        option.addEventListener('change', function() {
            const index = parseInt(this.dataset.index);
            const field = this.dataset.field;
            filesData[index][field] = this.value;
            calculateFileCost(index);
            updateTotal();
        });
    });
}

function calculateFileCost(index) {
    const data = filesData[index];

    // Parse pages
    let pages = 10; // default for "all"
    if (data.pages !== 'all') {
        if (data.pages.includes('-')) {
            const parts = data.pages.split('-');
            pages = parseInt(parts[1]) - parseInt(parts[0]) + 1;
        } else {
            pages = parseInt(data.pages) || 1;
        }
    }

    // Get rates (you can make this dynamic by fetching from server)
    const colorRate = 2.0;
    const bwRate = 0.5;

    const rate = data.color === 'color' ? colorRate : bwRate;
    let totalPages = pages * parseInt(data.copies);

    if (data.duplex === 'double') {
        totalPages = totalPages / 2;
    }

    const cost = totalPages * rate;
    filesData[index].cost = cost;

    // Update UI
    const costElement = document.getElementById(`cost-${index}`);
    if (costElement) {
        costElement.textContent = `₹${cost.toFixed(2)}`;
    }
}

function updateTotal() {
    const total = filesData.reduce((sum, file) => sum + file.cost, 0);
    document.getElementById('totalCost').textContent = `₹${total.toFixed(2)}`;
}

function removeFile(index) {
    selectedFiles.splice(index, 1);
    filesData.splice(index, 1);
    renderFiles();
    updateTotal();
}

function addMoreFiles() {
    document.getElementById('fileInput').click();
}

function formatFileSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

async function submitAllFiles() {
    if (selectedFiles.length === 0) {
        alert('Please select at least one file');
        return;
    }

    const formData = new FormData();

    // Add all files
    selectedFiles.forEach(file => {
        formData.append('files[]', file);
    });

    // Add files data as JSON
    formData.append('files_data', JSON.stringify(filesData));

    // Show loading
    document.getElementById('loadingOverlay').style.display = 'flex';

    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });

        const result = await response.json();

        if (result.success) {
            // Redirect to OTP page
            window.location.href = `/otp/${result.otp}`;
        } else {
            alert('Error: ' + (result.error || 'Upload failed'));
            document.getElementById('loadingOverlay').style.display = 'none';
        }
    } catch (error) {
        alert('Error: ' + error.message);
        document.getElementById('loadingOverlay').style.display = 'none';
    }
}

// Initial calculation for default values
filesData.forEach((file, index) => calculateFileCost(index));
updateTotal();

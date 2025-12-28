let selectedFiles = [];
let filesData = [];

// File input change handler
document.getElementById('fileInput').addEventListener('change', async function (e) {
    const files = Array.from(e.target.files);

    if (files.length === 0) return;

    // Add new files
    for (const file of files) {
        if (file.type === 'application/pdf') {
            const newIndex = selectedFiles.length; // Correct index for new item
            selectedFiles.push(file);

            // Initial placeholder data
            filesData.push({
                name: file.name,
                color: 'bw',
                pages: 'Counting...', // Temporary status
                realPageCount: 0,     // Store actual count
                duplex: 'single',
                copies: 1,
                cost: 0
            });

            // Render immediately with "Counting..."
            renderFiles();

            // accurate count
            try {
                const pageCount = await countPdfPages(file);
                // Update data with real count
                filesData[newIndex].realPageCount = pageCount;
                filesData[newIndex].pages = `1-${pageCount}`; // Default to range '1-N'

                // Recalculate (internal) and update UI (pages)
                calculateFileCost(newIndex);
                updateUIForFile(newIndex);
            } catch (error) {
                console.error("PDF Count Error:", error);
                filesData[newIndex].pages = '1';
                filesData[newIndex].realPageCount = 1;
                calculateFileCost(newIndex);
            }
        }
    }

    updateTotal();

    // Reset input to allow selecting the same file again if removed
    this.value = '';
});

// Helper to count pages using PDF.js
async function countPdfPages(file) {
    const arrayBuffer = await file.arrayBuffer();
    const pdf = await pdfjsLib.getDocument({ data: arrayBuffer }).promise;
    return pdf.numPages;
}

function updateUIForFile(index) {
    // Updates specific DOM elements to avoid full re-render flicker
    const pagesInput = document.querySelector(`.file-option[data-index="${index}"][data-field="pages"]`);

    if (pagesInput) {
        pagesInput.value = filesData[index].pages;
        if (filesData[index].realPageCount > 0) {
            pagesInput.placeholder = `Total: ${filesData[index].realPageCount} pages`;
        }
    }
}

function renderFiles() {
    const container = document.getElementById('filesContainer');
    const uploadArea = document.getElementById('fileUploadArea');
    const totalSection = document.getElementById('totalSection');

    if (selectedFiles.length === 0) {
        container.style.display = 'none';
        uploadArea.style.display = 'block'; // Show upload area
        totalSection.style.display = 'none';
        return;
    }

    uploadArea.style.display = 'none'; // Hide upload area completely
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
    const pagePlaceholder = data.realPageCount > 0 ? `Total: ${data.realPageCount} pages` : 'e.g., 1-10 or all';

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
                        <label>Pages (${data.realPageCount || '?'})</label>
                        <input type="text" 
                               class="file-option" 
                               data-index="${index}" 
                               data-field="pages" 
                               value="${data.pages}" 
                               placeholder="${pagePlaceholder}">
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

                <!-- Cost display removed -->
        </div>
    `;
}

function attachFileCardListeners() {
    const options = document.querySelectorAll('.file-option');
    options.forEach(option => {
        option.addEventListener('change', function () {
            const index = parseInt(this.dataset.index);
            const field = this.dataset.field;
            filesData[index][field] = this.value;
            calculateFileCost(index);
            updateTotal();
        });
    });
}

function calculateFileCost(index) {
    // Logic kept for internal data structure if needed, but display removed
    // We can simplify or keep it to pass data to backend, but backend recalculates anyway.
    // Keeping minimal logic just to fill the object, but not updating UI.
    const data = filesData[index];
    filesData[index].cost = 0; // Dummy value
}

function updateTotal() {
    // Removed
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
// updateTotal(); // Removed

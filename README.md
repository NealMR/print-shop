# Print Shop System - Multi-File Upload

## Features
- ✅ **Multi-File Upload**: Students can upload multiple PDF files at once
- ✅ **Individual Settings**: Each file has separate print options (Color/B&W, Pages, Sides, Copies)
- ✅ **Single OTP**: One OTP for all files in a batch
- ✅ **Auto UPI Redirect**: Automatic payment redirect after upload
- ✅ **Access Control**: Vendor dashboard only accessible from localhost
- ✅ **Mobile-Optimized**: Touch-friendly interface for students
- ✅ **Real-Time Updates**: Vendor dashboard auto-refreshes every 2 seconds

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

3. Access:
- **Students**: http://192.168.0.101:5000 (your local IP)
- **Vendor**: http://localhost:5000/vendor (on vendor's PC only)
- **Settings**: http://localhost:5000/settings

## Student Workflow
1. Connect to vendor's Wi-Fi
2. Open the print shop URL on phone
3. Select multiple PDF files
4. Set individual options for each file:
   - Print Type (Color/B&W)
   - Page Range (e.g., "1-10" or "all")
   - Sides (Single/Double)
   - Copies
5. See total cost calculated automatically
6. Click "Upload & Send"
7. Get OTP and auto-redirect to UPI payment
8. Done!

## Vendor Workflow
1. Open dashboard on PC (localhost:5000/vendor)
2. See all jobs with file details
3. Call out OTP
4. Click Confirm button
5. System handles printing automatically

## Key Features
- Each job can contain multiple files
- Each file has independent print settings
- All files in a job share one OTP
- Cost calculated per file and total for the job
- Vendor dashboard shows file count and details
- Mobile-first responsive design

## Database Structure
- **jobs**: Stores OTP, job files (as JSON), total cost, and status
- **config**: Stores vendor settings (UPI ID, printer names, rates)

## Security
- Vendor dashboard accessible only from localhost (127.0.0.1)
- Students cannot access /vendor or /settings
- File type validation (PDF only)
- Upload size limits (50MB)

## Tech Stack
- **Backend**: Flask + SQLite
- **Frontend**: Vanilla JavaScript + CSS
- **Theme**: Netflix-inspired dark theme (#141414, #E50914)

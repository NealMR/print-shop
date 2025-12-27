import os
import random
import sqlite3
import threading
import time
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, jsonify, redirect, url_for
from werkzeug.utils import secure_filename
import json

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max
ALLOWED_EXTENSIONS = {'pdf'}

# Database initialization
def init_db():
    conn = sqlite3.connect('printshop.db')
    c = conn.cursor()

    # Jobs table - now includes job_files as JSON
    c.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            otp TEXT UNIQUE NOT NULL,
            job_files TEXT NOT NULL,
            total_cost REAL NOT NULL,
            status TEXT DEFAULT 'Waiting',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Config table
    c.execute("""
        CREATE TABLE IF NOT EXISTS config (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """)

    # Default config
    defaults = {
        'vendor_upi': 'rahulprints@upi',
        'vendor_name': 'Rahul Prints',
        'color_rate': '2.0',
        'bw_rate': '0.5',
        'color_printer': 'Printer 2',
        'bw_printer': 'Printer 1'
    }

    for key, value in defaults.items():
        c.execute("INSERT OR IGNORE INTO config (key, value) VALUES (?, ?)", (key, value))

    conn.commit()
    conn.close()

init_db()

# Access control decorator
def localhost_only(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if request.remote_addr not in ['127.0.0.1', 'localhost', '::1']:
            return render_template('403.html'), 403
        return f(*args, **kwargs)
    return decorated_function

# Helper functions
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_config(key):
    conn = sqlite3.connect('printshop.db')
    c = conn.cursor()
    c.execute("SELECT value FROM config WHERE key = ?", (key,))
    result = c.fetchone()
    conn.close()
    return result[0] if result else None

def calculate_cost(pages_str, is_color, is_duplex, copies):
    """Calculate cost for a single file"""
    color_rate = float(get_config('color_rate') or 2.0)
    bw_rate = float(get_config('bw_rate') or 0.5)

    # Parse page range
    if pages_str.lower() == 'all' or not pages_str:
        pages = 10  # Default if "all"
    elif '-' in pages_str:
        try:
            start, end = pages_str.split('-')
            pages = int(end) - int(start) + 1
        except:
            pages = 1
    else:
        try:
            pages = int(pages_str)
        except:
            pages = 1

    rate = color_rate if is_color else bw_rate
    total_pages = copies * pages

    if is_duplex:
        total_pages = total_pages / 2

    return round(total_pages * rate, 2)

# Routes
@app.route('/')
def index():
    return redirect(url_for('student'))

@app.route('/student')
def student():
    return render_template('student.html')

@app.route('/upload', methods=['POST'])
def upload():
    try:
        files = request.files.getlist('files[]')
        files_data_json = request.form.get('files_data')

        if not files or not files_data_json:
            return jsonify({'error': 'No files or data provided'}), 400

        files_data = json.loads(files_data_json)

        # Generate single OTP for all files
        otp = str(random.randint(100, 999))

        job_files = []
        total_cost = 0

        # Process each file
        for i, file in enumerate(files):
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                unique_filename = f"{otp}_{i}_{filename}"
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
                file.save(filepath)

                # Get data for this specific file
                file_data = files_data[i]

                # Calculate cost for this file
                cost = calculate_cost(
                    file_data['pages'],
                    file_data['color'] == 'color',
                    file_data['duplex'] == 'double',
                    int(file_data['copies'])
                )

                total_cost += cost

                job_files.append({
                    'filename': unique_filename,
                    'original_name': filename,
                    'color': file_data['color'],
                    'pages': file_data['pages'],
                    'duplex': file_data['duplex'],
                    'copies': int(file_data['copies']),
                    'cost': cost
                })

        # Save to database
        conn = sqlite3.connect('printshop.db')
        c = conn.cursor()
        c.execute("""
            INSERT INTO jobs (otp, job_files, total_cost, status)
            VALUES (?, ?, ?, 'Waiting')
        """, (otp, json.dumps(job_files), total_cost))
        conn.commit()
        conn.close()

        # Return OTP and UPI link
        vendor_upi = get_config('vendor_upi')
        vendor_name = get_config('vendor_name')

        upi_link = f"upi://pay?pa={vendor_upi}&pn={vendor_name}&am={total_cost}&tn=Print%20Job%20{otp}&cu=INR"

        return jsonify({
            'success': True,
            'otp': otp,
            'total_cost': total_cost,
            'file_count': len(job_files),
            'upi_link': upi_link
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/otp/<otp>')
def show_otp(otp):
    conn = sqlite3.connect('printshop.db')
    c = conn.cursor()
    c.execute("SELECT total_cost, job_files FROM jobs WHERE otp = ?", (otp,))
    result = c.fetchone()
    conn.close()

    if not result:
        return "Invalid OTP", 404

    total_cost, job_files_json = result
    job_files = json.loads(job_files_json)

    vendor_upi = get_config('vendor_upi')
    vendor_name = get_config('vendor_name')
    upi_link = f"upi://pay?pa={vendor_upi}&pn={vendor_name}&am={total_cost}&tn=Print%20Job%20{otp}&cu=INR"

    return render_template('otp.html', 
                         otp=otp, 
                         total_cost=total_cost, 
                         file_count=len(job_files),
                         upi_link=upi_link)

@app.route('/vendor')
@localhost_only
def vendor():
    return render_template('vendor.html')

@app.route('/jobs')
@localhost_only
def get_jobs():
    conn = sqlite3.connect('printshop.db')
    c = conn.cursor()
    c.execute("SELECT otp, job_files, total_cost, status, created_at FROM jobs ORDER BY created_at DESC")
    rows = c.fetchall()
    conn.close()

    jobs = []
    for row in rows:
        job_files = json.loads(row[1])
        jobs.append({
            'otp': row[0],
            'files': job_files,
            'file_count': len(job_files),
            'total_cost': row[2],
            'status': row[3],
            'created_at': row[4]
        })

    return jsonify(jobs)

@app.route('/confirm/<otp>', methods=['POST'])
@localhost_only
def confirm_job(otp):
    conn = sqlite3.connect('printshop.db')
    c = conn.cursor()
    c.execute("UPDATE jobs SET status = 'Confirmed' WHERE otp = ?", (otp,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/settings')
@localhost_only
def settings():
    config_data = {}
    conn = sqlite3.connect('printshop.db')
    c = conn.cursor()
    c.execute("SELECT key, value FROM config")
    for row in c.fetchall():
        config_data[row[0]] = row[1]
    conn.close()
    return render_template('settings.html', config=config_data)

@app.route('/settings', methods=['POST'])
@localhost_only
def save_settings():
    conn = sqlite3.connect('printshop.db')
    c = conn.cursor()

    for key in ['vendor_upi', 'vendor_name', 'color_rate', 'bw_rate', 'color_printer', 'bw_printer']:
        value = request.form.get(key)
        if value:
            c.execute("UPDATE config SET value = ? WHERE key = ?", (value, key))

    conn.commit()
    conn.close()
    return redirect(url_for('settings'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True, load_dotenv=False)

import os
import random
import json
import sqlite3
from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from werkzeug.utils import secure_filename

from database import init_db, get_config, update_config, get_db_connection
from utils import allowed_file, calculate_cost, localhost_only, UPLOAD_FOLDER, cleanup_old_jobs, clear_all_data, count_pdf_pages
from printer_service import get_available_printers, send_to_printer

main_bp = Blueprint('main', __name__)

# --- Student Routes ---

# --- Captive Portal Routes ---
# Android
@main_bp.route('/generate_204')
@main_bp.route('/gen_204')
# Windows
@main_bp.route('/ncsi.txt')
@main_bp.route('/connecttest.txt')
# iOS & macOS
@main_bp.route('/hotspot-detect.html')
@main_bp.route('/library/test/success.html')
# Generic
@main_bp.route('/canonical.html')
@main_bp.route('/success.txt')
def captive_portal_checks():
    """Intercept connectivity checks from all major operating systems"""
    print(f"[*] Captive Portal Check intercepted from {request.remote_addr} for {request.path}")
    # Return 302 redirect to trigger portal detection
    response = redirect(url_for('main.student_upload'), code=302)
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    return response

# Catch-all for other random captive portal checks
@main_bp.app_errorhandler(404)
def page_not_found(e):
    # If it looks like a captive portal check (not a static file), redirect
    # Otherwise return actual 404
    if request.method == 'GET' and not request.path.startswith('/static'):
        print(f"[*] 404 Redirect from {request.remote_addr} for {request.path}")
        return redirect(url_for('main.student_upload'), code=302)
    return "Not Found", 404

@main_bp.route('/')
def student_upload():
    shop_name = get_config('vendor_name') or "Print Shop"
    shop_status = get_config('shop_status', 'Open')
    color_rate = get_config('color_rate', 5.0)
    bw_rate = get_config('bw_rate', 2.0)
    return render_template('student.html', 
                         shop_name=shop_name, 
                         shop_status=shop_status,
                         color_rate=color_rate,
                         bw_rate=bw_rate)

@main_bp.route('/upload', methods=['POST'])
def upload():
    # Check shop status
    if get_config('shop_status') == 'Closed':
        return jsonify({'error': 'Shop is currently closed'}), 503

    try:
        files = request.files.getlist('files[]')
        files_data_json = request.form.get('files_data')

        if not files or not files_data_json:
            return jsonify({'error': 'No files or data provided'}), 400

        files_data = json.loads(files_data_json)
        otp = str(random.randint(100, 999))
        job_files = []
        total_cost = 0

        for i, file in enumerate(files):
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                unique_filename = f"{otp}_{i}_{filename}"
                filepath = os.path.join(UPLOAD_FOLDER, unique_filename)
                file.save(filepath)

                file_data = files_data[i]
                
                # Get accurate page count if 'all'
                real_pages = file_data.get('pages', 'all')
                if str(real_pages).lower() == 'all':
                     # Count pages on server side
                     count = count_pdf_pages(filepath)
                     if count > 0:
                         real_pages = str(count)
                
                cost = calculate_cost(
                    file_data.get('pages', 'all'),
                    file_data['color'] == 'color',
                    file_data['duplex'] == 'double',
                    int(file_data['copies']),
                    filepath=filepath
                )
                total_cost += cost

                job_files.append({
                    'filename': unique_filename,
                    'original_name': filename,
                    'color': file_data['color'],
                    'pages': real_pages, # Store actual count if we found it
                    'duplex': file_data['duplex'],
                    'copies': int(file_data['copies']),
                    'cost': cost
                })

        conn = get_db_connection()
        c = conn.cursor()
        c.execute("""
            INSERT INTO jobs (otp, job_files, total_cost, status)
            VALUES (?, ?, ?, 'Waiting')
        """, (otp, json.dumps(job_files), total_cost))
        conn.commit()
        conn.close()

        vendor_upi = get_config('vendor_upi')
        vendor_name = get_config('vendor_name')
        upi_link = f"upi://pay?pa={vendor_upi}&pn={vendor_name}&am={total_cost:.2f}&tn=Print%20Job%20{otp}&cu=INR"

        return jsonify({
            'success': True,
            'otp': otp,
            'total_cost': total_cost,
            'file_count': len(job_files),
            'upi_link': upi_link
        })

    except Exception as e:
        print(f"Upload error: {e}")
        return jsonify({'error': str(e)}), 500

@main_bp.route('/otp/<otp>')
def show_otp(otp):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT total_cost, job_files FROM jobs WHERE otp = ?", (otp,))
    result = c.fetchone()
    conn.close()

    if not result:
        return "Invalid OTP", 404

    total_cost = result['total_cost']
    job_files = json.loads(result['job_files'])
    
    vendor_upi = get_config('vendor_upi')
    vendor_name = get_config('vendor_name')
    upi_link = f"upi://pay?pa={vendor_upi}&pn={vendor_name}&am={total_cost}&tn=Print%20Job%20{otp}&cu=INR"

    return render_template('otp.html', 
                         otp=otp, 
                         total_cost=total_cost, 
                         file_count=len(job_files),
                         upi_link=upi_link)

# --- Vendor/Admin Routes ---

@main_bp.route('/vendor')
@localhost_only
def vendor():
    return render_template('vendor.html')

@main_bp.route('/jobs')
@localhost_only
def get_jobs():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT otp, job_files, total_cost, status, created_at FROM jobs ORDER BY created_at DESC")
    rows = c.fetchall()
    conn.close()

    jobs = []
    for row in rows:
        job_files = json.loads(row['job_files'])
        jobs.append({
            'otp': row['otp'],
            'files': job_files,
            'file_count': len(job_files),
            'total_cost': row['total_cost'],
            'status': row['status'],
            'created_at': row['created_at']
        })
    return jsonify(jobs)

@main_bp.route('/api/job/<otp>/status', methods=['POST'])
@localhost_only
def update_job_status(otp):
    """API to update status (Confirmed, Printing, Done)"""
    data = request.json
    new_status = data.get('status')
    
    if new_status not in ['Confirmed', 'Printing', 'Done', 'Waiting', 'Cancelled']:
         return jsonify({'error': 'Invalid status'}), 400

    conn = get_db_connection()
    c = conn.cursor()
    c.execute("UPDATE jobs SET status = ? WHERE otp = ?", (new_status, otp))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@main_bp.route('/confirm/<otp>', methods=['POST'])
@localhost_only
def confirm_job(otp):
    """Legacy route for compatibility, sets to Confirmed"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("UPDATE jobs SET status = 'Confirmed' WHERE otp = ?", (otp,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@main_bp.route('/print_job/<otp>', methods=['POST'])
@localhost_only
def print_job(otp):
    """Send files to physical printer"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT job_files FROM jobs WHERE otp = ?", (otp,))
    result = c.fetchone()
    conn.close()
    
    if not result:
        return jsonify({'error': 'Job not found'}), 404
        
    job_files = json.loads(result['job_files'])
    
    # Get assigned roles
    printer_roles_json = get_config('printer_roles')
    printer_roles = {}
    if printer_roles_json:
        try:
            printer_roles = json.loads(printer_roles_json)
        except:
            pass
            
    # Helper to find printer
    def get_first_capable_printer(is_color_job):
        # iterate all roles
        for p_name, role in printer_roles.items():
            if role == 'none': continue
            
            if is_color_job:
                 if role in ['color', 'both']:
                     return p_name
            else:
                 # B/W job
                 if role in ['bw', 'both']:
                     return p_name
        return None

    results = []
    
    for f in job_files:
        filepath = os.path.join(UPLOAD_FOLDER, f['filename'])
        is_color = f['color'] == 'color'
        
        target_printer = get_first_capable_printer(is_color)
        
        if not target_printer:
            type_str = 'Color' if is_color else 'B&W'
            results.append(f"Error: No assigned printer found for {type_str}")
            continue
            
        success, msg = send_to_printer(filepath, target_printer)
        results.append(f"{f['original_name']} -> {target_printer}: {msg}")
        
    return jsonify({'results': results})

@main_bp.route('/settings')
@localhost_only
def settings():
    # Fetch all config
    config_data = {}
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT key, value FROM config")
    for row in c.fetchall():
        config_data[row['key']] = row['value']
    conn.close()

    # Parse printer roles
    printer_roles = {}
    if 'printer_roles' in config_data:
        try:
            printer_roles = json.loads(config_data['printer_roles'])
        except:
            printer_roles = {}
    
    # Fetch printers for dropdown
    printers = get_available_printers()
    
    return render_template('settings.html', config=config_data, printers=printers, printer_roles=printer_roles)

@main_bp.route('/settings', methods=['POST'])
@localhost_only
def save_settings():
    # Form fields to save
    fields = [
        'vendor_upi', 'vendor_name', 'color_rate', 'bw_rate', 'shop_status'
    ]
    
    for key in fields:
        value = request.form.get(key)
        if value is not None:
             update_config(key, value)

    # Save Printer Roles
    printer_roles = {}
    for key in request.form:
        if key.startswith('role_'):
             printer_name = key.replace('role_', '')
             role = request.form[key]
             printer_roles[printer_name] = role
    
    update_config('printer_roles', json.dumps(printer_roles))
             
    # Handle Data Clear
    if 'clear_memory' in request.form:
        print("DEBUG: Clear Memory Triggered")  # Debug Log
        if clear_all_data():
            print("DEBUG: Clear Memory Success")
        else:
            print("DEBUG: Clear Memory Failed")

    return redirect(url_for('main.settings'))

@main_bp.route('/api/clear_data', methods=['POST'])
@localhost_only
def api_clear_data():
    """API to clear all data"""
    if clear_all_data():
        return jsonify({'success': True})
    return jsonify({'error': 'Failed to clear data'}), 500

import os
import shutil
import time
from functools import wraps
from flask import request, render_template
from datetime import datetime, timedelta
from database import get_config, get_db_connection
from pypdf import PdfReader
import math

ALLOWED_EXTENSIONS = {'pdf'}
UPLOAD_FOLDER = 'uploads'

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def count_pdf_pages(filepath):
    try:
        reader = PdfReader(filepath)
        return len(reader.pages)
    except Exception as e:
        print(f"Error reading PDF {filepath}: {e}")
        return 0

def calculate_cost(pages_input, is_color, is_duplex, copies, filepath=None):
    """Calculate cost for a single file. 
       If filepath is provided and pages_input is 'all', counts actual pages."""
    color_rate = float(get_config('color_rate') or 2.0)
    bw_rate = float(get_config('bw_rate') or 0.5)

    # Determine number of pages
    pages = 0
    
    # helper for range parsing
    def parse_range(p_str):
        try:
            if '-' in p_str:
                start, end = p_str.split('-')
                return int(end) - int(start) + 1
            return int(p_str)
        except:
            return 0

    if not pages_input or str(pages_input).lower() == 'all':
        if filepath and os.path.exists(filepath):
            pages = count_pdf_pages(filepath)
            # fallback if PDF read fails
            if pages == 0: pages = 10 
        else:
             pages = 10 # Fallback if no file to check
    else:
        # It might be a range like "1-5" or "1,3,5"
        # Simple support for now: either single range or multiple comma-separated
        p_str = str(pages_input).lower()
        if ',' in p_str:
            parts = p_str.split(',')
            for part in parts:
                pages += parse_range(part.strip())
        else:
            pages = parse_range(p_str)
            
    if pages == 0: pages = 1 # Safety minimum

    rate = color_rate if is_color else bw_rate
    total_pages = copies * pages

    if is_duplex:
        # Round up to nearest sheet: 3 pages = 2 sheets cost
        total_pages = math.ceil(total_pages / 2)

    return round(total_pages * rate, 2)

def localhost_only(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if request.remote_addr not in ['127.0.0.1', 'localhost', '::1']:
            return render_template('403.html'), 403
        return f(*args, **kwargs)
    return decorated_function

def cleanup_old_jobs(hours=24):
    """Auto-cleanup files older than X hours"""
    try:
        cutoff = datetime.now() - timedelta(hours=hours)
        conn = get_db_connection()
        c = conn.cursor()
        
        # Find old jobs
        c.execute("SELECT job_files FROM jobs WHERE created_at < ?", (cutoff,))
        rows = c.fetchall()
        
        import json
        for row in rows:
            files = json.loads(row['job_files'])
            for f in files:
                filepath = os.path.join(UPLOAD_FOLDER, f['filename'])
                if os.path.exists(filepath):
                    os.remove(filepath)
        
        # Delete from DB
        c.execute("DELETE FROM jobs WHERE created_at < ?", (cutoff,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Cleanup error: {e}")
        return False

def clear_all_data():
    """Manual trigger to clear EVERYTHING"""
    success = True
    
    # 1. Clear Uploads
    if os.path.exists(UPLOAD_FOLDER):
        for filename in os.listdir(UPLOAD_FOLDER):
            file_path = os.path.join(UPLOAD_FOLDER, filename)
            try:
                if os.path.isfile(file_path):
                    # Retry logic for Windows file locking
                    max_retries = 3
                    for i in range(max_retries):
                        try:
                            os.unlink(file_path)
                            break
                        except PermissionError:
                            time.sleep(0.1)
                    else:
                         print(f"Failed to delete {filename} after retries")
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path, ignore_errors=True)
            except Exception as e:
                print(f'Failed to delete {file_path}. Reason: {e}')
                # Don't return False immediately, try to clear DB too
    
    # 2. Clear DB and Reset Auto-increment
    try:
        conn = get_db_connection()
        c = conn.cursor()
        c.execute("DELETE FROM jobs")
        # Reset ID counter
        c.execute("DELETE FROM sqlite_sequence WHERE name='jobs'")
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"DB Clear error: {e}")
        success = False

    print("DEBUG: Data clear attempt finished")
    return success

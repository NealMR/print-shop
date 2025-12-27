import requests
import json
import os
from pypdf import PdfWriter

BASE_URL = "http://127.0.0.1:5000"

def create_dummy_pdf(filename, pages=3):
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width=72, height=72)
    with open(filename, "wb") as f:
        writer.write(f)
    print(f"[TEST] Created dummy PDF '{filename}' with {pages} pages.")

def test_system():
    print("=== STARTING SYSTEM VERIFICATION ===")
    
    # 1. Setup: Create Test PDF
    pdf_path = "test_doc.pdf"
    create_dummy_pdf(pdf_path, pages=5)
    
    try:
        # 2. Configure Settings (Simulated Printer -> Both)
        print("\n[TEST] step 1: Configuring Printer Roles...")
        # Simulate form data for settings
        settings_data = {
            'role_Simulated Printer': 'both',
            'vendor_name': 'Test Shop',
            'vendor_upi': 'test@upi',
            'color_rate': '5.0',
            'bw_rate': '2.0',
            'shop_status': 'Open'
        }
        res = requests.post(f"{BASE_URL}/settings", data=settings_data)
        if res.status_code == 200:
            print("[PASS] Settings updated.")
        else:
            print(f"[FAIL] Settings update failed: {res.status_code}")
            return

        # 3. Upload File (Student Side)
        print("\n[TEST] Step 2: Uploading File (Student)...")
        files = {'files[]': ('test_doc.pdf', open(pdf_path, 'rb'), 'application/pdf')}
        # Metadata logic from frontend
        files_data = [{
            'name': 'test_doc.pdf',
            'color': 'bw', # B/W
            'pages': 'all',
            'duplex': 'single',
            'copies': 1
        }]
        
        res = requests.post(f"{BASE_URL}/upload", 
                          files=files, 
                          data={'files_data': json.dumps(files_data)})
        
        data = res.json()
        if data.get('success'):
            otp = data['otp']
            cost = data['total_cost']
            # Expected: 5 pages * 2.0 rate = 10.0
            print(f"[PASS] Upload Successful. OTP: {otp}")
            print(f"[CHECK] Cost Calculation: Got ₹{cost}, Expected ₹10.0")
            if cost == 10.0:
                print("[PASS] Price is Correct.")
            else:
                print("[FAIL] Price mismatch!")
        else:
            print(f"[FAIL] Upload failed: {data}")
            return

        # 4. Print Job (Vendor Side)
        print(f"\n[TEST] Step 3: Printing Job {otp} (Vendor)...")
        # Trigger print
        res = requests.post(f"{BASE_URL}/print_job/{otp}")
        print_data = res.json()
        
        results = print_data.get('results', [])
        print(f"[RESULT] Print Response: {results}")
        
        # Verify it went to Simulated Printer
        success = False
        for msg in results:
            if "Simulated Printer" in msg and "Simulated print successful" in msg:
                success = True
        
        if success:
            print("[PASS] Smart Routing worked: Job sent to Simulated Printer.")
        else:
            print("[FAIL] Smart Routing failed.")

    except Exception as e:
        print(f"[ERROR] Test failed with exception: {e}")
    finally:
        # Cleanup
        if os.path.exists(pdf_path):
            os.remove(pdf_path)
            
    print("\n=== VERIFICATION COMPLETE ===")

if __name__ == "__main__":
    test_system()

# Print Shop - Setup Guide for New PC

## Prerequisites
- Windows PC with Python 3.7+ installed
- Git installed (optional, can also download ZIP from GitHub)
- Admin access (required for Mobile Hotspot)

---

## Method 1: Quick Setup (Mobile Hotspot + QR Code)

### Step 1: Download the Code
**Option A - Using Git:**
```cmd
git clone https://github.com/NealMR/print-shop.git
cd print-shop
```

**Option B - Download ZIP:**
1. Go to: https://github.com/NealMR/print-shop
2. Click "Code" → "Download ZIP"
3. Extract to a folder (e.g., `C:\PrintShop`)

### Step 2: Install Python Dependencies
Open Command Prompt in the project folder:
```cmd
pip install -r requirements.txt
```

### Step 3: Generate QR Code
```cmd
python generate_qr.py
```
This creates `PrintShop_QR_Code.png` - Print this!

### Step 4: Configure Shop Settings
1. Run the app once:
   ```cmd
   python app.py
   ```
2. Open browser: `http://localhost:5000/vendor`
3. Go to Settings and configure:
   - Shop Name
   - UPI ID
   - Color/B&W rates
   - Printer roles

### Step 5: Start Mobile Hotspot
1. Windows Settings → Network & Internet → Mobile hotspot
2. Turn it ON
3. Note the network name

### Step 6: Run the Application
```cmd
python app.py
```

### Step 7: Print & Display QR Code
- Print `PrintShop_QR_Code.png` (A4 size)
- Place at counter with instructions:
  1. Connect to [Your Hotspot Name]
  2. Scan QR Code
  3. Upload documents

**Done! Users scan → Upload → Pay → Print** ✅

---

## Method 2: Full Captive Portal (Using Router)

### Prerequisites
- Jio/Airtel router OR any WiFi router
- Access to router admin panel

### Step 1-4: Same as Method 1

### Step 5: Configure Static IP

**Option A - DHCP Reservation (Recommended):**
1. Find your PC's MAC address:
   ```cmd
   ipconfig /all
   ```
   Look for "Physical Address" under WiFi adapter

2. Login to router (usually `192.168.1.1` or `192.168.29.1`)
3. Go to DHCP Settings → Address Reservation
4. Add reservation for your PC's MAC address
5. Assign IP (e.g., `192.168.1.100`)
6. Save & Note this IP

**Option B - Windows Static IP:**
1. Network Settings → Change Adapter Options
2. WiFi → Properties → IPv4 → Properties
3. Set:
   - IP: `192.168.1.100`
   - Subnet: `255.255.255.0`
   - Gateway: `192.168.1.1` (your router)
   - DNS: `8.8.8.8`

### Step 6: Configure Router DNS
1. Still in router settings
2. Find DHCP Server or DNS Settings
3. Set Primary DNS to your PC's IP (`192.168.1.100`)
4. Save & Reboot router

### Step 7: Update QR Code
Edit `generate_qr.py`, change line 15:
```python
url = "http://192.168.1.100"  # Your PC's static IP
```
Run:
```cmd
python generate_qr.py
```

### Step 8: Run Both Servers
Open TWO Command Prompts (as Administrator):

**Terminal 1:**
```cmd
python dns_server.py
```

**Terminal 2:**
```cmd
python app.py
```

**Done! Phones will now show "Sign in to network" popup automatically!** 🎉

---

## Troubleshooting

### "Port 80 already in use"
Stop IIS or other web servers:
```cmd
net stop http
```

### "Permission denied on Port 53"
Run Command Prompt as Administrator

### "Module not found"
Reinstall dependencies:
```cmd
pip install -r requirements.txt --force-reinstall
```

### Printer not found
1. Open `/vendor` → Settings
2. Assign printer roles (B/W, Color, Both)
3. Test print

---

## Daily Usage

### Method 1 (QR Code):
```cmd
python app.py
```

### Method 2 (Captive Portal):
```cmd
python dns_server.py  (Terminal 1)
python app.py         (Terminal 2)
```

---

## Support
Issues? Check: https://github.com/NealMR/print-shop/issues

import os
import sys

# Try importing win32 modules
try:
    import win32print
    import win32api
    PRINTERS_AVAILABLE = True
except ImportError:
    PRINTERS_AVAILABLE = False
    print("WARNING: pywin32 not installed. Printer features will be simulated.")

def get_available_printers():
    """Returns a list of available local printers"""
    if not PRINTERS_AVAILABLE:
        # Dummy data for testing/development
        return [
            {'name': 'Mock Printer 1 (B&W)', 'status': 'Ready'},
            {'name': 'Mock Printer 2 (Color)', 'status': 'Ready'}
        ]

    printer_list = []
    try:
        flags = win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
        printers = win32print.EnumPrinters(flags)
        
        for p in printers:
            # p is tuple: (flags, description, name, comment)
            printer_name = p[2]
            printer_list.append({'name': printer_name, 'status': 'Ready'})
            
    except Exception as e:
        print(f"Error enumerating printers: {e}")
        
    # Always add a simulated printer for testing
    printer_list.append({'name': 'Simulated Printer', 'status': 'Ready'})
    return printer_list

def send_to_printer(filepath, printer_name):
    """Sends a PDF file to the specified printer"""
    if not os.path.exists(filepath):
        return False, "File not found"
        
    # Handle Simulated Printer
    if printer_name == 'Simulated Printer':
        print(f"SIMULATION: 'Printing' {filepath} to Simulated Printer")
        return True, "Simulated print successful (Test)"

    if not PRINTERS_AVAILABLE:
        print(f"MOCK PRINT: Sending {filepath} to {printer_name}")
        return True, "Mock print successful"

    try:
        # Set default printer to the desired one temporarily
        current_default = win32print.GetDefaultPrinter()
        if current_default != printer_name:
            win32print.SetDefaultPrinter(printer_name)
            
        win32api.ShellExecute(0, "print", filepath, None, ".", 0)
        
        return True, "Sent to printer"
        
    except Exception as e:
        return False, str(e)

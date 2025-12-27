# Print Shop Management System

A comprehensive web-based solution for managing a local print shop. This system allows students to upload documents for printing and vendors to manage, route, and print jobs efficiently.

## Features

-   **Student Portal**:
    -   Upload multiple PDFs.
    -   Auto-calculation of printing costs based on page counts (server-side verified).
    -   Generates UPI payment links for easy payment.
    -   Secure OTP system for order claiming.

-   **Vendor Dashboard**:
    -   Real-time job queue.
    -   **Smart Printer Routing**: Assign roles (B/W Only, Color Only, Both) to printers for automatic job routing.
    -   Revenue tracking and job history.
    -   System settings management.

-   **Technology**:
    -   Backend: Flask (Python) with SQLite.
    -   Frontend: HTML/CSS/JS (Responsive).
    -   Printing: Windows Native Printing (pywin32) with simulation mode.

## Setup

1.  **Prerequisites**:
    -   Python 3.x installed.
    -   Git.

2.  **Installation**:
    -   Run `start_app.bat` to automatically install dependencies and start the server.
    -   Or manually:
        ```bash
        pip install -r requirements.txt
        python app.py
        ```

3.  **Usage**:
    -   **Vendor**: Go to `http://localhost:5000/vendor` to manage jobs and settings.
    -   **Student**: Go to `http://localhost:5000` (or the host IP) to upload files.

## Configuration
-   Go to `/vendor` -> **Settings** to:
    -   Set prices for Color and B/W pages.
    -   Configure your UPI ID.
    -   Assign roles to your connected printers.

## Testing
-   Use the "Simulated Printer" role in Settings to test the flow without physical printing.

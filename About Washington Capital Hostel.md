# 🏨 Washington Capital Hostel — Operations App

A production-ready daily operations management system for the Washington Capital Hostel, powered by a **Python Flask backend** and a local **SQLite database**.

---

## Quick Start (One-Click Launch)

To start the server and launch the application:
1. Double-click the **"Launch Hostel App.bat"** file.
2. The script will automatically:
   - Create a local Python virtual environment (`.venv`) if it doesn't exist yet.
   - Install all required libraries (`Flask` and `Flask-Cors`).
   - Start the backend server on `http://localhost:5000`.
   - Open the application automatically in your default web browser.
3. **Important**: Keep the console window open while using the app, as this runs the backend. You can close it when you are finished to stop the server.

---

## Key Features

| Tab | Description |
|---|---|
| **🏠 Dashboard** | Live occupancy map, daily metrics (total beds, occupied, free, revenue), checkout alerts |
| **🛏 Rooms Roster** | Detailed grid of all beds, guest check-in dates, remaining nights, and actions |
| **✅ Check In** | Intake form for registering new arrivals (includes auto-calculated checkouts) |
| **🚪 Check Out** | Easy dashboard to process guest check-outs, extend stays, and track key deposit returns |
| **📋 Reservations** | Track future bookings with **Pending**, **Confirmed**, and **Cancelled** status filters |
| **👥 Staff Rooms** | Manage room assignments for hostel staff (Floor 1 staff quarters, laundry, offices) |
| **💰 Finance** | Summary of daily/weekly income, cash/card breakdown, and CSV export for bookkeeping |

---

## Room Layout & Rules

### Rooms in This System (30 guest beds total)
* **Floor 1 (Private Rooms)**: Private Room 2, Private Room 3
* **Floor 2 (Guest Rooms)**: 
  * Floor 4 Dorm: Beds 4-A through 4-H (8 beds)
  * Floor 5 Dorm: Beds 5-A through 5-F (6 beds)
  * Floor 6 Dorm: Beds 6-A through 6-H (8 beds)
  * Floor 7 Dorm: Beds 7-A through 7-F (6 beds)

### Core Rules (Built-In)
* **10:00 AM Checkout**: The system automatically calculates remaining nights based on a strict 10:00 AM checkout time.
* **Overdue Highlights**: Active guests whose checkout times have passed are marked with a pulsing red banner on the dashboard and checkout rosters.

---

## Database & Data Backups

All operational data is stored in the **SQLite database** file named **`hostel.db`** in the project directory (local mode).

* **Safe Storage**: Clearing browser history, cookies, or cache will **NOT** delete your data. It is stored securely on your hard drive.
* **Multi-Device Support**: Since the backend runs a local server, other devices (e.g. tablet at the front desk, manager's laptop) on the same local network can access the app by navigating to `http://<your-pc-ip>:5000`.
* **Database Backup**: To back up all of your data, simply copy the file **`hostel.db`** to a secure location (e.g. USB drive, Google Drive). To restore, paste the backup file back into this directory.

---

## 🚀 Cloud Deployment (GCP)

This app is **production-ready for Google Cloud Platform (GCP)** deployment. For complete deployment instructions, see **[README-DEPLOYMENT.md](README-DEPLOYMENT.md)**.

### Quick Start - Deploy to GCP

1. **Prerequisites**: GCP account, gcloud CLI installed
2. **Setup Cloud SQL**: PostgreSQL database on GCP
3. **Deploy**: Run `gcloud app deploy app.yaml`
4. **Access**: Your app will be live at `https://hostel-app-YOUR_PROJECT.uc.r.appspot.com`

### Deployment Options

- **App Engine** (Recommended): Easiest, fully managed, auto-scaling
- **Cloud Run**: Container-based, pay-per-request pricing
- **Compute Engine**: Maximum control, manual scaling

See [README-DEPLOYMENT.md](README-DEPLOYMENT.md) for detailed instructions.

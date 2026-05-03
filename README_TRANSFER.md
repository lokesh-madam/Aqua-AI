# Project Transfer & Setup Guide

Follow these steps to set up and run the "Water Quality Analysis" project on a new system.

## Prerequisites
- Python 3.8 or higher installed on the system.
- Git (optional, for cloning the repository).

## Step 1: Copy Project Files
Copy all files from the current project directory to the new system, **excluding** the `.venv` folder.

## Step 2: Create a Virtual Environment
Open a terminal in the project directory on the new system and run:

### Windows:
```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

### macOS/Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

## Step 3: Install Dependencies
With the virtual environment activated, install the required packages:
```bash
pip install -r requirements.txt
```

## Step 4: Initialize the Database
Run the initialization script to set up the SQLite database:
```bash
python init_db.py
```

## Step 5: Run the Applications

### Option A: Flask Web Application (Analysis & Authentication)
```bash
python flask_app.py
```
*Access at: http://127.0.0.1:5000*

### Option B: Streamlit Dashboard (Visual Analytics)
```bash
streamlit run app.py
```
*Access at: http://localhost:8501*

---

## Troubleshooting
- **Missing Module Error:** Ensure the virtual environment is activated and `pip install -r requirements.txt` completed successfully.
- **Port Conflict:** If a port is already in use, you can change it in the respective script or use `--server.port` for Streamlit.

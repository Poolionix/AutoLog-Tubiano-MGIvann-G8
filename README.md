# AutoLog

AutoLog is a Django web application backed by PostgreSQL/Supabase for tracking registered vehicles, odometer readings, and user access roles.

## Features
- Account registration, login, logout, and profile viewing
- Role-based dashboard routing (owner and admin views)
- Vehicle management (create, read/search, update, and delete vehicle records)
- Environment-based settings, custom error pages (`403`, `404`, `500`), server-side validation, and atomic database writes

## Tech Stack
- Python / Django
- PostgreSQL / Supabase

## Running Locally
1. Create and activate a virtual environment (`venv`) and install dependencies:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
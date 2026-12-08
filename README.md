# AutoLog

AutoLog is a Django web application backed by PostgreSQL/Supabase for tracking registered vehicles, odometer readings, and user access roles for private vehicle owners and PUV operators.

- **Deployment Link:** https://autolog-tubiano-mgivann-g8.onrender.com
- **Repository:** https://github.com/Poolionix/AutoLog-Tubiano-MGIvann-G8

## Features
- Account registration, login, logout, and profile viewing (`CustomUser` with `user` and `admin` roles)
- Role-based dashboard routing (owner and admin views)
- Admin control panel with user listing and POST-based user deletion (with self-deletion protection)
- Vehicle management (create, read/search, update, and delete vehicle records across Motorcycle, Car/Sedan/SUV, Van, Truck, PUV/Jeepney/Tricycle, and Other)
- Ownership scoping for standard users, `403` access guards on restricted routes, environment-based settings, custom error pages (`403`, `404`, `500`), server-side validation, and atomic database writes

## Tech Stack
- Python / Django
- PostgreSQL / Supabase (Session Pooler)
- Gunicorn & WhiteNoise (Render)

## Test Accounts
*(Test credentials only — use these accounts to verify role-based functionality on the live deployment)*

| Role | Username | Password | Access Scope |
| :--- | :--- | :--- | :--- |
| **User (Owner)** | `CarlDib` | `UserTest123!` | Standard vehicle registration, odometer updates, and owner dashboard |
| **Admin** | `admin_test` | `AdminTest123!` | Full vehicle oversight and admin dashboard access |

## Deployment Steps (Render + Supabase)
1. **Database Setup (Supabase):** Created a hosted PostgreSQL database on Supabase and retrieved the Session Pooler connection credentials (`DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT=5432`).
2. **Production Configuration:** Configured `autolog_project/settings.py` to load sensitive values from environment variables (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, and database credentials) and enabled WhiteNoise (`CompressedManifestStaticFilesStorage`) for static file serving.
3. **Build Script (`build.sh`):** Added `build.sh` to install dependencies (`pip install -r requirements.txt`), collect static files (`python manage.py collectstatic --no-input`), and apply database migrations (`python manage.py migrate`).
4. **Render Web Service Setup:** Connected the GitHub repository (`Poolionix/AutoLog-Tubiano-MGIvann-G8`) to Render, set the branch to `main`, configured the Build Command (`./build.sh`) and Start Command (`gunicorn autolog_project.wsgi:application`), and added all production environment variables (`DEBUG=False`, `ALLOWED_HOSTS=autolog-tubiano-mgivann-g8.onrender.com`, `CSRF_TRUSTED_ORIGINS=https://autolog-tubiano-mgivann-g8.onrender.com`, `SECRET_KEY`, and Supabase credentials).
5. **Verification:** Deployed the service over HTTPS and verified login, role dashboards, vehicle CRUD operations, and error handling in an Incognito browser session.

## Running Locally
1. Create and activate a virtual environment (`venv`) and install dependencies:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
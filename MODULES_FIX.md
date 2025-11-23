# Fix: No Modules Appearing in Marketplace

## Problem
The marketplace page shows "No Modules Available" even though the application is running.

## Root Cause
The database doesn't contain any modules. Modules need to be initialized/seeded in the database before they appear in the marketplace.

## Solution

### Method 1: Using PowerShell Script (Recommended)
```powershell
.\init-modules.ps1
```

### Method 2: Using Python Script Directly
```powershell
cd backend
python init_modules.py
```

### Method 3: Using Docker (if running in containers)
```powershell
docker compose -f docker-compose.dev.yml exec backend python init_modules.py
```

## What Gets Created
The script initializes 6 modules:

1. **CV-Job Matcher** - $29.99/month (Featured)
   - Real-time job matching with AI

2. **ATS Checker** - $19.99/month (Featured)
   - CV optimization for ATS systems

3. **Advanced CV Analyzer** - $24.99/month
   - Deep CV analysis

4. **Interview Simulator** - $34.99/month (Featured)
   - AI-powered interview practice

5. **Code Assessment** - $39.99/month
   - Coding skills evaluation

6. **Salary Insights** - $14.99/month
   - Market salary data

## Verification

### Check via API
Visit: http://localhost:8000/api/modules/marketplace/debug/

This will show:
- Total modules in database
- Active modules count
- List of all modules

### Check via Frontend
Visit: http://localhost:5173/marketplace

You should see all 6 modules displayed in a grid.

## Troubleshooting

### If modules still don't appear:

1. **Check backend is running**
   ```powershell
   # Backend should be on http://localhost:8000
   curl http://localhost:8000/api/modules/marketplace/debug/
   ```

2. **Check database connection**
   ```powershell
   cd backend
   python manage.py dbshell
   # Then run: SELECT COUNT(*) FROM modules;
   ```

3. **Check for errors in backend logs**
   - Look at terminal where backend is running
   - Check for database connection errors

4. **Re-run migrations**
   ```powershell
   cd backend
   python manage.py migrate
   python init_modules.py
   ```

## API Endpoints

- `GET /api/modules/marketplace/` - List all active modules
- `GET /api/modules/marketplace/debug/` - Debug info about modules
- `GET /api/modules/marketplace/{id}/` - Get single module details
- `POST /api/modules/marketplace/{id}/purchase/` - Purchase/start trial

## Notes

- The script is idempotent - it won't create duplicates if run multiple times
- Modules are marked as `is_active=True` by default
- Each module has a 7-14 day free trial
- Modules support monthly, annual, and lifetime pricing

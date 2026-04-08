@echo off
echo.
echo  Smart Hostel Gatepass System - Setup (Windows)
echo ================================================
echo.


cd backend

echo [1/5] Creating virtual environment...
python -m venv venv

echo [2/5] Activating virtual environment...
call venv\Scripts\activate

echo [3/5] Installing dependencies...
pip install --upgrade pip -q
pip install -r requirements.txt -q

echo [4/5] Running migrations...
python manage.py makemigrations accounts students gatepass security notifications
python manage.py migrate

echo [5/5] Seeding demo data...
python manage.py seed_data

mkdir media\qrcodes 2>nul

echo.
echo ================================================
echo  Setup complete!
echo.
echo  Start server:
echo    cd backend ^& venv\Scripts\activate ^& python manage.py runserver
echo.
echo  Open frontend\login.html in browser
echo.
echo  Demo credentials:
echo    Student  : alice@student.com   / student123
echo    Warden   : warden@hostel.com   / warden123
echo    Security : security@hostel.com / security123
echo ================================================
pause

#!/bin/bash
# ═══════════════════════════════════════════════════════════
#  Smart Hostel Gatepass System — Quick Setup Script
# ═══════════════════════════════════════════════════════════

set -e

echo ""
echo "🏫  Smart Hostel Gatepass System — Setup"
echo "══════════════════════════════════════════"
echo ""

# Check Python
if ! command -v python3 &>/dev/null; then
  echo "❌ Python 3 is required. Install it from https://python.org"
  exit 1
fi

cd backend

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate
echo "⚡ Activating virtual environment..."
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null

# Install dependencies
echo "📥 Installing Python dependencies..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

echo ""
echo "🗄️  Running database migrations..."
python manage.py makemigrations accounts students gatepass security notifications
python manage.py migrate

echo ""
echo "🌱 Seeding demo data..."
python manage.py seed_data

echo ""
echo "📁 Creating media directories..."
mkdir -p media/qrcodes

echo ""
echo "══════════════════════════════════════════"
echo "✅  Setup complete!"
echo ""
echo "🚀 Start the backend server:"
echo "   cd backend"
echo "   source venv/bin/activate"
echo "   python manage.py runserver"
echo ""
echo "🌐 Open the frontend:"
echo "   Open frontend/login.html in your browser"
echo "   (Use Live Server in VS Code for best results)"
echo ""
echo "🔑 Demo Login Credentials:"
echo "   Student  : alice@student.com   / student123"
echo "   Warden   : warden@hostel.com   / warden123"
echo "   Security : security@hostel.com / security123"
echo "   Admin    : admin@hostel.com    / admin123  (Django admin)"
echo ""
echo "📚 Admin Panel: http://127.0.0.1:8000/admin/"
echo "📡 API Base   : http://127.0.0.1:8000/api/"
echo "══════════════════════════════════════════"

# 🏫 Smart Hostel Gatepass & Chatbot System

A production-ready, full-stack hostel management system with QR-based gatepass verification, role-based dashboards, and an AI chatbot assistant.

---

## ✨ Features

| Module | Features |
|--------|---------|
| 🔐 Auth | JWT login, role-based access (Student / Warden / Security) |
| 🎓 Student | Dashboard, profile, create gatepass, history, QR download |
| 🧑‍🏫 Warden | Dashboard, approve/reject requests, QR auto-generation |
| 🛡️ Security | Camera QR scanner, manual verify, scan logs |
| 🤖 Chatbot | Floating AI assistant with smart hostel Q&A |
| 📄 PDF | Download gatepass as formatted PDF with QR code |
| 📧 Email | Automatic email on approval/rejection |
| 📱 WhatsApp | Twilio WhatsApp notifications |

---

## 🧱 Tech Stack

**Backend**
- Django 4.2 + Django REST Framework
- SimpleJWT authentication
- SQLite (swap to PostgreSQL for production)
- `qrcode` + `Pillow` for QR generation
- `reportlab` for PDF generation
- `twilio` for WhatsApp

**Frontend**
- Pure HTML5 + CSS3 + Vanilla JavaScript
- Axios for API calls
- `html5-qrcode` for camera-based QR scanning
- Dark glassmorphism UI (no frameworks)

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- pip

### Linux / macOS
```bash
chmod +x setup.sh
./setup.sh
```

### Windows
```bat
setup.bat
```

### Manual Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python manage.py makemigrations accounts students gatepass security notifications
python manage.py migrate
python manage.py seed_data

mkdir -p media/qrcodes
python manage.py runserver
```

---

## 🌐 Accessing the App

| URL | Description |
|-----|-------------|
| `frontend/login.html` | Login page |
| `http://127.0.0.1:8000/admin/` | Django admin panel |
| `http://127.0.0.1:8000/api/` | REST API base |

> **Tip:** Use VS Code Live Server extension to serve the frontend on `http://localhost:5500`

---

## 🔑 Demo Credentials

| Role | Email | Password |
|------|-------|----------|
| 🎓 Student | `alice@student.com` | `student123` |
| 🎓 Student | `bob@student.com` | `student123` |
| 🧑‍🏫 Warden | `warden@hostel.com` | `warden123` |
| 🛡️ Security | `security@hostel.com` | `security123` |
| 👑 Admin | `admin@hostel.com` | `admin123` |

---

## 📁 Project Structure

```
hostel_gatepass/
├── backend/
│   ├── accounts/          # Custom User model + JWT auth
│   │   └── management/commands/seed_data.py
│   ├── students/          # StudentProfile model + APIs
│   ├── gatepass/          # GatepassRequest + QR + PDF
│   ├── warden/            # Approve/reject + notifications
│   ├── security/          # EntryExitLog + scan API
│   ├── chatbot/           # Rule-based chatbot
│   ├── notifications/     # Email + WhatsApp services
│   ├── permissions.py     # IsStudent / IsWarden / IsSecurity
│   ├── hostel_project/    # Django settings + URLs
│   ├── requirements.txt
│   └── manage.py
│
├── frontend/
│   ├── login.html
│   ├── student/
│   │   ├── dashboard.html
│   │   ├── profile.html
│   │   ├── create.html
│   │   ├── history.html
│   │   └── details.html
│   ├── warden/
│   │   ├── dashboard.html
│   │   ├── requests.html
│   │   └── request-detail.html
│   ├── security/
│   │   ├── dashboard.html
│   │   ├── scanner.html
│   │   └── logs.html
│   └── assets/
│       ├── css/
│       │   ├── global.css     # Dark glassmorphism theme
│       │   └── chatbot.css    # Chatbot widget styles
│       └── js/
│           ├── api.js         # Axios instance + API helpers
│           ├── utils.js       # Toast, sidebar, formatting
│           ├── sidebar.js     # Dynamic sidebar renderer
│           └── chatbot.js     # Floating chatbot widget
│
├── setup.sh   (Linux/macOS)
└── setup.bat  (Windows)
```

---

## 📡 API Reference

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/token/` | Login → get JWT |
| POST | `/api/token/refresh/` | Refresh token |
| GET | `/api/auth/me/` | Current user info |

### Student
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/student/dashboard/` | Stats + recent requests |
| GET | `/api/student/profile/` | Profile details |

### Gatepass
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/gatepass/create/` | Submit new request |
| GET | `/api/gatepass/my/` | My gatepasses |
| GET | `/api/gatepass/history/?status=approved` | Filtered history |
| GET | `/api/gatepass/<id>/` | Detail view |
| GET | `/api/gatepass/qrcode/<id>/` | QR code URL |
| GET | `/api/gatepass/pdf/<id>/` | Download PDF |

### Warden
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/warden/dashboard/` | Overview stats |
| GET | `/api/warden/requests/?status=pending` | All requests |
| GET | `/api/warden/request/<id>/` | Request detail |
| POST | `/api/warden/approve/<id>/` | Approve + generate QR |
| POST | `/api/warden/reject/<id>/` | Reject with remarks |

### Security
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/security/scan/` | Verify QR scan |
| GET | `/api/security/logs/` | Scan history |

### Chatbot & Notifications
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/chatbot/` | Send message |
| POST | `/api/notify/email/` | Send email |
| POST | `/api/notify/whatsapp/` | Send WhatsApp |

---

## ⚙️ Configuration

### Email (Gmail SMTP)
In `backend/hostel_project/settings.py`:
```python
EMAIL_HOST_USER     = 'your@gmail.com'
EMAIL_HOST_PASSWORD = 'your_app_password'  # Gmail App Password
```

### WhatsApp (Twilio)
```python
TWILIO_ACCOUNT_SID    = 'ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'
TWILIO_AUTH_TOKEN     = 'your_auth_token'
TWILIO_WHATSAPP_FROM  = 'whatsapp:+14155238886'
```

Or use environment variables:
```bash
export EMAIL_HOST_USER=your@gmail.com
export EMAIL_HOST_PASSWORD=your_app_password
export TWILIO_ACCOUNT_SID=ACxxx
export TWILIO_AUTH_TOKEN=xxx
```

---

## 🔒 Security Notes for Production

1. Change `SECRET_KEY` in settings to a strong random value
2. Set `DEBUG = False`
3. Restrict `ALLOWED_HOSTS` to your domain
4. Switch to PostgreSQL
5. Use environment variables for all secrets
6. Serve frontend via Nginx or a CDN
7. Use HTTPS (SSL/TLS)

---

## 🎨 UI Design

- **Theme:** Dark glassmorphism + deep purple gradient
- **Fonts:** Syne (display) + DM Sans (body)
- **Responsive:** Mobile-first, sidebar collapses on small screens
- **Animations:** Smooth transitions, toast notifications, chat bubbles

---

## 📜 License

MIT License — Free to use for academic and commercial projects.

---

**Built with ❤️ as a placement-ready SaaS demo project**

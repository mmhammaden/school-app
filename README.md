# 📚 School Exam Results System (نظام نتائج الامتحانات)

**ثانوية لبيرد** — A Django-based school grade management system with admin and teacher panels, trimester dashboards, Excel/Word exports, and full Arabic RTL support.

## 🚀 Quick Start

### 1. Clone & Virtual Environment

```bash
python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment Configuration

Copy `.env.example` to `.env` and edit:

```bash
cp .env.example .env
```

Edit `.env`:
```
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

> Generate a secret key: `python -c "import secrets; print(secrets.token_urlsafe(50))"`

### 4. Database Setup

```bash
python manage.py migrate
python manage.py createsuperuser
```

When prompted, enter:
- **Username:** `moudir` (required — this is the admin login)
- **Email:** (optional)
- **Password:** (at least 6 characters)

### 5. Seed Default Data

```bash
python manage.py shell
```

```python
from core.models import SchoolClass

default_classes = [
    # (class_name, level, class_number)
    ('1AS', 'AS', '1'), ('2AS', 'AS', '2'), ('3AS', 'AS', '3'), ('4AS', 'AS', '4'),
    ('5A', '5', 'A'), ('5C', '5', 'C'), ('5D', '5', 'D'), ('5O', '5', 'O'),
    ('6A', '6', 'A'), ('6C', '6', 'C'), ('6D', '6', 'D'), ('6O', '6', 'O'),
    ('7A', '7', 'A'), ('7C', '7', 'C'), ('7D', '7', 'D'), ('7O', '7', 'O'),
]

for name, level, num in default_classes:
    SchoolClass.objects.get_or_create(
        class_name=name,
        defaults={'level': level, 'class_number': num}
    )

print(f"✅ Created {SchoolClass.objects.count()} classes")
```

### 6. Run the Server

```bash
python manage.py runserver
```

Visit **http://localhost:8000** and log in with:
- **Username:** `moudir`
- **Password:** *(the password you set during createsuperuser)*

## 👥 User Roles

### Admin (`moudir`)
- Full CRUD for students, teachers, classes
- Grade entry & modification
- Coefficient management per class
- Trimester dashboards with ranking
- Excel and Word report generation

### Teacher
- Login via phone number + password
- Grade entry for assigned subjects/classes
- Password change

## 🧪 Teacher Registration

From the admin dashboard, go to **إدارة المدرسين** → Add teacher with name, phone, password, and assign subjects.

## 📁 Project Structure

```
school_app/
├── core/
│   ├── models.py          # Student, Teacher, Grade, ClassSubject, etc.
│   ├── views/             # admin.py, teacher.py, auth.py
│   ├── utils.py           # Grade calculations, Excel/Word exports
│   ├── config.py          # Subject definitions & default coefficients
│   ├── templatetags/      # Custom template filters (dict_get, attr)
│   ├── templates/         # HTML templates (RTL Arabic)
│   └── static/            # CSS styles
├── school_app/            # Django project settings
├── manage.py
└── requirements.txt
```

## 📊 Features

- **3 Trimesters** — With different grade calculation formulas
  - T1: Composition 1
  - T2: Composition 1 + Composition 2
  - T3: Compositions 1-3 + Interrogations 1-3 (weighted formula)
- **Excel Export** — Per-trimester with rankings, averages, headers
- **Word Reports** — Per-student report cards
- **Bulk Import** — Students from Excel (.xlsx)
- **Coefficients** — Per-class subject coefficients (configurable)
- **Student Search & Pagination**
- **RTL Arabic** — Full Arabic interface
- **Mobile-Friendly** — Large touch targets, senior-friendly

## 💾 Google Drive Backup

The app includes an automated backup script that uploads `db.sqlite3` to Google Drive.

### Setup

1. **Go to** https://console.cloud.google.com → Create a project → Enable **Google Drive API**
2. **Create credentials:** APIs & Services → Credentials → Create Credentials → OAuth 2.0 Client ID → Desktop app
3. **Download** the JSON file → rename it to `credentials.json` → place in project root
4. **Install extra dependencies** (requires internet):
   ```bash
   pip install google-auth-httplib2 google-api-python-client google-auth-oauthlib
   ```
5. **Authorize once** (opens browser — sign in with your Google account):
   ```bash
   python backup_db.py
   ```
6. **Schedule daily** with Windows Task Scheduler:
   - Program: `C:\path\to\venv\Scripts\python.exe`
   - Arguments: `backup_db.py`
   - Start in: `C:\path\to\school_app`

### What happens

- `db.sqlite3` is copied to `backups/db_YYYY-MM-DD.sqlite3` locally
- Same file is uploaded to Google Drive → `school_db_backups/` folder
- Backups older than 30 days are auto-deleted
- To restore: download from Drive, replace `db.sqlite3`, done

## 🔐 Security Notes

- `credentials.json` and `token.json` are in `.gitignore` — never commit OAuth secrets
- Change `SECRET_KEY` in production (a real key is in `.env` already)
- Set `DEBUG=False` in production
- Use `ALLOWED_HOSTS` appropriately
- Default admin username is `moudir`

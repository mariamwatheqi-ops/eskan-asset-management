# Setup Instructions — Eskan Bank IT Asset Manager

## 1. Install Requirements

```bash
pip install -r requirements.txt
```

## 2. Generate a Fernet Key

Run this once in Python to get your encryption key:

```python
from cryptography.fernet import Fernet
print(Fernet.generate_key().decode())
```

Copy the output — you will need it for your .env file.

## 3. Create Your .env File

Copy .env.example to .env and fill in your values:

```
SECRET_KEY=any-long-random-string-here
DATABASE_URL=mysql+pymysql://root:yourpassword@localhost/asset_management
FERNET_KEY=paste-your-generated-key-here
```

## 4. Set Up MySQL Database

Open MySQL and run:

```sql
CREATE DATABASE asset_management;
```

That is all — Flask creates all the tables automatically when you run the app.

## 5. Run the App

```bash
python run.py
```

Then open your browser and go to:

```
http://localhost:5000/auth/login
```

## 6. First Login

The app does not create a default admin automatically.
Run this once in a Python shell to create your first admin:

```python
from app import create_app
from app.extensions import db
from app.models.user import User

app = create_app()
with app.app_context():
    admin = User(username="admin", email="admin@eskanbank.bh", role="admin")
    admin.set_password("Admin@1234")
    db.session.add(admin)
    db.session.commit()
    print("Admin created successfully")
```

Then log in with:
- Username: admin
- Password: Admin@1234

## Full Project Structure

```
project/
├── run.py
├── config.py
├── requirements.txt
├── .env.example
├── SETUP.md
└── app/
    ├── __init__.py
    ├── extensions.py
    ├── models/
    │   ├── __init__.py
    │   ├── user.py
    │   ├── role.py
    │   ├── asset_type.py
    │   ├── asset.py
    │   ├── risk_rule.py
    │   ├── asset_risk_score.py
    │   ├── log.py
    │   └── security_alert.py
    ├── routes/
    │   ├── __init__.py
    │   ├── auth.py
    │   ├── assets.py
    │   └── main.py
    ├── forms/
    │   ├── __init__.py
    │   ├── auth.py
    │   └── asset.py
    ├── utils/
    │   ├── __init__.py
    │   ├── security.py
    │   └── encryption.py
    ├── templates/
    │   ├── base.html
    │   ├── auth/
    │   │   ├── login.html
    │   │   └── register.html
    │   ├── assets/
    │   │   ├── list.html
    │   │   ├── view.html
    │   │   └── form.html
    │   ├── dashboard/
    │   │   ├── index.html
    │   │   ├── logs.html
    │   │   └── alerts.html
    │   └── errors/
    │       └── 403.html
    └── static/
        └── css/
            └── style.css
```

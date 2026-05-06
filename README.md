# Blood Bridge — Blood Donor Matching Web Application

A full-stack web application to connect blood donors with recipients based on district, blood type, and urgency level.

## Features
- Search donors by blood type and district
- Post urgent/normal/stable blood requests
- Donor registration with verification system
- Admin dashboard to verify donors and fulfill requests
- Priority-based request display (Urgent first)
- REST API endpoint for donor data
- Mobile-responsive design

## Tech Stack
- **Backend:** Python (Flask)
- **Database:** SQLite (SQL)
- **Frontend:** HTML, CSS, JavaScript (Jinja2 templates)

## Setup & Run

### 1. Install Flask
```
pip install flask
```

### 2. Run the app
```
python app.py
```

### 3. Open in browser
```
http://localhost:5000
```

## Admin Login
- Email: admin@bloodbridge.com
- Password: admin123

## Project Structure
```
blood-bridge/
├── app.py              ← Flask backend + all routes
├── blood_bridge.db     ← SQLite database (auto-created)
├── requirements.txt
└── templates/
    ├── base.html       ← Navbar, footer, shared layout
    ├── index.html      ← Homepage with search + stats
    ├── find_donor.html ← Donor search with filters
    ├── requests.html   ← Blood request listing
    ├── register_donor.html ← Donor registration form
    ├── post_request.html   ← Post blood request form
    ├── login.html      ← Admin login
    └── admin.html      ← Admin dashboard
```

## API Endpoint
`GET /api/donors?blood_type=A+&district=Chennai`
Returns JSON list of available donors.

from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "bloodbridge_secret_2024"
DB = "blood_bridge.db"

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS donors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        blood_type TEXT NOT NULL,
        district TEXT NOT NULL,
        phone TEXT NOT NULL,
        email TEXT,
        age INTEGER,
        last_donated TEXT,
        available INTEGER DEFAULT 1,
        verified INTEGER DEFAULT 0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_name TEXT NOT NULL,
        blood_type TEXT NOT NULL,
        hospital TEXT NOT NULL,
        district TEXT NOT NULL,
        units_needed INTEGER NOT NULL,
        units_fulfilled INTEGER DEFAULT 0,
        urgency TEXT NOT NULL,
        contact_phone TEXT NOT NULL,
        status TEXT DEFAULT 'active',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT DEFAULT 'user',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')
    c.execute("SELECT COUNT(*) FROM donors")
    if c.fetchone()[0] == 0:
        donors = [
            ("Arun Kumar","A+","Chennai","9876543210","arun@email.com",28,"2024-01-15",1,1),
            ("Priya Lakshmi","A+","Chennai","9876543211","priya@email.com",24,"2023-10-20",1,1),
            ("Ravi Shankar","B+","Chennai","9876543212","ravi@email.com",32,"2024-02-01",0,1),
            ("Meena Devi","O-","Coimbatore","9876543213","meena@email.com",27,"2024-01-05",1,1),
            ("Karthik Raja","AB+","Madurai","9876543214","karthik@email.com",30,"2023-12-10",1,0),
            ("Anitha S","O+","Chennai","9876543215","anitha@email.com",25,"2024-02-20",1,1),
            ("Vijay Kumar","B-","Trichy","9876543216","vijay@email.com",35,"2024-01-25",1,1),
            ("Lakshmi R","A-","Salem","9876543217","lakshmi@email.com",22,"2024-03-01",1,1),
        ]
        c.executemany("INSERT INTO donors (name,blood_type,district,phone,email,age,last_donated,available,verified) VALUES (?,?,?,?,?,?,?,?,?)", donors)
        reqs = [
            ("Selvan M","O-","Apollo Hospital","Chennai",2,1,"urgent","9800000001"),
            ("Baby Kavya","B+","Govt General Hospital","Chennai",3,2,"normal","9800000002"),
            ("Mr. Suresh","AB+","Fortis Malar","Chennai",1,1,"stable","9800000003"),
            ("Mrs. Radha","A+","PSG Hospital","Coimbatore",2,0,"urgent","9800000004"),
        ]
        c.executemany("INSERT INTO requests (patient_name,blood_type,hospital,district,units_needed,units_fulfilled,urgency,contact_phone) VALUES (?,?,?,?,?,?,?,?)", reqs)
        c.execute("INSERT INTO users (name,email,password,role) VALUES (?,?,?,?)",("Admin","admin@bloodbridge.com","admin123","admin"))
    conn.commit()
    conn.close()

DISTRICTS = ["Chennai","Coimbatore","Madurai","Trichy","Salem","Vellore","Erode","Tirunelveli","Thoothukudi","Thanjavur"]
BLOOD_TYPES = ["A+","A-","B+","B-","O+","O-","AB+","AB-"]

@app.route("/")
def index():
    conn = get_db()
    stats = {
        "donors": conn.execute("SELECT COUNT(*) FROM donors WHERE available=1").fetchone()[0],
        "requests": conn.execute("SELECT COUNT(*) FROM requests WHERE status='active'").fetchone()[0],
        "districts": len(DISTRICTS),
        "fulfilled": conn.execute("SELECT COUNT(*) FROM requests WHERE status='fulfilled'").fetchone()[0],
    }
    recent_requests = conn.execute("SELECT * FROM requests WHERE status='active' ORDER BY CASE urgency WHEN 'urgent' THEN 1 WHEN 'normal' THEN 2 ELSE 3 END LIMIT 4").fetchall()
    conn.close()
    return render_template("index.html", stats=stats, recent_requests=recent_requests, districts=DISTRICTS, blood_types=BLOOD_TYPES)

@app.route("/find-donor")
def find_donor():
    blood_type = request.args.get("blood_type","")
    district = request.args.get("district","")
    conn = get_db()
    query = "SELECT * FROM donors WHERE available=1"
    params = []
    if blood_type:
        query += " AND blood_type=?"; params.append(blood_type)
    if district:
        query += " AND district=?"; params.append(district)
    query += " ORDER BY verified DESC"
    donors = conn.execute(query, params).fetchall()
    conn.close()
    return render_template("find_donor.html", donors=donors, blood_types=BLOOD_TYPES, districts=DISTRICTS, selected_blood=blood_type, selected_district=district)

@app.route("/requests")
def blood_requests():
    conn = get_db()
    reqs = conn.execute("SELECT * FROM requests ORDER BY CASE urgency WHEN 'urgent' THEN 1 WHEN 'normal' THEN 2 ELSE 3 END, created_at DESC").fetchall()
    conn.close()
    return render_template("requests.html", requests=reqs, blood_types=BLOOD_TYPES, districts=DISTRICTS)

@app.route("/register-donor", methods=["GET","POST"])
def register_donor():
    if request.method == "POST":
        conn = get_db()
        conn.execute("INSERT INTO donors (name,blood_type,district,phone,email,age,last_donated) VALUES (?,?,?,?,?,?,?)",(
            request.form["name"],request.form["blood_type"],request.form["district"],
            request.form["phone"],request.form.get("email",""),request.form.get("age",0),request.form.get("last_donated","")
        ))
        conn.commit(); conn.close()
        flash("Registered successfully! You will be verified shortly.","success")
        return redirect(url_for("find_donor"))
    return render_template("register_donor.html", blood_types=BLOOD_TYPES, districts=DISTRICTS)

@app.route("/post-request", methods=["GET","POST"])
def post_request():
    if request.method == "POST":
        conn = get_db()
        conn.execute("INSERT INTO requests (patient_name,blood_type,hospital,district,units_needed,urgency,contact_phone) VALUES (?,?,?,?,?,?,?)",(
            request.form["patient_name"],request.form["blood_type"],request.form["hospital"],
            request.form["district"],request.form["units_needed"],request.form["urgency"],request.form["contact_phone"]
        ))
        conn.commit(); conn.close()
        flash("Blood request posted! Donors in your area will be notified.","success")
        return redirect(url_for("blood_requests"))
    return render_template("post_request.html", blood_types=BLOOD_TYPES, districts=DISTRICTS)

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE email=? AND password=?",(request.form["email"],request.form["password"])).fetchone()
        conn.close()
        if user:
            session["user_id"] = user["id"]; session["user_name"] = user["name"]; session["user_role"] = user["role"]
            return redirect(url_for("admin") if user["role"]=="admin" else url_for("index"))
        flash("Invalid email or password.","error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/admin")
def admin():
    if session.get("user_role") != "admin":
        return redirect(url_for("login"))
    conn = get_db()
    donors = conn.execute("SELECT * FROM donors ORDER BY created_at DESC").fetchall()
    reqs = conn.execute("SELECT * FROM requests ORDER BY created_at DESC").fetchall()
    conn.close()
    return render_template("admin.html", donors=donors, requests=reqs)

@app.route("/admin/verify/<int:donor_id>")
def verify_donor(donor_id):
    if session.get("user_role") != "admin":
        return redirect(url_for("login"))
    conn = get_db()
    conn.execute("UPDATE donors SET verified=1 WHERE id=?",(donor_id,))
    conn.commit(); conn.close()
    return redirect(url_for("admin"))

@app.route("/admin/fulfill/<int:req_id>")
def fulfill_request(req_id):
    if session.get("user_role") != "admin":
        return redirect(url_for("login"))
    conn = get_db()
    conn.execute("UPDATE requests SET status='fulfilled' WHERE id=?",(req_id,))
    conn.commit(); conn.close()
    return redirect(url_for("admin"))

@app.route("/api/donors")
def api_donors():
    blood_type = request.args.get("blood_type","")
    district = request.args.get("district","")
    conn = get_db()
    query = "SELECT * FROM donors WHERE available=1"
    params = []
    if blood_type:
        query += " AND blood_type=?"; params.append(blood_type)
    if district:
        query += " AND district=?"; params.append(district)
    donors = [dict(d) for d in conn.execute(query, params).fetchall()]
    conn.close()
    return jsonify(donors)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)

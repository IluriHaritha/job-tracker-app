from flask import Flask, render_template, request, redirect, session, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "mysecretkey123"

# ---------------- INIT DB ----------------
def init_db():
    conn = sqlite3.connect('jobs.db')
    c = conn.cursor()

    # USERS
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    ''')

    # JOBS
    c.execute('''
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT,
            role TEXT,
            status TEXT DEFAULT 'Applied',
            created_at TEXT DEFAULT (datetime('now','localtime'))
        )
    ''')

    conn.commit()
    conn.close()

init_db()

# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':

        u = request.form.get('username')
        p = request.form.get('password')

        if not u or not p:
            flash("Fill all fields")
            return redirect('/register')

        u = u.strip()
        p = p.strip()

        conn = sqlite3.connect('jobs.db')
        c = conn.cursor()

        c.execute("SELECT * FROM users WHERE username=?", (u,))
        if c.fetchone():
            flash("Username already exists ❌")
            conn.close()
            return redirect('/register')

        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (u, p))
        conn.commit()
        conn.close()

        flash("Registered successfully 👍 Please login")
        return redirect('/login')

    return render_template('register.html')


# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':

        u = request.form.get('username')
        p = request.form.get('password')

        if not u or not p:
            flash("Enter credentials")
            return redirect('/login')

        u = u.strip()
        p = p.strip()

        conn = sqlite3.connect('jobs.db')
        c = conn.cursor()

        c.execute("SELECT * FROM users WHERE username=? AND password=?", (u, p))
        user = c.fetchone()

        conn.close()

        if user:
            session['user'] = u
            return redirect('/')
        else:
            flash("Invalid credentials ❌")
            return redirect('/login')

    return render_template('login.html')


# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')


# ---------------- HOME ----------------
@app.route('/')
def home():
    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect('jobs.db')
    c = conn.cursor()

    c.execute("SELECT * FROM jobs ORDER BY id DESC")
    jobs = c.fetchall()

    conn.close()

    return render_template('home.html', jobs=jobs)


# ---------------- ADD JOB ----------------
@app.route('/add', methods=['GET', 'POST'])
def add():
    if 'user' not in session:
        return redirect('/login')

    if request.method == 'POST':

        company = request.form.get('company')
        role = request.form.get('role')
        status = request.form.get('status')

        conn = sqlite3.connect('jobs.db')
        c = conn.cursor()

        c.execute(
            "INSERT INTO jobs (company, role, status) VALUES (?, ?, ?)",
            (company, role, status)
        )

        conn.commit()
        conn.close()

        return redirect('/')

    return render_template('add.html')


# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect('jobs.db')
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM jobs")
    total = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM jobs WHERE status='Applied'")
    applied = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM jobs WHERE status='Interview'")
    interview = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM jobs WHERE status='Selected'")
    selected = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM jobs WHERE status='Rejected'")
    rejected = c.fetchone()[0]

    conn.close()

    return render_template(
        'dashboard.html',
        total=total,
        applied=applied,
        interview=interview,
        selected=selected,
        rejected=rejected
    )


# ---------------- DELETE ----------------
@app.route('/delete/<int:id>')
def delete(id):
    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect('jobs.db')
    c = conn.cursor()

    c.execute("DELETE FROM jobs WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect('/')


if __name__ == "__main__":
    app.run(debug=True)
from flask import Flask, render_template, request, redirect, session, flash
import psycopg2
import psycopg2.extras

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ---------------- DB ----------------
def get_db_connection():
    return psycopg2.connect(
        host="127.0.0.1",
        port=5433,
        database="dance_workshop",
        user="postgres",
        password="Vedika@112007"
    )

# ---------------- INIT DB ----------------
def init_db():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100),
            email VARCHAR(100) UNIQUE,
            phone VARCHAR(15),
            gender VARCHAR(10),
            password VARCHAR(100),
            role VARCHAR(20) DEFAULT 'user'
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS workshops (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100),
            price INT,
            city VARCHAR(100),
            instructor VARCHAR(100),
            duration VARCHAR(50),
            description TEXT,
            studio_name VARCHAR(100),
            studio_address TEXT,
            contact VARCHAR(20),
            song_name VARCHAR(100)
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS enrollments (
            id SERIAL PRIMARY KEY,
            user_email VARCHAR(100),
            workshop_name VARCHAR(100),
            payment_status VARCHAR(20),
            transaction_id VARCHAR(100)
        );
    """)

    conn.commit()
    cur.close()
    conn.close()

init_db()

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("home.html", user=session.get("user"))

# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO users (name, email, phone, gender, password, role)
            VALUES (%s,%s,%s,%s,%s,%s)
        """, (
            request.form["name"],
            request.form["email"],
            request.form["phone"],
            request.form["gender"],
            request.form["password"],
            request.form.get("role", "user")
        ))

        conn.commit()
        cur.close()
        conn.close()

        flash("Registered successfully!", "success")
        return redirect("/login")

    return render_template("register.html")

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

        cur.execute("""
            SELECT * FROM users WHERE email=%s AND password=%s
        """, (request.form["email"], request.form["password"]))

        user = cur.fetchone()

        cur.close()
        conn.close()

        if user:
            session["user"] = user["name"]
            session["email"] = user["email"]
            session["role"] = user["role"]

            if user["role"] == "admin":
                return redirect("/admin/workshops")

            return redirect("/workshops")

        flash("Invalid login", "error")
        return redirect("/login")

    return render_template("login.html")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ---------------- WORKSHOPS ----------------
@app.route("/workshops")
def workshops():
    if "user" not in session:
        return redirect("/login")

    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

    cur.execute("SELECT * FROM workshops")
    data = cur.fetchall()

    cur.close()
    conn.close()

    return render_template("workshops.html", workshops=data)

# ---------------- WORKSHOP DETAIL ----------------
@app.route("/workshop/<int:id>")
def workshop_detail(id):
    if "user" not in session:
        return redirect("/login")

    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

    cur.execute("SELECT * FROM workshops WHERE id=%s", (id,))
    workshop = cur.fetchone()

    cur.close()
    conn.close()

    if not workshop:
        return "Not found"

    return render_template("workshop_detail.html", workshop=workshop)

# ---------------- ENROLL ----------------
@app.route("/enroll/<int:id>/<mode>")
def enroll(id, mode):
    if "user" not in session:
        return redirect("/login")

    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

    cur.execute("SELECT * FROM workshops WHERE id=%s", (id,))
    w = cur.fetchone()

    if not w:
        return "Workshop not found"

    if mode == "spot":
        cur.execute("""
            INSERT INTO enrollments(user_email, workshop_name, payment_status)
            VALUES (%s,%s,%s)
        """, (session["email"], w["name"], "Pay On Spot"))

        conn.commit()
        cur.close()
        conn.close()

        flash("Enrolled successfully!", "success")
        return redirect("/workshops")

    cur.close()
    conn.close()

    return render_template("payment.html", workshop_id=id)

# ---------------- PAYMENT ----------------
@app.route("/confirm_payment/<int:id>", methods=["POST"])
def confirm_payment(id):
    if "user" not in session:
        return redirect("/login")

    txn = request.form["txn_id"]

    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

    cur.execute("SELECT * FROM workshops WHERE id=%s", (id,))
    w = cur.fetchone()

    if not w:
        return "Workshop not found"

    cur.execute("""
        INSERT INTO enrollments(user_email, workshop_name, payment_status, transaction_id)
        VALUES (%s,%s,%s,%s)
    """, (session["email"], w["name"], "Paid", txn))

    conn.commit()
    cur.close()
    conn.close()

    return render_template("confirm.html",
                           name=session["user"],
                           email=session["email"],
                           workshop=w["name"])

# ---------------- ADMIN WORKSHOPS ----------------
@app.route("/admin/workshops")
def admin_workshops():
    if session.get("role") != "admin":
        return redirect("/login")

    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

    cur.execute("SELECT * FROM workshops")
    data = cur.fetchall()

    cur.close()
    conn.close()

    return render_template("admin_workshops.html", workshops=data)

# ---------------- ADMIN ADD WORKSHOP ----------------
@app.route("/admin/add_workshop", methods=["GET", "POST"])
def admin_add_workshop():
    if session.get("role") != "admin":
        return redirect("/login")

    if request.method == "POST":
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO workshops
            (name, price, city, instructor, duration, description,
             studio_name, studio_address, contact, song_name)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (
            request.form["name"],
            request.form["price"],
            request.form["city"],
            request.form["instructor"],
            request.form["duration"],
            request.form["description"],
            request.form["studio_name"],
            request.form["studio_address"],
            request.form["contact"],
            request.form["song_name"]
        ))

        conn.commit()
        cur.close()
        conn.close()

        flash("Workshop added!", "success")
        return redirect("/admin/workshops")

    return render_template("admin_add_workshop.html")

# ---------------- ADMIN DELETE ----------------
@app.route("/admin/delete_workshop/<int:id>")
def delete_workshop(id):
    if session.get("role") != "admin":
        return redirect("/login")

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM workshops WHERE id=%s", (id,))
    conn.commit()

    cur.close()
    conn.close()

    flash("Deleted successfully!", "success")
    return redirect("/admin/workshops")

# ---------------- ADMIN ENROLLMENTS ----------------
@app.route("/admin/enrollments")
def admin_enrollments():
    if session.get("role") != "admin":
        return redirect("/login")

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM enrollments")
    data = cur.fetchall()

    cur.close()
    conn.close()

    return render_template("enrollments.html", enrollments=data)

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
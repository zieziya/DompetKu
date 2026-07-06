from flask import Flask, render_template, request, redirect, url_for, session
from datetime import datetime
app = Flask(__name__)
app.secret_key = "demo-secret-key-fintech-testing"
users = {"budi@test.com": {"name": "Budi Santoso", "password": "Test@123", "balance": 500000}}
transactions = []
MIN_TOPUP, MAX_TOPUP = 10000, 10000000

@app.route("/")
def index(): return redirect(url_for("login"))

@app.route("/register", methods=["GET","POST"])
def register():
    error = None
    if request.method == "POST":
        name = request.form.get("name","").strip()
        email = request.form.get("email","").strip()
        password = request.form.get("password","")
        if not name or not email or not password: error = "Semua field wajib diisi"
        elif email in users: error = "Email sudah terdaftar"
        elif len(password) < 8: error = "Password minimal 8 karakter"
        else:
            users[email] = {"name": name, "password": password, "balance": 0}
            return redirect(url_for("login", registered="1"))
    return render_template("register.html", error=error)

@app.route("/login", methods=["GET","POST"])
def login():
    error = None
    registered = request.args.get("registered")
    if request.method == "POST":
        email = request.form.get("email","").strip()
        password = request.form.get("password","")
        if not email or not password: error = "Email dan password wajib diisi"
        elif email not in users or users[email]["password"] != password: error = "Email atau password salah"
        else:
            session["user"] = email
            return redirect(url_for("dashboard"))
    return render_template("login.html", error=error, registered=registered)

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))

@app.route("/dashboard")
def dashboard():
    if "user" not in session: return redirect(url_for("login"))
    return render_template("dashboard.html", user=users[session["user"]], email=session["user"])

@app.route("/topup", methods=["GET","POST"])
def topup():
    if "user" not in session: return redirect(url_for("login"))
    email = session["user"]; user = users[email]
    error = success = None
    if request.method == "POST":
        try:
            amount = int(request.form.get("amount",""))
            if amount < MIN_TOPUP: error = f"Nominal top-up minimal Rp {MIN_TOPUP:,}"
            elif amount > MAX_TOPUP: error = f"Nominal top-up maksimal Rp {MAX_TOPUP:,}"
            else:
                user["balance"] += amount
                transactions.append({"email":email,"type":"Top-Up","amount":amount,"note":"Top-up saldo","timestamp":datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
                success = f"Top-up Rp {amount:,} berhasil"
        except: error = "Nominal harus berupa angka"
    return render_template("topup.html", user=user, error=error, success=success)

@app.route("/transfer", methods=["GET","POST"])
def transfer():
    if "user" not in session: return redirect(url_for("login"))
    email = session["user"]; user = users[email]
    error = success = None
    if request.method == "POST":
        target = request.form.get("target_email","").strip()
        try:
            amount = int(request.form.get("amount",""))
            if target not in users: error = "Email tujuan tidak ditemukan"
            elif target == email: error = "Tidak dapat transfer ke akun sendiri"
            elif amount <= 0: error = "Nominal harus lebih dari 0"
            elif amount > user["balance"]: error = "Saldo tidak mencukupi"
            else:
                user["balance"] -= amount; users[target]["balance"] += amount
                ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                transactions.append({"email":email,"type":"Transfer Keluar","amount":amount,"note":f"ke {target}","timestamp":ts})
                transactions.append({"email":target,"type":"Transfer Masuk","amount":amount,"note":f"dari {email}","timestamp":ts})
                success = f"Transfer Rp {amount:,} ke {target} berhasil"
        except: error = "Nominal harus berupa angka"
    return render_template("transfer.html", user=user, error=error, success=success)

@app.route("/history")
def history():
    if "user" not in session: return redirect(url_for("login"))
    email = session["user"]
    user_tx = [t for t in reversed(transactions) if t["email"] == email]
    return render_template("history.html", user=users[email], transactions=user_tx)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050, debug=False)

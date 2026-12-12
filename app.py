
from flask import Flask, request, redirect, session, render_template_string, flash
import sqlite3
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "kunci-rahasia-sekolah"
DB = "peminjaman.db"


# ================= DATABASE =================

def koneksi():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    return db


def buat_database():
    db = koneksi()

    db.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT
    )
    """)

    db.execute("""
    CREATE TABLE IF NOT EXISTS fasilitas(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nama TEXT,
        stok INTEGER,
        keterangan TEXT
    )
    """)

    db.execute("""
    CREATE TABLE IF NOT EXISTS peminjaman(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        fasilitas_id INTEGER,
        tanggal TEXT,
        jumlah INTEGER,
        keperluan TEXT,
        status TEXT DEFAULT 'Menunggu'
    )
    """)

    for username, password, role in [
        ("admin", "admin123", "admin"),
        ("siswa", "siswa123", "siswa")
    ]:
        ada = db.execute(
            "SELECT id FROM users WHERE username=?", (username,)
        ).fetchone()

        if not ada:
            db.execute(
                "INSERT INTO users(username,password,role) VALUES(?,?,?)",
                (username, generate_password_hash(password), role)
            )

    jumlah = db.execute(
        "SELECT COUNT(*) FROM fasilitas"
    ).fetchone()[0]

    if jumlah == 0:
        db.executemany(
            "INSERT INTO fasilitas(nama,stok,keterangan) VALUES(?,?,?)",
            [
                ("Proyektor", 5, "Alat presentasi"),
                ("Laptop", 10, "Komputer sekolah"),
                ("Speaker", 4, "Perangkat suara"),
                ("Kamera", 3, "Alat dokumentasi"),
                ("Bola Basket", 8, "Alat olahraga"),
                ("Mikrofon", 6, "Alat pengeras suara")
            ]
        )

    db.commit()
    db.close()


# ================= DESAIN WEBSITE =================

TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<title>Peminjaman Fasilitas Sekolah</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
* 
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    font-family: 'Segoe UI', Arial, sans-serif;
    background: #f3f6fb;
    color: #26364a;
}

/* HEADER */
header {
    background: linear-gradient(135deg, #102e50, #2874b8);
    color: white;
    padding: 38px 20px;
    text-align: center;
}

header h1 {
    font-size: 30px;
    margin: 0 0 12px;
    letter-spacing: 1px;
}

header p {
    font-size: 16px;
    margin: 0;
    opacity: 0.9;
}

/* NAVIGASI */
nav {
    background: white;
    padding: 17px;
    text-align: center;
    box-shadow: 0 3px 12px #0000000d;
}

nav a {
    color: #245486;
    text-decoration: none;
    margin: 0 18px;
    font-weight: 600;
    transition: 0.3s;
}

nav a:hover {
    color: #1687dc;
}

/* KONTEN */
.container {
    max-width: 1150px;
    margin: 35px auto;
    padding: 18px;
}

/* KARTU */
.card {
    background: white;
    padding: 28px;
    margin-bottom: 25px;
    border-radius: 16px;
    box-shadow: 0 5px 22px #18385812;
    border: 1px solid #e9eef5;
}

h2 {
    color: #173b65;
    font-size: 25px;
    margin-top: 0;
}

h3 {
    color: #345675;
}

/* FORM */
input, select, textarea {
    width: 100%;
    padding: 14px;
    margin: 9px 0 18px;
    border: 1px solid #d5dfeb;
    border-radius: 9px;
    font-size: 15px;
    background: #fbfdff;
}

input:focus, select:focus, textarea:focus {
    outline: none;
    border-color: #2874b8;
    box-shadow: 0 0 0 3px #2874b820;
}

/* TOMBOL */
button, .btn {
    background: #2469a5;
    color: white;
    border: none;
    padding: 12px 19px;
    border-radius: 8px;
    cursor: pointer;
    text-decoration: none;
    display: inline-block;
    margin: 4px;
    font-weight: 600;
    transition: 0.3s;
}

button:hover, .btn:hover {
    background: #174b7c;
    transform: translateY(-2px);
}

.merah {
    background: #dc4c4c;
}

.merah:hover {
    background: #b92d2d;
}

.hijau {
    background: #239b68;
}

.hijau:hover {
    background: #16784e;
}

/* TABEL */
table {
    width: 100%;
    border-collapse: collapse;
    background: white;
    border-radius: 10px;
    overflow: hidden;
}

th {
    background: #e5eff9;
    color: #173b65;
    padding: 15px;
    text-align: left;
}

td {
    border-bottom: 1px solid #e8edf3;
    padding: 14px;
}

tr:hover td {
    background: #f7faff;
}

/* NOTIFIKASI */
.notif {
    padding: 15px;
    background: #ddf5e7;
    color: #17663b;
    margin-bottom: 18px;
    border-radius: 9px;
    border: 1px solid #bce8cd;
}

/* FOOTER */
footer {
    text-align: center;
    padding: 25px;
    color: #758398;
    margin-top: 35px;
}

/* TAMPILAN HP */
@media(max-width: 650px) {
    header h1 {
        font-size: 22px;
    }

    .container {
        padding: 10px;
    }

    .card {
        padding: 16px;
    }

    table {
        font-size: 12px;
        display: block;
        overflow-x: auto;
    }

    nav a {
        display: inline-block;
        margin: 8px;
    }
}

</style>
</head>
<body>

<header>
<h1>SISTEM PEMINJAMAN FASILITAS SEKOLAH</h1>
<p>Pelayanan Peminjaman Fasilitas Berbasis Web</p>
</header>

<nav>
{% if session.get('user_id') %}
<a href="/dashboard">Dashboard</a>
<a href="/logout">Logout</a>
{% endif %}
</nav>

<div class="container">

{% for pesan in get_flashed_messages() %}
<div class="notif">{{ pesan }}</div>
{% endfor %}

{{ isi|safe }}

</div>
<footer>© 2026 Sistem Peminjaman Fasilitas Sekolah</footer>
</body>
</html>
"""


def tampil(konten, **data):
    isi = render_template_string(konten, **data)
    return render_template_string(TEMPLATE, isi=isi)


# ================= KEAMANAN LOGIN =================

def harus_login(f):
    @wraps(f)
    def cek(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/login")
        return f(*args, **kwargs)
    return cek


def harus_admin(f):
    @wraps(f)
    @harus_login
    def cek(*args, **kwargs):
        if session.get("role") != "admin":
            return redirect("/dashboard")
        return f(*args, **kwargs)
    return cek


# ================= HALAMAN LOGIN =================

@app.route("/")
def index():
    return redirect("/login")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = koneksi()
        user = db.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        ).fetchone()
        db.close()

        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            return redirect("/dashboard")

        flash("Username atau password salah!")
        return redirect("/login")

    return tampil("""
    <div class="card">
    <h2>LOGIN PENGGUNA</h2>
    <form method="POST">
        <label>Username</label>
        <input name="username" required>

        <label>Password</label>
        <input type="password" name="password" required>

        <button type="submit">MASUK</button>
    </form>
    <hr>
    <p>Admin: admin / admin123</p>
    <p>Siswa: siswa / siswa123</p>
    </div>
    """)


# ================= DASHBOARD =================

@app.route("/dashboard")
@harus_login
def dashboard():
    db = koneksi()

    if session["role"] == "admin":
        total = db.execute(
            "SELECT COUNT(*) FROM fasilitas"
        ).fetchone()[0]

        menunggu = db.execute(
            "SELECT COUNT(*) FROM peminjaman WHERE status='Menunggu'"
        ).fetchone()[0]

        transaksi = db.execute(
            "SELECT COUNT(*) FROM peminjaman"
        ).fetchone()[0]

        db.close()

        return tampil("""
        <div class="card">
        <h2>DASHBOARD ADMIN</h2>
        <h3>Selamat datang, {{ nama }}</h3>
        <p>Total fasilitas: {{ total }}</p>
        <p>Pengajuan menunggu: {{ menunggu }}</p>
        <p>Total peminjaman: {{ transaksi }}</p>
        <a class="btn" href="/data">Data Peminjaman</a>
        <a class="btn" href="/fasilitas">Kelola Fasilitas</a>
        </div>
        """, nama=session["username"], total=total,
        menunggu=menunggu, transaksi=transaksi)

    fasilitas = db.execute(
        "SELECT * FROM fasilitas"
    ).fetchall()

    riwayat = db.execute("""
        SELECT p.*,f.nama
        FROM peminjaman p
        JOIN fasilitas f ON p.fasilitas_id=f.id
        WHERE p.user_id=?
        ORDER BY p.id DESC
    """, (session["user_id"],)).fetchall()

    db.close()

    return tampil("""
    <div class="card">
    <h2>DASHBOARD SISWA</h2>
    <h3>Selamat datang, {{ nama }}</h3>
    <h3>Daftar Fasilitas</h3>
    <table>
    <tr><th>Nama</th><th>Stok</th><th>Keterangan</th></tr>
    {% for f in fasilitas %}
    <tr>
    <td>{{ f.nama }}</td>
    <td>{{ f.stok }}</td>
    <td>{{ f.keterangan }}</td>
    </tr>
    {% endfor %}
    </table>
    </div>

    <div class="card">
    <h2>FORM PEMINJAMAN</h2>
    <form method="POST" action="/pinjam">
        <label>Pilih Fasilitas</label>
        <select name="fasilitas_id" required>
        {% for f in fasilitas %}
        {% if f.stok > 0 %}
        <option value="{{ f.id }}">
        {{ f.nama }} - Stok {{ f.stok }}
        </option>
        {% endif %}
        {% endfor %}
        </select>

        <label>Tanggal Peminjaman</label>
        <input type="date" name="tanggal" required>

        <label>Jumlah</label>
        <input type="number" name="jumlah" min="1" required>

        <label>Keperluan</label>
        <textarea name="keperluan" required></textarea>

        <button type="submit">AJUKAN PEMINJAMAN</button>
    </form>
    </div>

    <div class="card">
    <h2>RIWAYAT PEMINJAMAN</h2>
    <table>
    <tr>
    <th>Fasilitas</th><th>Tanggal</th>
    <th>Jumlah</th><th>Status</th>
    </tr>
    {% for r in riwayat %}
    <tr>
    <td>{{ r.nama }}</td>
    <td>{{ r.tanggal }}</td>
    <td>{{ r.jumlah }}</td>
    <td>{{ r.status }}</td>
    </tr>
    {% endfor %}
    </table>
    </div>
    """, nama=session["username"],
    fasilitas=fasilitas, riwayat=riwayat)


# ================= PEMINJAMAN SISWA =================

@app.route("/pinjam", methods=["POST"])
@harus_login
def pinjam():
    if session["role"] != "siswa":
        return redirect("/dashboard")

    fasilitas_id = request.form.get("fasilitas_id", type=int)
    jumlah = request.form.get("jumlah", type=int)
    tanggal = request.form.get("tanggal", "")
    keperluan = request.form.get("keperluan", "").strip()

    if not fasilitas_id or not jumlah or jumlah < 1 or not tanggal or not keperluan:
        flash("Lengkapi semua data peminjaman!")
        return redirect("/dashboard")

    db = koneksi()
    fasilitas = db.execute(
        "SELECT * FROM fasilitas WHERE id=?",
        (fasilitas_id,)
    ).fetchone()

    if not fasilitas or jumlah > fasilitas["stok"]:
        db.close()
        flash("Stok fasilitas tidak mencukupi!")
        return redirect("/dashboard")

    db.execute("""
        INSERT INTO peminjaman
        (user_id,fasilitas_id,tanggal,jumlah,keperluan)
        VALUES(?,?,?,?,?)
    """, (
        session["user_id"], fasilitas_id,
        tanggal, jumlah, keperluan
    ))

    db.commit()
    db.close()

    flash("Pengajuan berhasil! Menunggu persetujuan admin.")
    return redirect("/dashboard")


# ================= DATA PEMINJAMAN ADMIN =================

@app.route("/data")
@harus_admin
def data():
    db = koneksi()

    rows = db.execute("""
        SELECT p.*,u.username,f.nama
        FROM peminjaman p
        JOIN users u ON p.user_id=u.id
        JOIN fasilitas f ON p.fasilitas_id=f.id
        ORDER BY p.id DESC
    """).fetchall()

    db.close()

    return tampil("""
    <div class="card">
    <h2>DATA PEMINJAMAN SISWA</h2>
    <table>
    <tr>
    <th>Siswa</th><th>Fasilitas</th><th>Tanggal</th>
    <th>Jumlah</th><th>Keperluan</th>
    <th>Status</th><th>Aksi</th>
    </tr>
    {% for r in rows %}
    <tr>
    <td>{{ r.username }}</td>
    <td>{{ r.nama }}</td>
    <td>{{ r.tanggal }}</td>
    <td>{{ r.jumlah }}</td>
    <td>{{ r.keperluan }}</td>
    <td>{{ r.status }}</td>
    <td>
    {% if r.status == 'Menunggu' %}
    <form method="POST" action="/proses/{{ r.id }}">
    <button name="aksi" value="Terima">Terima</button>
    <button class="merah" name="aksi" value="Tolak">Tolak</button>
    </form>
    {% elif r.status == 'Disetujui' %}
    <form method="POST" action="/proses/{{ r.id }}">
    <button class="hijau" name="aksi" value="Kembali">
    Kembalikan
    </button>
    </form>
    {% endif %}
    </td>
    </tr>
    {% endfor %}
    </table>
    </div>
    """, rows=rows)


# ================= PERSETUJUAN ADMIN =================

@app.route("/proses/<int:id>", methods=["POST"])
@harus_admin
def proses(id):
    aksi = request.form.get("aksi")
    db = koneksi()
    db.execute("BEGIN IMMEDIATE")

    p = db.execute(
        "SELECT * FROM peminjaman WHERE id=?", (id,)
    ).fetchone()

    if not p:
        db.rollback()
        db.close()
        return redirect("/data")

    if aksi == "Terima" and p["status"] == "Menunggu":
        f = db.execute(
            "SELECT stok FROM fasilitas WHERE id=?",
            (p["fasilitas_id"],)
        ).fetchone()

        if f and f["stok"] >= p["jumlah"]:
            db.execute(
                "UPDATE fasilitas SET stok=stok-? WHERE id=?",
                (p["jumlah"], p["fasilitas_id"])
            )
            db.execute(
                "UPDATE peminjaman SET status='Disetujui' WHERE id=?",
                (id,)
            )
        else:
            db.rollback()
            db.close()
            flash("Stok tidak mencukupi!")
            return redirect("/data")

    elif aksi == "Tolak" and p["status"] == "Menunggu":
        db.execute(
            "UPDATE peminjaman SET status='Ditolak' WHERE id=?",
            (id,)
        )

    elif aksi == "Kembali" and p["status"] == "Disetujui":
        db.execute(
            "UPDATE fasilitas SET stok=stok+? WHERE id=?",
            (p["jumlah"], p["fasilitas_id"])
        )
        db.execute(
            "UPDATE peminjaman SET status='Dikembalikan' WHERE id=?",
            (id,)
        )

    db.commit()
    db.close()

    flash("Data peminjaman berhasil diperbarui!")
    return redirect("/data")


# ================= KELOLA FASILITAS =================

@app.route("/fasilitas", methods=["GET", "POST"])
@harus_admin
def fasilitas():
    db = koneksi()

    if request.method == "POST":
        nama = request.form.get("nama", "").strip()
        stok = request.form.get("stok", type=int)
        keterangan = request.form.get("keterangan", "").strip()

        if nama and stok is not None and stok >= 0 and keterangan:
            db.execute("""
                INSERT INTO fasilitas(nama,stok,keterangan)
                VALUES(?,?,?)
            """, (nama, stok, keterangan))
            db.commit()
            flash("Fasilitas berhasil ditambahkan!")
        else:
            flash("Data fasilitas belum benar!")

        db.close()
        return redirect("/fasilitas")

    rows = db.execute(
        "SELECT * FROM fasilitas ORDER BY id DESC"
    ).fetchall()

    db.close()

    return tampil("""
    <div class="card">
    <h2>TAMBAH FASILITAS</h2>
    <form method="POST">
        <label>Nama Fasilitas</label>
        <input name="nama" required>

        <label>Jumlah Stok</label>
        <input type="number" name="stok" min="0" required>

        <label>Keterangan</label>
        <input name="keterangan" required>

        <button type="submit">SIMPAN FASILITAS</button>
    </form>
    </div>

    <div class="card">
    <h2>DAFTAR FASILITAS</h2>
    <table>
    <tr><th>Nama</th><th>Stok</th><th>Keterangan</th></tr>
    {% for f in rows %}
    <tr>
    <td>{{ f.nama }}</td>
    <td>{{ f.stok }}</td>
    <td>{{ f.keterangan }}</td>
    </tr>
    {% endfor %}
    </table>
    </div>
    """, rows=rows)


# ================= LOGOUT =================

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# ================= JALANKAN APLIKASI =================

if __name__ == "__main__":
    buat_database()
    app.run(debug=True)

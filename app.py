import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'kunci_rahasia_kelompok_web' 
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///scentvault.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

UPLOAD_FOLDER = os.path.join('static', 'uploads')
PRODUK_FOLDER = os.path.join('static', 'produk')
PROFIL_FOLDER = os.path.join('static', 'profil') # Folder Baru untuk Foto Profil

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['PRODUK_FOLDER'] = PRODUK_FOLDER
app.config['PROFIL_FOLDER'] = PROFIL_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PRODUK_FOLDER, exist_ok=True)
os.makedirs(PROFIL_FOLDER, exist_ok=True)

db = SQLAlchemy(app)

# --- SKEMA DATABASE (DIPERBARUI) ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='user') 
    foto = db.Column(db.String(255), default='default_user.png') # Kolom Foto Profil
    alamat = db.Column(db.Text, nullable=True) # Kolom Alamat Utama

class Parfum(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(100), nullable=False)
    brand = db.Column(db.String(50), nullable=False)
    harga = db.Column(db.Integer, nullable=False)
    stok = db.Column(db.Integer, nullable=False, default=0)
    gambar = db.Column(db.String(255), nullable=True, default='default.jpg')

class Transaksi(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    parfum_id = db.Column(db.Integer, db.ForeignKey('parfum.id'))
    jumlah = db.Column(db.Integer, default=1)
    ongkir = db.Column(db.Integer, default=0) # Kolom Ongkir
    alamat_pengiriman = db.Column(db.Text, nullable=True) # Kolom Alamat Tujuan
    total_harga = db.Column(db.Integer, nullable=False)
    bukti_pembayaran = db.Column(db.String(255), nullable=True) 
    status = db.Column(db.String(20), default='Pending') 
    
    parfum = db.relationship('Parfum', backref='transaksis')
    user = db.relationship('User', backref='transaksis')

with app.app_context():
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', password=generate_password_hash('admin123'), role='admin')
        tester = User(username='dimas', password=generate_password_hash('user123'), role='user')
        db.session.add_all([admin, tester])
        db.session.commit()

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and check_password_hash(user.password, request.form['password']):
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role
            return redirect(url_for('index'))
        flash('Username atau password salah!', 'danger')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if User.query.filter_by(username=username).first():
            flash('Username sudah terpakai!', 'warning')
            return redirect(url_for('register'))
        
        akun_baru = User(username=username, password=generate_password_hash(password), role='user')
        db.session.add(akun_baru)
        db.session.commit()
        flash('Akun berhasil dibuat! Silakan login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/')
def index():
    if 'user_id' not in session: return redirect(url_for('login'))
    parfum_list = Parfum.query.all()
    user_aktif = User.query.get(session['user_id'])
    return render_template('index.html', parfum_list=parfum_list, role=session.get('role'), user=user_aktif)

@app.route('/admin')
def admin():
    if session.get('role') != 'admin': return redirect(url_for('index'))
    parfum_list = Parfum.query.all()
    semua_transaksi = Transaksi.query.all()
    return render_template('admin.html', parfum_list=parfum_list, transaksi_list=semua_transaksi)

@app.route('/profil', methods=['GET', 'POST'])
def profil():
    if 'user_id' not in session: return redirect(url_for('login'))
    user_aktif = User.query.get(session['user_id'])
    
    if request.method == 'POST':
        username_baru = request.form['username']
        password_baru = request.form['password']
        alamat_baru = request.form['alamat']
        foto_baru = request.files.get('foto_profil')
        
        if username_baru != user_aktif.username and User.query.filter_by(username=username_baru).first():
            flash('Username sudah terpakai oleh orang lain!', 'danger')
            return redirect(url_for('profil'))
            
        user_aktif.username = username_baru
        user_aktif.alamat = alamat_baru
        
        if password_baru.strip() != "":
            user_aktif.password = generate_password_hash(password_baru)
            
        if foto_baru and foto_baru.filename != '':
            filename = secure_filename(f"user_{user_aktif.id}_{foto_baru.filename}")
            foto_baru.save(os.path.join(app.config['PROFIL_FOLDER'], filename))
            user_aktif.foto = filename
            
        db.session.commit()
        session['username'] = user_aktif.username
        flash('Profil berhasil diperbarui!', 'success')
        return redirect(url_for('profil'))
        
    riwayat = Transaksi.query.filter_by(user_id=session['user_id']).all()
    return render_template('profil.html', user=user_aktif, transaksi_list=riwayat, role=session.get('role'))

@app.route('/add', methods=['GET', 'POST'])
def add():
    if session.get('role') != 'admin': return redirect(url_for('index'))
    if request.method == 'POST':
        foto = request.files.get('gambar')
        filename = 'default.jpg'
        if foto and foto.filename != '':
            filename = secure_filename(foto.filename)
            foto.save(os.path.join(app.config['PRODUK_FOLDER'], filename))
            
        baru = Parfum(nama=request.form['nama'], brand=request.form['brand'], harga=request.form['harga'], stok=request.form['stok'], gambar=filename)
        db.session.add(baru)
        db.session.commit()
        return redirect(url_for('admin'))
    return render_template('add.html')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    if session.get('role') != 'admin': return redirect(url_for('index'))
    parfum = Parfum.query.get_or_404(id)
    if request.method == 'POST':
        parfum.nama = request.form['nama']
        parfum.brand = request.form['brand']
        parfum.harga = request.form['harga']
        parfum.stok = request.form['stok'] 
        
        foto = request.files.get('gambar')
        if foto and foto.filename != '':
            filename = secure_filename(foto.filename)
            foto.save(os.path.join(app.config['PRODUK_FOLDER'], filename))
            parfum.gambar = filename
        db.session.commit()
        return redirect(url_for('admin'))
    return render_template('edit.html', parfum=parfum)

@app.route('/delete/<int:id>')
def delete(id):
    if session.get('role') != 'admin': return redirect(url_for('index'))
    db.session.delete(Parfum.query.get_or_404(id))
    db.session.commit()
    return redirect(url_for('admin'))

@app.route('/beli/<int:parfum_id>', methods=['GET', 'POST'])
def beli(parfum_id):
    if session.get('role') != 'user': return redirect(url_for('index'))
    parfum = Parfum.query.get_or_404(parfum_id)
    user_aktif = User.query.get(session['user_id'])
    
    if request.method == 'POST':
        jumlah = int(request.form['jumlah'])
        ongkir = int(request.form['ongkir'])
        alamat_pengiriman = request.form['alamat']
        
        if jumlah > parfum.stok:
            flash(f'Gagal! Stok tersisa {parfum.stok}.', 'danger')
            return redirect(url_for('beli', parfum_id=parfum.id))

        foto = request.files['bukti_transfer']
        if foto and foto.filename != '':
            filename = secure_filename(f"bukti_{session['user_id']}_{foto.filename}")
            foto.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            
            total_semua = (jumlah * parfum.harga) + ongkir
            trx = Transaksi(user_id=session['user_id'], parfum_id=parfum.id, jumlah=jumlah, ongkir=ongkir, alamat_pengiriman=alamat_pengiriman, total_harga=total_semua, bukti_pembayaran=filename)
            db.session.add(trx)
            parfum.stok -= jumlah
            
            # Otomatis simpan alamat ke profil jika user belum punya
            if not user_aktif.alamat:
                user_aktif.alamat = alamat_pengiriman
                
            db.session.commit()
            flash('Pembelian berhasil! Pantau status pesanan di Profil.', 'success')
            return redirect(url_for('index'))
    return render_template('beli.html', parfum=parfum, user=user_aktif)

@app.route('/konfirmasi/<int:transaksi_id>/<status>')
def konfirmasi(transaksi_id, status):
    if session.get('role') != 'admin': return redirect(url_for('index'))
    transaksi = Transaksi.query.get_or_404(transaksi_id)
    
    if status == 'tolak' and transaksi.status != 'Ditolak':
        transaksi.parfum.stok += transaksi.jumlah
        transaksi.status = 'Ditolak'
    elif status == 'ok':
        transaksi.status = 'Disetujui'
        
    db.session.commit()
    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(debug=True)
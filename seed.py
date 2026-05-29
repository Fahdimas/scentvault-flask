from app import app, db, Parfum

data_koleksi = [
    {"nama": "Coconut Dreams", "brand": "Mykonos", "harga": 185000, "stok": 15, "gambar": "mykonos_coconut.jpg"},
    {"nama": "Satin Blanc", "brand": "Mykonos", "harga": 295000, "stok": 8, "gambar": "mykonos_satin.jpg"},
    {"nama": "Vanilla Drops", "brand": "Mykonos", "harga": 175000, "stok": 20, "gambar": "mykonos_vanila.jpg"},
    {"nama": "Orchid", "brand": "Zara", "harga": 350000, "stok": 5, "gambar": "zara_orchid.jpg"},
    {"nama": "Applejuice", "brand": "Zara", "harga": 299000, "stok": 12, "gambar": "zara_apple.jpg"},
    {"nama": "Pear & Sweet Vanilla", "brand": "H&M", "harga": 150000, "stok": 25, "gambar": "hm_pear.jpg"},
    {"nama": "Libre Eau de Parfum", "brand": "YSL", "harga": 2850000, "stok": 3, "gambar": "ysl_Libre.jpg"},
    {"nama": "Black Opium", "brand": "YSL", "harga": 2750000, "stok": 2, "gambar": "ysl_black.jpg"},
    {"nama": "Bombshell", "brand": "Victoria's Secret", "harga": 1250000, "stok": 10, "gambar": "vs_bomb.avif"},
    {"nama": "Bare Vanilla Body Mist", "brand": "Victoria's Secret", "harga": 350000, "stok": 0, "gambar": "vs_bare.jpg"}
]

with app.app_context():
    for item in data_koleksi:
        if not Parfum.query.filter_by(nama=item['nama']).first():
            baru = Parfum(nama=item['nama'], brand=item['brand'], harga=item['harga'], stok=item['stok'], gambar=item['gambar'])
            db.session.add(baru)
    db.session.commit()
    print("Berhasil! Data parfum beserta gambar dan stoknya telah ditambahkan.")
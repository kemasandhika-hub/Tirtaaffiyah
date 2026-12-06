import sqlite3

conn = sqlite3.connect("tirta_affiyah.db")

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS produk (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama_produk TEXT,
    harga_beli REAL,
    harga_jual REAL
)
""")

conn.commit()

conn.close()

print("Database berhasil dibuat")
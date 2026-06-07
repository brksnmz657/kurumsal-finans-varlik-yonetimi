import sqlite3

def veritabanini_kur():
    conn = sqlite3.connect("finans.db")
    cursor = conn.cursor()
    
    # 1. Varlıklar Tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS varliklar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            varlik_adi TEXT NOT NULL,
            miktar REAL NOT NULL,
            tur TEXT NOT NULL
        )
    """)
    
    # 2. İşlemler Tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS islemler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tip TEXT NOT NULL,
            kategori TEXT NOT NULL,
            tutar REAL NOT NULL,
            para_birimi TEXT NOT NULL,
            tarih TEXT NOT NULL
        )
    """)
    
    # 🌟 PROFESYONEL BAŞLANGIÇ VERİLERİ 🌟
    # Eğer tablo boşsa, kurumsal bir şirkete yakışacak mantıklı varlıklar ekliyoruz
    cursor.execute("SELECT COUNT(*) FROM varliklar")
    if cursor.fetchone()[0] == 0:
        # 1. Ana Kasa (TL)
        cursor.execute("INSERT INTO varliklar (varlik_adi, miktar, tur) VALUES ('Merkez Kasa (TL)', 120000.0, 'TRY')")
        # 2. Dolar Hesabı (Miktar olarak az yazıyoruz ki canlı kurla çarpılınca grafikte güzel dursun)
        cursor.execute("INSERT INTO varliklar (varlik_adi, miktar, tur) VALUES ('Vakıfbank Ticari (USD)', 4500.0, 'USD')")
        # 3. Euro Hesabı
        cursor.execute("INSERT INTO varliklar (varlik_adi, miktar, tur) VALUES ('Garanti Döviz (EUR)', 3500.0, 'EUR')")
    
    conn.commit()
    conn.close()
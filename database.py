import sqlite3

def veritabanini_kur():
    conn = sqlite3.connect("finans.db")
    cursor = conn.cursor()
    
    # 1. Varlıklar Tablosu
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS varliklar (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        varlik_adi TEXT NOT NULL,  
        tur TEXT NOT NULL,         
        miktar REAL NOT NULL
    )
    """)
    
    # 2. İşlemler (Gelir/Gider) Tablosu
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
    
    # Örnek başlangıç verileri ekleyelim (Eğer tablo boşsa)
    cursor.execute("SELECT COUNT(*) FROM varliklar")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO varliklar (varlik_adi, tur, miktar) VALUES ('Ana Kasa TL', 'TRY', 150000)")
        cursor.execute("INSERT INTO varliklar (varlik_adi, tur, miktar) VALUES ('Dolar Hesabı', 'USD', 5000)")
        cursor.execute("INSERT INTO varliklar (varlik_adi, tur, miktar) VALUES ('Euro Hesabı', 'EUR', 3000)")
        conn.commit()
        print("Örnek varlık verileri yüklendi!")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    veritabanini_kur()
    print("Veritabanı başarıyla kuruldu!")
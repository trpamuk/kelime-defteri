# db.py  ->  Hafta 9 (SQLite) + Hafta 3 (list / dict) + Hafta 5 (hata yönetimi)
import sqlite3
import os

DB_YOLU = "data/kelimeler.db"


def baglan():
    """Veritabanına bağlan. Klasör yoksa oluşturur. (Hafta 9)"""
    os.makedirs("data", exist_ok=True)
    # timeout=10: başka bir işlem yazıyorsa 10 saniye bekleyip tekrar dener
    conn = sqlite3.connect(DB_YOLU, timeout=10)
    conn.row_factory = sqlite3.Row   # satırlara kolon adıyla erişmek için
    return conn


def tablo_olustur():
    """Tablo yoksa oluştur. CREATE TABLE (Hafta 9)"""
    conn = baglan()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS kelimeler (
                id      INTEGER PRIMARY KEY AUTOINCREMENT,
                kelime  TEXT NOT NULL UNIQUE,
                anlam   TEXT NOT NULL,
                seviye  TEXT NOT NULL,
                puan    INTEGER NOT NULL DEFAULT 0,
                ornek   TEXT DEFAULT ''
            )
        """)
        conn.commit()
    finally:
        conn.close()   # Hafta 5: hata olsa da bağlantı kapanır


def kelime_ekle(kelime, anlam, seviye, ornek="") -> int:
    """Yeni kelime ekle. Eklenirse id, kelime zaten varsa -1 döner. INSERT (Hafta 9)"""
    conn = baglan()
    try:
        imlec = conn.execute(
            "INSERT INTO kelimeler (kelime, anlam, seviye, ornek) VALUES (?, ?, ?, ?)",
            (kelime, anlam, seviye, ornek))
        conn.commit()
        return imlec.lastrowid
    except sqlite3.IntegrityError:
        # UNIQUE kuralı çiğnendi -> kelime zaten kayıtlı (Hafta 5: try-except)
        conn.rollback()
        return -1
    finally:
        conn.close()


def kelimeleri_getir(harf=None, seviye=None) -> list:
    """Listele. İsteğe bağlı filtre. SELECT (Hafta 9) + list (Hafta 3)"""
    sql = "SELECT * FROM kelimeler"
    kosullar = []     # Hafta 3: list
    degerler = []

    if harf:
        kosullar.append("LOWER(kelime) LIKE ?")
        degerler.append(harf.lower() + "%")
    if seviye:
        kosullar.append("seviye = ?")
        degerler.append(seviye)

    if kosullar:      # Hafta 2: koşul
        sql += " WHERE " + " AND ".join(kosullar)

    sql += " ORDER BY kelime ASC"

    conn = baglan()
    try:
        satirlar = conn.execute(sql, degerler).fetchall()
    finally:
        conn.close()
    # sqlite3.Row -> normal dict (HTML'de kullanmak kolay olsun)
    return [dict(s) for s in satirlar]


def kelime_getir(kelime_id: int):
    """Tek kayıt getir. Yoksa None. SELECT ... WHERE id = ? (Hafta 9)"""
    conn = baglan()
    try:
        satir = conn.execute("SELECT * FROM kelimeler WHERE id = ?", (kelime_id,)).fetchone()
    finally:
        conn.close()
    if satir is None:
        return None
    return dict(satir)


def kelime_sil(kelime_id: int) -> bool:
    """Kaydı sil. Silindiyse True. DELETE (Hafta 9)"""
    conn = baglan()
    try:
        imlec = conn.execute("DELETE FROM kelimeler WHERE id = ?", (kelime_id,))
        conn.commit()
        return imlec.rowcount > 0
    finally:
        conn.close()


def puan_ekle(kelime_id: int, kadar: int = 1) -> bool:
    """Puanı artır. Güncellendiyse True. UPDATE (Hafta 9)"""
    conn = baglan()
    try:
        imlec = conn.execute(
            "UPDATE kelimeler SET puan = puan + ? WHERE id = ?", (kadar, kelime_id))
        conn.commit()
        return imlec.rowcount > 0
    finally:
        conn.close()


def seviye_dagilimi() -> dict:
    """Seviye başına kelime sayısı. GROUP BY + dict (Hafta 3 + Hafta 9)"""
    conn = baglan()
    try:
        satirlar = conn.execute(
            "SELECT seviye, COUNT(*) AS adet FROM kelimeler GROUP BY seviye ORDER BY seviye"
        ).fetchall()
    finally:
        conn.close()

    sonuc = {}                      # Hafta 3: dict
    for satir in satirlar:          # Hafta 2: döngü
        sonuc[satir["seviye"]] = satir["adet"]
    return sonuc


def toplam_kelime() -> int:
    conn = baglan()
    try:
        satir = conn.execute("SELECT COUNT(*) AS adet FROM kelimeler").fetchone()
    finally:
        conn.close()
    return satir["adet"]


if __name__ == "__main__":
    # Hafta 9 denemesi: tabloyu kur ve içini göster
    tablo_olustur()
    print("Toplam kelime:", toplam_kelime())
    print("Dağılım:", seviye_dagilimi())

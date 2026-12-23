# db.py  ->  Hafta 9 (SQLite) + Hafta 3 (list / set / dict) + Hafta 5 (hata yönetimi)
import os
import sqlite3

DB_YOLU = "data/kelimeler.db"

# Hafta 3: sıralama seçenekleri için güvenli beyaz liste (SQL injection önlemi)
SIRALAMA_SECENEKLERI = {
    "yeni": "id DESC",
    "alfabetik": "kelime ASC",
    "puan_az": "puan ASC, kelime ASC",
    "puan_cok": "puan DESC, kelime ASC",
}


def baglan() -> sqlite3.Connection:
    """Veritabanına bağlan. Klasör yoksa oluşturur. (Hafta 9)"""
    os.makedirs(os.path.dirname(DB_YOLU) or ".", exist_ok=True)
    # timeout=10: başka bir işlem yazıyorsa 10 saniye bekleyip tekrar dener
    conn = sqlite3.connect(DB_YOLU, timeout=10)
    conn.row_factory = sqlite3.Row  # satırlara kolon adıyla erişmek için
    return conn


def tablo_olustur() -> None:
    """Tablo yoksa oluştur, eski şema varsa eksik kolonları güvenle ekle. (Hafta 9)"""
    conn = baglan()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS kelimeler (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                kelime          TEXT NOT NULL UNIQUE,
                anlam           TEXT NOT NULL,
                seviye          TEXT NOT NULL,
                puan            INTEGER NOT NULL DEFAULT 0,
                ornek           TEXT DEFAULT '',
                tur             TEXT DEFAULT '',
                telaffuz        TEXT DEFAULT '',
                eklenme_tarihi  TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Eski sürüm DB varsa eksik kolonları kontrol edip ekle (hafif migration)
        mevcut_kolonlar = {
            satir["name"] for satir in conn.execute("PRAGMA table_info(kelimeler)").fetchall()
        }
        ek_kolonlar = {
            "tur": "TEXT DEFAULT ''",
            "telaffuz": "TEXT DEFAULT ''",
            "eklenme_tarihi": "TEXT DEFAULT CURRENT_TIMESTAMP",
        }
        for kolon, tanim in ek_kolonlar.items():
            if kolon not in mevcut_kolonlar:
                conn.execute(f"ALTER TABLE kelimeler ADD COLUMN {kolon} {tanim}")

        conn.commit()
    finally:
        conn.close()  # Hafta 5: hata olsa da bağlantı kapanır


def kelime_ekle(
    kelime: str,
    anlam: str,
    seviye: str,
    ornek: str = "",
    tur: str = "",
    telaffuz: str = "",
    puan: int = 0,
) -> int:
    """Yeni kelime ekle. Eklenirse id, kelime zaten varsa -1 döner. INSERT (Hafta 9)"""
    conn = baglan()
    try:
        imlec = conn.execute(
            """
            INSERT INTO kelimeler (kelime, anlam, seviye, puan, ornek, tur, telaffuz)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (kelime, anlam, seviye, max(0, int(puan)), ornek, tur, telaffuz),
        )
        conn.commit()
        return imlec.lastrowid
    except sqlite3.IntegrityError:
        # UNIQUE kuralı çiğnendi -> kelime zaten kayıtlı (Hafta 5: try-except)
        conn.rollback()
        return -1
    finally:
        conn.close()


def kelime_guncelle(
    kelime_id: int,
    kelime: str,
    anlam: str,
    seviye: str,
    ornek: str = "",
    tur: str = "",
    telaffuz: str = "",
) -> str:
    """Mevcut kelimeyi günceller. 'ok' / 'yok' / 'tekrar' döner. UPDATE (Hafta 9)"""
    conn = baglan()
    try:
        imlec = conn.execute(
            """
            UPDATE kelimeler
            SET kelime = ?, anlam = ?, seviye = ?, ornek = ?, tur = ?, telaffuz = ?
            WHERE id = ?
            """,
            (kelime, anlam, seviye, ornek, tur, telaffuz, kelime_id),
        )
        conn.commit()
        return "ok" if imlec.rowcount > 0 else "yok"
    except sqlite3.IntegrityError:
        conn.rollback()
        return "tekrar"
    finally:
        conn.close()


def kelimeleri_getir(
    harf: str | None = None,
    seviye: str | None = None,
    arama: str | None = None,
    sirala: str = "yeni",
) -> list[dict]:
    """Listele. İsteğe bağlı harf, seviye, serbest arama ve sıralama. SELECT (Hafta 9)"""
    sql = "SELECT * FROM kelimeler"
    kosullar = []  # Hafta 3: list
    degerler = []

    if harf:
        kosullar.append("LOWER(kelime) LIKE ?")
        degerler.append(harf.strip().lower()[:1] + "%")
    if seviye:
        kosullar.append("seviye = ?")
        degerler.append(seviye.strip().upper())
    if arama:
        temiz_arama = arama.strip().replace("İ", "i").lower().replace("\u0307", "")
        kalip = f"%{temiz_arama}%"
        kosullar.append(
            "(LOWER(kelime) LIKE ? OR LOWER(anlam) LIKE ? OR LOWER(ornek) LIKE ?)"
        )
        degerler.extend([kalip, kalip, kalip])

    if kosullar:  # Hafta 2: koşul
        sql += " WHERE " + " AND ".join(kosullar)

    order_by = SIRALAMA_SECENEKLERI.get(sirala, SIRALAMA_SECENEKLERI["yeni"])
    sql += f" ORDER BY {order_by}"

    conn = baglan()
    try:
        satirlar = conn.execute(sql, degerler).fetchall()
    finally:
        conn.close()
    return [dict(s) for s in satirlar]


def kelime_getir(kelime_id: int) -> dict | None:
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


def puan_ekle(kelime_id: int, kadar: int = 1) -> dict | None:
    """Puanı günceller (0 altına indirmez) ve güncel kaydı döner. UPDATE (Hafta 9)"""
    conn = baglan()
    try:
        imlec = conn.execute(
            "UPDATE kelimeler SET puan = MAX(0, puan + ?) WHERE id = ?",
            (int(kadar), kelime_id),
        )
        conn.commit()
        if imlec.rowcount == 0:
            return None
        satir = conn.execute("SELECT * FROM kelimeler WHERE id = ?", (kelime_id,)).fetchone()
        return dict(satir) if satir else None
    finally:
        conn.close()


def mevcut_harfler() -> list[str]:
    """Kayıtlı kelimelerin benzersiz baş harfleri (Hafta 3: set + sorted)."""
    conn = baglan()
    try:
        satirlar = conn.execute("SELECT kelime FROM kelimeler").fetchall()
    finally:
        conn.close()

    harfler = {s["kelime"][0].upper() for s in satirlar if s["kelime"]}
    return sorted(harfler)


def seviye_dagilimi() -> dict:
    """Seviye başına kelime sayısı. GROUP BY + dict (Hafta 3 + Hafta 9)"""
    conn = baglan()
    try:
        satirlar = conn.execute(
            "SELECT seviye, COUNT(*) AS adet FROM kelimeler GROUP BY seviye ORDER BY seviye"
        ).fetchall()
    finally:
        conn.close()

    sonuc = {}  # Hafta 3: dict
    for satir in satirlar:  # Hafta 2: döngü
        sonuc[satir["seviye"]] = satir["adet"]
    return sonuc


def toplam_kelime() -> int:
    conn = baglan()
    try:
        satir = conn.execute("SELECT COUNT(*) AS adet FROM kelimeler").fetchone()
    finally:
        conn.close()
    return satir["adet"]


def istatistikler(ogrenme_esigi: int = 3) -> dict:
    """Panel için özet KPI ve filtre istatistikleri."""
    conn = baglan()
    try:
        satir = conn.execute(
            """
            SELECT
                COUNT(*) AS toplam,
                COALESCE(SUM(CASE WHEN puan >= ? THEN 1 ELSE 0 END), 0) AS ogrenilen,
                COALESCE(SUM(CASE WHEN puan >= 1 AND puan < ? THEN 1 ELSE 0 END), 0) AS calisiliyor,
                COALESCE(SUM(CASE WHEN puan = 0 THEN 1 ELSE 0 END), 0) AS yeni,
                COALESCE(SUM(puan), 0) AS toplam_puan,
                COALESCE(AVG(puan), 0) AS ortalama_puan
            FROM kelimeler
            """,
            (ogrenme_esigi, ogrenme_esigi),
        ).fetchone()
    finally:
        conn.close()

    toplam = satir["toplam"]
    ogrenilen = satir["ogrenilen"]
    ogrenme_yuzdesi = round((ogrenilen / toplam) * 100) if toplam > 0 else 0

    return {
        "toplam": toplam,
        "ogrenilen": ogrenilen,
        "calisiliyor": satir["calisiliyor"],
        "yeni": satir["yeni"],
        "toplam_puan": satir["toplam_puan"],
        "ortalama_puan": round(float(satir["ortalama_puan"]), 1),
        "ogrenme_yuzdesi": ogrenme_yuzdesi,
        "dagilim": seviye_dagilimi(),
        "harfler": mevcut_harfler(),
    }


if __name__ == "__main__":
    tablo_olustur()
    print("İstatistikler:", istatistikler())

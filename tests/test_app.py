# tests/test_app.py  ->  SQLite + FastAPI uç fonksiyonlarının entegrasyon testleri
# Çalıştırma:  python -m unittest discover -s tests -v
import os
import sys
import tempfile
import unittest

from fastapi import HTTPException

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import db    # noqa: E402
import main  # noqa: E402


class TestVeritabaniVeApi(unittest.TestCase):
    """Gerçek data/kelimeler.db'ye dokunmadan geçici SQLite üzerinde CRUD ve API testleri."""

    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.eski_db_yolu = db.DB_YOLU
        db.DB_YOLU = os.path.join(self.tmp_dir.name, "test_kelimeler.db")
        db.tablo_olustur()

    def tearDown(self):
        db.DB_YOLU = self.eski_db_yolu
        self.tmp_dir.cleanup()

    def test_ekle_guncelle_sil_ve_tekrar(self):
        yeni = main.api_kelime_ekle(
            main.KelimeGirdi(
                kelime="  Lucid ",
                anlam="açık, anlaşılır",
                seviye="c1",
                ornek="She gave a lucid explanation.",
                tur="adjective",
                telaffuz="/ˈluːsɪd/",
            )
        )
        self.assertEqual(yeni["kelime"], "lucid")
        self.assertEqual(yeni["seviye"], "C1")
        self.assertEqual(yeni["durum"], "Yeni")

        # Aynı kelime 409 Conflict
        with self.assertRaises(HTTPException) as ctx:
            main.api_kelime_ekle(
                main.KelimeGirdi(kelime="lucid", anlam="berrak", seviye="C1")
            )
        self.assertEqual(ctx.exception.status_code, 409)

        # Güncelleme 200
        guncel = main.api_kelime_guncelle(
            yeni["id"],
            main.KelimeGirdi(
                kelime="lucid",
                anlam="berrak, anlaşılır",
                seviye="B2",
                tur="adjective",
            ),
        )
        self.assertEqual(guncel["anlam"], "berrak, anlaşılır")
        self.assertEqual(guncel["seviye"], "B2")

        # Silme 204 (None) ve tekrar silmede 404
        self.assertIsNone(main.api_kelime_sil(yeni["id"]))
        with self.assertRaises(HTTPException) as ctx:
            main.api_kelime_sil(yeni["id"])
        self.assertEqual(ctx.exception.status_code, 404)

    def test_gecersiz_girdiler_422(self):
        with self.assertRaises(HTTPException) as ctx:
            main.api_kelime_ekle(
                main.KelimeGirdi(kelime="   ", anlam="test", seviye="B1")
            )
        self.assertEqual(ctx.exception.status_code, 422)

        with self.assertRaises(HTTPException) as ctx:
            main.api_kelime_ekle(
                main.KelimeGirdi(kelime="valid", anlam="geçerli", seviye="Z99")
            )
        self.assertEqual(ctx.exception.status_code, 422)

        with self.assertRaises(HTTPException) as ctx:
            main.api_puan_guncelle(1, main.PuanGirdi(degisim=0))
        self.assertEqual(ctx.exception.status_code, 422)

    def test_puan_istatistik_harfler_ve_quiz_kontrol(self):
        k1 = main.api_kelime_ekle(
            main.KelimeGirdi(kelime="resilient", anlam="dayanıklı, esnek", seviye="B2")
        )
        main.api_kelime_ekle(
            main.KelimeGirdi(kelime="apple", anlam="elma", seviye="A1")
        )

        # set üzerinden benzersiz sıralı baş harfler
        self.assertEqual(db.mevcut_harfler(), ["A", "R"])

        # Quiz doğru cevap -> Kart.cevapla() puanı 1 artırır
        sonuc = main.api_quiz_kontrol(
            main.QuizCevapGirdi(kelime_id=k1["id"], cevap="ESNEK")
        )
        self.assertTrue(sonuc["dogru"])
        self.assertEqual(sonuc["yeni_puan"], 1)

        # İki puan daha ekle -> Öğrenildi
        son = main.api_puan_guncelle(k1["id"], main.PuanGirdi(degisim=2))
        self.assertEqual(son["puan"], 3)
        self.assertEqual(son["durum"], "Öğrenildi")

        st = main.api_istatistik()
        self.assertEqual(st["toplam"], 2)
        self.assertEqual(st["ogrenilen"], 1)
        self.assertEqual(st["ogrenme_yuzdesi"], 50)
        self.assertEqual(st["toplam_puan"], 3)

        # Arama filtresi
        bulunan = main.api_kelimeler(arama="esnek")
        self.assertEqual(bulunan["adet"], 1)
        self.assertEqual(bulunan["kelimeler"][0]["kelime"], "resilient")

    def test_turkce_arama_ve_eslesme(self):
        main.api_kelime_ekle(
            main.KelimeGirdi(kelime="reluctant", anlam="isteksiz", seviye="B1")
        )
        bulunan = main.api_kelimeler(arama="İsteksiz")
        self.assertEqual(bulunan["adet"], 1)
        self.assertEqual(bulunan["kelimeler"][0]["kelime"], "reluctant")

    def test_guncelle_tekrar_409_ve_yok_404(self):
        k1 = main.api_kelime_ekle(main.KelimeGirdi(kelime="alpha", anlam="alfa", seviye="A1"))
        main.api_kelime_ekle(main.KelimeGirdi(kelime="beta", anlam="beta", seviye="A1"))

        with self.assertRaises(HTTPException) as ctx:
            main.api_kelime_guncelle(
                k1["id"], main.KelimeGirdi(kelime="beta", anlam="çakışma", seviye="A1")
            )
        self.assertEqual(ctx.exception.status_code, 409)

        with self.assertRaises(HTTPException) as ctx:
            main.api_kelime_guncelle(
                999, main.KelimeGirdi(kelime="gamma", anlam="yok", seviye="A1")
            )
        self.assertEqual(ctx.exception.status_code, 404)


if __name__ == "__main__":
    unittest.main()

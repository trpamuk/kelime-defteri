# tests/test_modeller.py  ->  Hafta 7 (unit test / birim testi)
# Çalıştırma:  python -m unittest discover -s tests -v
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modeller import GecersizKelimeHatasi, Kart, Kelime, temizle  # noqa: E402


class TestTemizle(unittest.TestCase):
    """Hafta 2: string temizleme doğru çalışıyor mu?"""

    def test_bosluk_ve_buyuk_harf(self):
        self.assertEqual(temizle("  Serendipity  "), "serendipity")

    def test_coklu_bosluk(self):
        self.assertEqual(temizle("give   up"), "give up")


class TestKelime(unittest.TestCase):
    """Hafta 6-7: Kelime sınıfı ve domain doğrulaması"""

    def test_kelime_kucultulur(self):
        k = Kelime("Hello", "merhaba")
        self.assertEqual(k.kelime, "hello")

    def test_str_ciktisi(self):
        k = Kelime("apple", "elma")
        self.assertEqual(str(k), "apple -> elma")

    def test_ayni_kelime_esit(self):
        self.assertEqual(Kelime("Apple", "elma"), Kelime("apple", "elma"))

    def test_farkli_kelime_esit_degil(self):
        self.assertNotEqual(Kelime("apple", "elma"), Kelime("pear", "armut"))

    def test_puan_artir_ve_alt_sinir(self):
        k = Kelime("apple", "elma")
        k.puan_artir()
        k.puan_artir(2)
        self.assertEqual(k.puan, 3)
        k.puan_artir(-10)
        self.assertEqual(k.puan, 0)

    def test_durum_hesaplama(self):
        self.assertEqual(Kelime("apple", "elma", puan=0).durum, "Yeni")
        self.assertEqual(Kelime("apple", "elma", puan=2).durum, "Çalışılıyor")
        self.assertEqual(Kelime("apple", "elma", puan=3).durum, "Öğrenildi")

    def test_seviye_atla(self):
        k = Kelime("apple", "elma", "b1")
        self.assertEqual(k.seviye, "B1")
        self.assertEqual(k.seviye_atla(), "B2")

    def test_seviye_son_sinirda_kalir(self):
        k = Kelime("apple", "elma", "C2")
        self.assertEqual(k.seviye_atla(), "C2")

    def test_bos_kelime_hata_verir(self):
        with self.assertRaises(GecersizKelimeHatasi):
            Kelime("   ", "elma", "A1")

    def test_bos_anlam_hata_verir(self):
        with self.assertRaises(GecersizKelimeHatasi):
            Kelime("apple", "   ", "A1")

    def test_gecersiz_seviye_hata_verir(self):
        with self.assertRaises(GecersizKelimeHatasi):
            Kelime("apple", "elma", "Z99")

    def test_kayittan_olustur_ve_sozluge_cevir(self):
        satir = {
            "id": 7,
            "kelime": "Candid",
            "anlam": "samimi",
            "seviye": "B2",
            "puan": 3,
            "ornek": "A candid answer.",
            "tur": "adjective",
            "telaffuz": "/ˈkændɪd/",
        }
        k = Kelime.kayittan_olustur(satir)
        d = k.sozluge_cevir()
        self.assertEqual(d["id"], 7)
        self.assertEqual(d["kelime"], "candid")
        self.assertEqual(d["durum"], "Öğrenildi")
        self.assertEqual(d["tur"], "adjective")


class TestKart(unittest.TestCase):
    """Hafta 6: kalıtım + Hafta 3: set ile cevap kontrolü + ipucu"""

    def test_kart_kelimenin_alt_sinifi(self):
        kart = Kart("apple", "elma")
        self.assertIsInstance(kart, Kelime)

    def test_dogru_cevap(self):
        kart = Kart("apple", "elma")
        self.assertTrue(kart.cevapla("ELMA"))
        self.assertEqual(kart.puan, 1)

    def test_coklu_anlam_kabul_edilir(self):
        kart = Kart("resilient", "dayanıklı, çabuk toparlanan", "B2")
        self.assertIn("dayanıklı", kart.kabul_edilen_cevaplar())
        self.assertTrue(kart.cevapla("dayanıklı"))
        self.assertTrue(kart.cevapla("çabuk toparlanan"))
        self.assertTrue(kart.cevapla("DAYANIKLI"))

    def test_turkce_buyuk_i_eslesir(self):
        kart = Kart("reluctant", "isteksiz, gönülsüz", "B1")
        self.assertTrue(kart.cevapla("İSTEKSİZ"))
        self.assertTrue(kart.cevapla("İsteksiz"))

    def test_yanlis_cevap_puan_vermez(self):
        kart = Kart("apple", "elma")
        self.assertFalse(kart.cevapla("armut"))
        self.assertEqual(kart.puan, 0)

    def test_sayaclar(self):
        kart = Kart("apple", "elma")
        kart.cevapla("elma")
        kart.cevapla("armut")
        self.assertEqual(kart.deneme, 2)
        self.assertEqual(kart.dogru, 1)

    def test_ipucu_maskeler(self):
        kart = Kart("ubiquitous", "her yerde olan", "C1")
        self.assertEqual(kart.ipucu(), "h** y**** o***")


if __name__ == "__main__":
    unittest.main()

# tests/test_modeller.py  ->  Hafta 7 (unit test / birim testi)
# Çalıştırma:  python -m unittest discover -s tests -v
import os
import sys
import unittest

# Üst dizini import yoluna ekle (testler tests/ içinden çalışıyor)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modeller import Kelime, Kart, temizle  # noqa: E402


class TestTemizle(unittest.TestCase):
    """Hafta 2: string temizleme doğru çalışıyor mu?"""

    def test_bosluk_ve_buyuk_harf(self):
        self.assertEqual(temizle("  Serendipity  "), "serendipity")

    def test_coklu_bosluk(self):
        self.assertEqual(temizle("give   up"), "give up")


class TestKelime(unittest.TestCase):
    """Hafta 6-7: Kelime sınıfı"""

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

    def test_puan_artir(self):
        k = Kelime("apple", "elma")
        k.puan_artir()
        k.puan_artir(2)
        self.assertEqual(k.puan, 3)

    def test_seviye_atla(self):
        k = Kelime("apple", "elma", "B1")
        self.assertEqual(k.seviye_atla(), "B2")

    def test_seviye_son_sinirda_kalir(self):
        k = Kelime("apple", "elma", "C2")
        self.assertEqual(k.seviye_atla(), "C2")


class TestKart(unittest.TestCase):
    """Hafta 6: kalıtım + Hafta 7: test"""

    def test_kart_kelimenin_alt_sinifi(self):
        kart = Kart("apple", "elma")
        self.assertIsInstance(kart, Kelime)

    def test_dogru_cevap(self):
        kart = Kart("apple", "elma")
        self.assertTrue(kart.cevapla("ELMA"))
        self.assertEqual(kart.puan, 1)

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


if __name__ == "__main__":
    unittest.main()

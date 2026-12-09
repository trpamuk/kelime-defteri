# modeller.py  ->  Hafta 6 ve 7 (Nesne Yönelimli Programlama)
# Hafta 1: veri tipleri burada görünüyor (str, int, float yok ama bool var)
# Hafta 2: string işlemleri (strip, lower, split) ve koşullar


def temizle(metin: str) -> str:
    """Kelimeleri karşılaştırmadan önce hepsini aynı biçime getirir.
    ' Serendipity ' -> 'serendipity'   (Hafta 2: string metotları)"""
    return " ".join(metin.strip().lower().split())


class Kelime:
    """Tek bir kelime kaydı. (Hafta 6: sınıf, __init__, attribute, metot)"""

    def __init__(self, kelime: str, anlam: str, seviye: str = "B1",
                 puan: int = 0, ornek: str = ""):
        self.kelime = temizle(kelime)   # str
        self.anlam = anlam.strip()      # str
        self.seviye = seviye            # str
        self.puan = puan                # int
        self.ornek = ornek.strip()      # str

    # Hafta 7: özel metotlar (__str__, __eq__, __repr__)
    def __str__(self) -> str:
        return f"{self.kelime} -> {self.anlam}"

    def __repr__(self) -> str:
        return f"Kelime({self.kelime!r}, seviye={self.seviye!r}, puan={self.puan})"

    def __eq__(self, digeri) -> bool:
        """İki kelime aynı mı? Büyük/küçük harf farkı önemsiz."""
        if not isinstance(digeri, Kelime):
            return False
        return self.kelime == digeri.kelime

    def puan_artir(self, kadar: int = 1) -> int:
        self.puan = self.puan + kadar
        return self.puan

    def seviye_atla(self) -> str:
        """Doğru bilindikçe seviye yükselsin. (Hafta 2: if/elif/else)"""
        sirali = ["A1", "A2", "B1", "B2", "C1", "C2"]
        if self.seviye not in sirali:
            return self.seviye
        yer = sirali.index(self.seviye)
        if yer < len(sirali) - 1:
            self.seviye = sirali[yer + 1]
        return self.seviye


class Kart(Kelime):
    """Quiz kartı. Kelime'nin her şeyini alır, üstüne sayı ekler.
    (Hafta 6: kalıtım / inheritance)"""

    def __init__(self, kelime: str, anlam: str, seviye: str = "B1",
                 puan: int = 0, ornek: str = ""):
        super().__init__(kelime, anlam, seviye, puan, ornek)  # üst sınıfın __init__
        self.deneme = 0
        self.dogru = 0

    def cevapla(self, cevap: str) -> bool:
        """Kullanıcının yazdığı cevap doğru mu? (Hafta 2: koşul + string)"""
        self.deneme = self.deneme + 1
        bilindi = temizle(cevap) == temizle(self.anlam)
        if bilindi:
            self.dogru = self.dogru + 1
            self.puan_artir()          # üst sınıftan gelen metot
        return bilindi

    def __str__(self) -> str:
        return f"[{self.seviye}] {self.kelime} ({self.dogru}/{self.deneme})"


# Hafta 1: modülü doğrudan çalıştırınca küçük bir deneme
if __name__ == "__main__":
    k = Kelime("Serendipity ", "tesadüfi güzellik", "C1")
    print(k)                    # __str__ devrede
    print(k.puan_artir(3))      # 3
    print(k.seviye_atla())      # C2
    kart = Kart("apple", "elma", "A1")
    print(kart.cevapla("ELMA")) # True
    print(kart)                 # [A1] apple (1/1)

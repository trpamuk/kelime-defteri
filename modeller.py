# modeller.py  ->  Hafta 6 ve 7 (Nesne Yönelimli Programlama)
# Hafta 1: veri tipleri (str, int, bool, None)
# Hafta 2: string işlemleri (strip, lower, split) ve koşullar
# Hafta 3: tuple (GECERLI_SEVIYELER), set (cevap alternatifleri), dict (sozluge_cevir)

import re

# Hafta 3: değişmez (immutable) seviye listesi -> tuple
GECERLI_SEVIYELER = ("A1", "A2", "B1", "B2", "C1", "C2")


class GecersizKelimeHatasi(ValueError):
    """Hafta 7: özel exception sınıfı (geçersiz kelime, anlam veya seviye)."""


def temizle(metin: str) -> str:
    """Kelimeleri karşılaştırmadan önce hepsini aynı biçime getirir.
    '  Serendipity  ' -> 'serendipity'   (Hafta 2: string metotları)"""
    return " ".join(str(metin).strip().lower().split())


def turkce_temizle(metin: str) -> str:
    """Türkçe büyük/küçük harf (İ/i, I/ı) duyarlı temizleme."""
    metin = str(metin).replace("İ", "i").replace("I", "ı").replace("\u0307", "")
    return temizle(metin)


class Kelime:
    """Tek bir kelime kaydı. (Hafta 6: sınıf, __init__, property, metot)"""

    def __init__(
        self,
        kelime: str,
        anlam: str,
        seviye: str = "B1",
        puan: int = 0,
        ornek: str = "",
        tur: str = "",
        telaffuz: str = "",
        id: int | None = None,
    ):
        self.id = id
        self.kelime = temizle(kelime)
        self.anlam = str(anlam).strip()
        self.seviye = str(seviye).strip().upper()
        self.puan = max(0, int(puan))
        self.ornek = str(ornek).strip()
        self.tur = str(tur).strip()
        self.telaffuz = str(telaffuz).strip()

        # Hafta 7: domain doğrulaması -> hatalı nesne oluşmasına izin verme
        if not self.kelime:
            raise GecersizKelimeHatasi("Kelime boş olamaz.")
        if not self.anlam:
            raise GecersizKelimeHatasi("Anlam boş olamaz.")
        if self.seviye not in GECERLI_SEVIYELER:
            raise GecersizKelimeHatasi(
                f"Geçersiz seviye: '{self.seviye}'. "
                f"İzin verilenler: {', '.join(GECERLI_SEVIYELER)}."
            )

    @property
    def durum(self) -> str:
        """Puana göre öğrenme durumu etiketi."""
        return self.durum_hesapla(esik=3)

    def durum_hesapla(self, esik: int = 3) -> str:
        """Verilen öğrenme eşiğine göre durumu döner."""
        if self.puan >= esik:
            return "Öğrenildi"
        if self.puan >= 1:
            return "Çalışılıyor"
        return "Yeni"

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
        """Puanı günceller, negatif değere düşürmez."""
        self.puan = max(0, self.puan + int(kadar))
        return self.puan

    def seviye_atla(self) -> str:
        """Doğru bilindikçe seviye yükselsin. (Hafta 2: koşul)"""
        yer = GECERLI_SEVIYELER.index(self.seviye)
        if yer < len(GECERLI_SEVIYELER) - 1:
            self.seviye = GECERLI_SEVIYELER[yer + 1]
        return self.seviye

    def sozluge_cevir(self) -> dict:
        """Nesneyi JSON/şablon uyumlu sözlüğe dönüştürür. (Hafta 3: dict)"""
        return {
            "id": self.id,
            "kelime": self.kelime,
            "anlam": self.anlam,
            "seviye": self.seviye,
            "puan": self.puan,
            "ornek": self.ornek,
            "tur": self.tur,
            "telaffuz": self.telaffuz,
            "durum": self.durum,
        }

    @classmethod
    def kayittan_olustur(cls, satir: dict) -> "Kelime":
        """Veritabanı satırından (dict) sınıf nesnesi üretir."""
        return cls(
            id=satir.get("id"),
            kelime=satir["kelime"],
            anlam=satir["anlam"],
            seviye=satir.get("seviye", "B1"),
            puan=satir.get("puan", 0),
            ornek=satir.get("ornek", ""),
            tur=satir.get("tur", ""),
            telaffuz=satir.get("telaffuz", ""),
        )


class Kart(Kelime):
    """Quiz kartı. Kelime'nin her şeyini alır, üstüne quiz davranışı ekler.
    (Hafta 6: kalıtım / inheritance)"""

    def __init__(
        self,
        kelime: str,
        anlam: str,
        seviye: str = "B1",
        puan: int = 0,
        ornek: str = "",
        tur: str = "",
        telaffuz: str = "",
        id: int | None = None,
    ):
        super().__init__(kelime, anlam, seviye, puan, ornek, tur, telaffuz, id=id)
        self.deneme = 0
        self.dogru = 0

    def kabul_edilen_cevaplar(self) -> set[str]:
        """Hafta 3: set ile virgül/noktalı virgül/eğik çizgi ayrımlı alternatifleri tutar."""
        alternatifler = {turkce_temizle(self.anlam)}
        for parca in re.split(r"[,;/]", self.anlam):
            temiz = turkce_temizle(parca)
            if temiz:
                alternatifler.add(temiz)
        return alternatifler

    def cevapla(self, cevap: str) -> bool:
        """Kullanıcının yazdığı cevap doğru mu? (Hafta 2 + 3: set üyeliği)"""
        self.deneme += 1
        bilindi = turkce_temizle(cevap) in self.kabul_edilen_cevaplar()
        if bilindi:
            self.dogru += 1
            self.puan_artir()
        return bilindi

    def ipucu(self) -> str:
        """Anlamın ilk harflerini bırakıp kalanını maskeler.
        'her yerde olan' -> 'h** y**** o***'"""
        parcalar = []
        for sozcuk in self.anlam.split():
            # İlk harf görünür, noktalama işaretleri korunur
            maskeli = []
            ilk_harf_verildi = False
            for ch in sozcuk:
                if ch.isalnum():
                    if not ilk_harf_verildi:
                        maskeli.append(ch)
                        ilk_harf_verildi = True
                    else:
                        maskeli.append("*")
                else:
                    maskeli.append(ch)
            parcalar.append("".join(maskeli))
        return " ".join(parcalar)

    def __str__(self) -> str:
        return f"[{self.seviye}] {self.kelime} ({self.dogru}/{self.deneme})"


# Hafta 1: modülü doğrudan çalıştırınca küçük bir deneme
if __name__ == "__main__":
    k = Kelime("  Serendipity  ", "tesadüfi güzellik", "C1", tur="noun", telaffuz="/ˌsɛrənˈdɪpɪti/")
    print(k, "| durum:", k.durum)
    print("Yeni puan:", k.puan_artir(3), "| durum:", k.durum)
    print("Seviye atla:", k.seviye_atla())

    kart = Kart("resilient", "dayanıklı, çabuk toparlanan", "B2")
    print("İpucu:", kart.ipucu())
    print("Alternatifler (set):", kart.kabul_edilen_cevaplar())
    print("Cevap 'dayanıklı':", kart.cevapla("DAYANIKLI"), "|", kart)

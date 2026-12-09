# main.py
# -----------------------------------------------------------------------------
# Uygulamanın giriş noktası. FastAPI buradan başlar:  uvicorn main:app --reload
#
#   Hafta 4  -> modül organizasyonu: db / modeller / sozluk ayrı dosyalarda,
#               burada sadece "yönlendirme" (routing) var.
#   Hafta 5  -> config.json okuma (dosya işlemleri) + hata yönetimi
#   Hafta 8  -> dış sözlük servisini çağıran uçlar (sozluk.py üzerinden)
#   Hafta 9  -> SQLite işlemleri (db.py üzerinden)
#   Hafta 10 -> FastAPI: sayfalar, form POST, path/query parametreleri,
#               JSON gövde (pydantic), HTTP durum kodları, otomatik /docs
# -----------------------------------------------------------------------------

import csv        # Hafta 5: CSV dosyası yazmak için
import json       # Hafta 5: config.json okumak için
import os         # Hafta 5: klasör oluşturmak için
import random     # Hafta 3: quiz için rastgele seçim

from fastapi import FastAPI, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

import db          # Hafta 4: kendi yazdığımız modüller
import modeller
import sozluk

# FastAPI uygulaması. title ve version /docs sayfasında görünür.
app = FastAPI(title="Kelime Defteri", version="1.0")

# Jinja2: HTML şablonlarını templates/ klasöründen okur
sablonlar = Jinja2Templates(directory="templates")

# Hafta 5: ayarları JSON dosyasından oku (dosyayı aç -> oku -> otomatik kapat)
with open("config.json", encoding="utf-8") as dosya:
    AYAR = json.load(dosya)

# Örnek: ["A1", "A2", "B1", "B2", "C1", "C2"]
SEVIYELER = AYAR["seviyeler"]

# Uygulama açılırken tabloyu hazırla:
# yoksa oluşturur, varsa hiçbir şeye dokunmaz (CREATE TABLE IF NOT EXISTS)
db.tablo_olustur()


# -----------------------------------------------------------------------------
# Hafta 10: istek gövdesini (JSON) doğrulayan şema.
# POST /api/kelimeler çağrılırken gelen JSON bu sınıfa göre kontrol edilir;
# alan eksik ya da tipi yanlışsa FastAPI kendisi 422 hatası döner.
# -----------------------------------------------------------------------------
class KelimeGirdi(BaseModel):
    kelime: str
    anlam: str
    seviye: str = "B1"      # gönderilmezse varsayılan değer kullanılır
    ornek: str = ""


# =============================================================================
#  1) ARAYÜZ (HTML) UÇLARI
# =============================================================================

@app.get("/", response_class=HTMLResponse)
def ana_sayfa(request: Request, harf: str = None, seviye: str = None,
              onizle: str = None, mesaj: str = None):
    """Ana sayfa: tablo + ekleme formu.

    Hafta 10: query parametreleri -> /?harf=s&seviye=B1
    Adres çubuğundan gelen her değer buraya parametre olarak düşer,
    gönderilmemişse None olur.
    """
    # Hafta 9: filtrelenmiş listeyi veritabanından çek
    kelimeler = db.kelimeleri_getir(harf, seviye)

    # Hafta 8: kullanıcı "Sözlükte ara" dediyse dış API'den anlam çek.
    # sozluk.tanim_getir() hata durumunda None döner, uygulama çökmez.
    onizleme = None
    if onizle:
        onizleme = sozluk.tanim_getir(onizle)

    # Şablona verilecek değişkenler (index.html içinde {{ }} ile kullanılıyor)
    return sablonlar.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "kelimeler": kelimeler,              # Hafta 3: dict listesi
            "seviyeler": SEVIYELER,
            "dagilim": db.seviye_dagilimi(),     # Hafta 3: dict (seviye -> adet)
            "toplam": db.toplam_kelime(),
            "harf": harf or "",                  # input kutusu dolu kalsın diye
            "secilen_seviye": seviye or "",
            "onizleme": onizleme,
            "aranan": onizle or "",
            "mesaj": mesaj,                      # ?mesaj=... ile gelen bilgi notu
        },
    )


@app.post("/ekle")
def kelime_ekle_form(kelime: str = Form(...), anlam: str = Form(...),
                     seviye: str = Form("B1"), ornek: str = Form("")):
    """HTML formundan gelen veriyi kaydeder.

    Hafta 10: Form(...) -> veri JSON olarak değil, form alanı olarak gelir.
    (Bunun çalışması için requirements.txt'de python-multipart şart.)
    """
    # Hafta 6: gelen metinlerden bir Kelime nesnesi üret.
    # Temizleme / küçük harfe çevirme Kelime.__init__ içinde yapılıyor.
    yeni = modeller.Kelime(kelime, anlam, seviye, 0, ornek)

    # Hafta 2: basit doğrulama (boş kayıt olmasın)
    if yeni.kelime == "" or yeni.anlam == "":
        return RedirectResponse("/?mesaj=Kelime+ve+anlam+bos+olamaz", status_code=303)

    # Hafta 9: INSERT. Aynı kelime varsa -1 döner (tablodaki UNIQUE kuralı).
    yeni_id = db.kelime_ekle(yeni.kelime, yeni.anlam, yeni.seviye, yeni.ornek)

    if yeni_id == -1:
        return RedirectResponse("/?mesaj=Bu+kelime+zaten+kayitli", status_code=303)

    # Hafta 10: POST sonrası 303 ile sayfaya geri dön (POST/Redirect/GET deseni).
    # 200 dönseydik sayfa yenilendiğinde aynı kayıt ikinci kez eklenirdi.
    return RedirectResponse("/?mesaj=Kelime+eklendi", status_code=303)


@app.post("/sil/{kelime_id}")
def kelime_sil_form(kelime_id: int):
    """Tablodaki 'sil' butonu.

    Hafta 10: path parametresi -> /sil/5 adresindeki 5, int olarak gelir.
    """
    if not db.kelime_sil(kelime_id):          # Hafta 9: DELETE
        raise HTTPException(status_code=404, detail="Kelime bulunamadı")
    return RedirectResponse("/?mesaj=Kelime+silindi", status_code=303)


@app.post("/puan/{kelime_id}")
def puan_artir_form(kelime_id: int):
    """'+1' butonu: kelimenin puanını bir artırır.

    Hafta 10: path parametresi  +  Hafta 9: UPDATE sorgusu
    """
    if not db.puan_ekle(kelime_id, 1):
        raise HTTPException(status_code=404, detail="Kelime bulunamadı")
    return RedirectResponse("/?mesaj=Puan+artti", status_code=303)


@app.get("/quiz", response_class=HTMLResponse)
def quiz(request: Request, adet: int = 5):
    """Rastgele kelimelerden quiz sayfası.

    Hafta 10: query parametresi -> /quiz?adet=10
    Hafta 3: random.sample ile listeden rastgele seçim
    """
    butun = db.kelimeleri_getir()

    # Hafta 2: sınır kontrolü (en az 1, en çok 20 soru)
    adet = max(1, min(adet, 20))

    # listeden fazla eleman istenirse random.sample hata verir,
    # bu yüzden min() ile koruyoruz
    secilen = random.sample(butun, min(adet, len(butun)))

    return sablonlar.TemplateResponse(
        request=request, name="quiz.html",
        context={"sorular": secilen, "adet": adet},
    )


@app.get("/disa-aktar")
def disa_aktar():
    """Bütün kelimeleri CSV dosyasına yazar.

    Hafta 5: dosya açma + csv modülü + döngüyle satır yazma
    """
    os.makedirs("data", exist_ok=True)        # klasör yoksa oluştur
    yol = AYAR["csv_yolu"]                    # config.json'dan gelen yol

    with open(yol, "w", newline="", encoding="utf-8") as dosya:
        yazici = csv.writer(dosya)
        # ilk satır: kolon başlıkları
        yazici.writerow(["id", "kelime", "anlam", "seviye", "puan", "ornek"])

        for kelime in db.kelimeleri_getir():  # Hafta 2: döngü
            # Hafta 3: dict'ten alan okuma -> kelime["kelime"], kelime["anlam"] ...
            yazici.writerow([kelime["id"], kelime["kelime"], kelime["anlam"],
                             kelime["seviye"], kelime["puan"], kelime["ornek"]])

    return RedirectResponse("/?mesaj=CSV+yazildi:+data/kelimeler.csv", status_code=303)


# =============================================================================
#  2) JSON API UÇLARI  (Swagger arayüzü: http://127.0.0.1:8000/docs)
# =============================================================================

@app.get("/api/kelimeler")
def api_kelimeler(harf: str = None, seviye: str = None, limit: int = 50):
    """Query parametreli listeleme. Örnek: /api/kelimeler?harf=s&limit=10"""
    kayitlar = db.kelimeleri_getir(harf, seviye)
    # sadece ilk 'limit' kadarını gönderiyoruz (dilimleme - Hafta 3)
    return {"adet": len(kayitlar), "kelimeler": kayitlar[:limit]}


@app.get("/api/kelimeler/{kelime_id}")
def api_kelime(kelime_id: int):
    """Tek kayıt döner. Bulunamazsa 404."""
    kayit = db.kelime_getir(kelime_id)
    if kayit is None:
        raise HTTPException(status_code=404, detail="Kelime bulunamadı")
    return kayit


@app.post("/api/kelimeler", status_code=201)
def api_kelime_ekle(girdi: KelimeGirdi):
    """JSON gövdesiyle yeni kelime ekler. Başarılıysa 201 Created döner."""
    yeni = modeller.Kelime(girdi.kelime, girdi.anlam, girdi.seviye, 0, girdi.ornek)

    yeni_id = db.kelime_ekle(yeni.kelime, yeni.anlam, yeni.seviye, yeni.ornek)

    if yeni_id == -1:
        # aynı kelime zaten kayıtlı -> 409 Conflict
        raise HTTPException(status_code=409, detail="Bu kelime zaten kayıtlı")

    return {"id": yeni_id, "kelime": yeni.kelime}


@app.delete("/api/kelimeler/{kelime_id}", status_code=204)
def api_kelime_sil(kelime_id: int):
    """Kaydı siler. Gövde döndürmez (204 No Content)."""
    if not db.kelime_sil(kelime_id):
        raise HTTPException(status_code=404, detail="Kelime bulunamadı")
    return None


@app.get("/api/tanim/{kelime}")
def api_tanim(kelime: str):
    """Dış sözlük servisinden anlam çeker (Hafta 8).

    Dış servis cevap vermezse sozluk.tanim_getir() None döner -> 404.
    """
    sonuc = sozluk.tanim_getir(kelime)
    if sonuc is None:
        raise HTTPException(status_code=404,
                            detail="Sözlükte bulunamadı veya internet yok")
    return sonuc

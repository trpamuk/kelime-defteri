# Kelime Defteri

İngilizce kelime çalışırken kullandığım bir defter uygulaması. Kelimeyi yazıyorum, anlamını sözlükten çekiyorum, veritabanına kaydediyorum; sonra listeden arayıp filtreleyebiliyorum, quiz sayfasında kendimi sınayabiliyorum.

KTO Karatay Üniversitesi Bilgisayar Mühendisliği — **Python ile Uygulama Geliştirme** dersi dönem projesi.

Projeyi kendi ihtiyacımdan yola çıkarak seçtim: İngilizce seviyemi yükseltmeye çalışıyorum ve kelimeleri bir yere düzenli kaydetmek istiyordum. Hazır uygulama kullanmak yerine ders boyunca gördüğümüz konularla kendim yazdım.

## Neler yapıyor

- Kelime + Türkçe anlam + seviye (A1–C2) + örnek cümle ile kayıt ekleme
- Anlamı bilmiyorsam **Free Dictionary API**'den tek tuşla çekme (telaffuz, kelime türü, tanım, örnek cümle ile birlikte)
- Kayıtları listeleme, baş harfe ve seviyeye göre filtreleme
- Puanlama: bildiğim kelimeye `+1`
- Quiz sayfası: rastgele kelimeler, cevap gizli, açınca görünüyor
- Tüm defteri CSV olarak dışa aktarma
- Aynı uygulamanın üstünde çalışan JSON API (`/docs` üzerinden denenebilir)

## Kullanılan teknolojiler

| Katman | Teknoloji | Ne için |
|---|---|---|
| Dil | Python 3.10+ | tamamı |
| Web çatısı | FastAPI | sayfalar ve JSON API uçları |
| Sunucu | Uvicorn | uygulamayı çalıştıran ASGI sunucusu |
| Şablon | Jinja2 | HTML sayfaları |
| Veritabanı | SQLite (`sqlite3`) | kalıcı kayıt, tek dosya, ek kurulum yok |
| Dış servis | Free Dictionary API | İngilizce tanım çekme |
| HTTP istemcisi | requests | dış servise istek atmak |
| Test | unittest | sınıf ve metot testleri |

ORM (SQLAlchemy) kullanmadım: ders kapsamında SQL'i ham olarak gördük, sorguların da açıkça görünmesini istedim. Frontend'de framework yok; tek sayfa HTML + biraz CSS.

## Kurulum

### Windows

```bash
git clone <repo-adresi>
cd kelime-defteri
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

### Linux / macOS

```bash
git clone <repo-adresi>
cd kelime-defteri
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Sonra tarayıcıdan:

- Uygulama: <http://127.0.0.1:8000>
- Swagger (API dokümanı): <http://127.0.0.1:8000/docs>

Depoda `data/kelimeler.db` dosyası 8 örnek kelimeyle hazır geliyor, ilk açılışta tablo boş görünmesin diye. Sıfırdan başlamak isterseniz `data` klasörünü silmeniz yeterli; uygulama açılırken tabloyu kendisi oluşturur.

Örnek kelimeleri tekrar yüklemek için:

```bash
python ornek_veri.py
```

Testler:

```bash
python -m unittest discover -s tests -v
```

13 test var, hepsi geçiyor. (`Kelime`/`Kart` sınıflarının davranışını test ediyor: karşılaştırma, puan artırma, seviye yükseltme, cevap kontrolü.)

## Dosya yapısı

```
kelime-defteri/
├── main.py            FastAPI uygulaması: HTML sayfaları + JSON API uçları
├── db.py              SQLite işlemleri (bağlan, ekle, listele, güncelle, sil)
├── modeller.py        Kelime ve Kart sınıfları (OOP), metin temizleme
├── sozluk.py          Dictionary API'den tanım çekme
├── ornek_veri.py      Örnek kelimeleri yükleyen yardımcı betik
├── config.json        Ayarlar (seviye listesi, CSV yolu)
├── requirements.txt   Gerekli paketler
├── templates/
│   ├── index.html     Ana sayfa: arama, ekleme formu, tablo
│   └── quiz.html      Quiz sayfası
├── tests/
│   └── test_modeller.py   Birim testleri (13 test)
└── data/
    ├── kelimeler.db   SQLite veritabanı
    └── kelimeler.csv  CSV çıktısı (dışa aktarınca oluşur)
```

Kodun tamamı yorumlanmış durumda; her dosyanın başında hangi konuya ait olduğu, satır aralarında da ne yaptığı yazıyor.

## Veritabanı

Tek tablo:

```sql
CREATE TABLE kelimeler (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    kelime  TEXT NOT NULL UNIQUE,
    anlam   TEXT NOT NULL,
    seviye  TEXT NOT NULL,
    puan    INTEGER NOT NULL DEFAULT 0,
    ornek   TEXT DEFAULT ''
);
```

`kelime` alanı `UNIQUE`: aynı kelimeyi ikinci kez eklemeye çalışınca veritabanı hata veriyor, uygulama bunu yakalayıp "bu kelime zaten kayıtlı" mesajı gösteriyor (API'de 409).

## API uçları

| Metot | Yol | Açıklama |
|---|---|---|
| GET | `/` | Ana sayfa. `?harf=s&seviye=B1&onizle=word` ile filtre / önizleme |
| POST | `/ekle` | Formdan kelime ekler, sayfaya geri yönlendirir |
| POST | `/sil/{id}` | Kaydı siler |
| POST | `/puan/{id}` | Puanı 1 artırır |
| GET | `/quiz?adet=5` | Rastgele kelimelerle quiz sayfası |
| GET | `/disa-aktar` | Defteri `data/kelimeler.csv` dosyasına yazar |
| GET | `/api/kelimeler?harf=&seviye=&limit=` | JSON liste |
| GET | `/api/kelimeler/{id}` | Tek kayıt (yoksa 404) |
| POST | `/api/kelimeler` | JSON gövdeyle ekleme (201; aynı kelime için 409) |
| DELETE | `/api/kelimeler/{id}` | Silme (204; yoksa 404) |
| GET | `/api/tanim/{kelime}` | Dış sözlükten tanım (bulunamazsa 404) |
| GET | `/docs` | Swagger arayüzü |

Örnek istek:

```bash
curl -X POST http://127.0.0.1:8000/api/kelimeler \
  -H "Content-Type: application/json" \
  -d '{"kelime":"meticulous","anlam":"titiz","seviye":"C1"}'
```

```json
{"id":9,"kelime":"meticulous"}
```

## Ders kapsamı

Proje, dönem boyunca işlenen konuların tamamını kullanıyor (1–10. haftalar). Kaynak dosyalarda ilgili yerler yorum satırlarıyla işaretli:

| Hafta | Konu | Nerede |
|---|---|---|
| 1 | Python temelleri, değişkenler, veri tipleri | `modeller.py` — `Kelime.__init__`, dosya sonundaki deneme bloğu |
| 2 | Koşullar, döngüler, string işlemleri | `modeller.py` — `temizle()`, `seviye_atla()`, `Kart.cevapla()` |
| 3 | List, tuple, set, dict | `db.py` — `kelimeleri_getir()`, `seviye_dagilimi()`; `main.py` — `quiz()` |
| 4 | Fonksiyonlar, modüller, kod organizasyonu | Dosya bölünmesi: `main` / `db` / `modeller` / `sozluk` |
| 5 | Dosya işlemleri, JSON/CSV, hata yönetimi | `main.py` — `config.json` okuma, `disa_aktar()`; `sozluk.py` — `try/except` |
| 6 | OOP I: sınıf, nesne, kalıtım | `modeller.py` — `Kelime`, `Kart(Kelime)` |
| 7 | OOP II: özel metotlar, exception, test | `modeller.py` — `__str__`, `__eq__`, `__repr__`; `tests/` |
| 8 | Dış servislerden veri alma, API | `sozluk.py` — `tanim_getir()`; `main.py` — `/api/tanim/{kelime}` |
| 9 | SQLite | `db.py` — CREATE / INSERT / SELECT / UPDATE / DELETE / GROUP BY |
| 10 | FastAPI ile API geliştirme | `main.py` — sayfalar, form POST, path/query parametreleri, JSON gövde, `/docs` |

NumPy ve pandas (11–12. hafta) kullanılmadı: proje kapsamı 1–10. haftalar olarak belirtilmişti, tek tablolu bir kelime defterinde veri analizi katmanı gereksiz olurdu.

## Notlar

- API anahtarı gerektiren hiçbir servis kullanılmadı; `.env` dosyası veya gizli bilgi yok, proje indirildiği gibi çalışır.
- Dış sözlük servisi kapalıysa uygulama çökmez: tanım getiremez, kullanıcıya "bulunamadı" mesajı gösterir, kelimeyi elle eklemeye devam edebilirsiniz.
- Veritabanı dosyası da depoda tutuluyor; böylece proje klonlandığında örnek kayıtlarla birlikte geliyor.

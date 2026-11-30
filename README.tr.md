# 🅿️ Otopark Boş Yer Sayacı: kameradan boş park yerlerini canlı görün

<p>
  <img src="https://github.com/yagmurtncr/Car-Park-Project/actions/workflows/demo.yml/badge.svg" alt="Demo" />
  <img src="https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/OpenCV-5C3EE8?logo=opencv&logoColor=white" />
  <img src="https://img.shields.io/badge/cvzone-CV%20utils-00A98F" />
  <img src="https://img.shields.io/badge/License-MIT-green.svg" />
</p>

OpenCV ile yapılmış gerçek zamanlı bir **otopark boş yer sayacı**. Otopark videosunu işler, işaretli her yeri
**boş** ya da **dolu** olarak sınıflandırır ve boş yer sayısını görüntünün üzerine canlı yazar. Klasik bir
bilgisayarlı görü akışıdır; makine öğrenmesi modeli gerekmez.

[English](README.md) · **Türkçe**

## Bu nedir?

Otoparkta yer aramak için tur atmak zaman kaybettirir. Bu proje tek bir tepe kamerasını izler ve işaretli 69 yerden kaçının boş olduğunu kare kare söyler. Eğitim verisine ya da GPU'ya ihtiyaç duymaz: basit görüntü işleme yeterlidir, bu yüzden sıradan bir dizüstü bilgisayarda gerçek zamanlı çalışır.

- **Video üzerinde canlı sayım:** her yer yeşil (boş) ya da kırmızı (dolu) bir kutuyla gösterilir, toplam üstte yazar.
- **Bir dakikada kurulum:** sabit bir görüntüde yerlere bir kez tıklayarak işaretlersiniz; kaydedilir ve tekrar kullanılır.
- **Hafif ve hızlı:** yalnızca OpenCV, indirilecek model yok.

![Kamera boş yerleri nasıl sayar](docs/images/how_it_works_tr.svg)

## 👀 Çalışırken görün

Bu görseller, `main.py` ile aynı akışı projedeki video üzerinde çalıştıran [`scripts/make_demo.py`](scripts/make_demo.py) tarafından üretilir. Kod değiştiğinde bir GitHub Action onları yeniden oluşturur.

![Canlı demo: yeşil kutular boş, kırmızı kutular dolu yerler](docs/images/demo.gif)

![Video boyunca boş park yeri](docs/images/free_spaces_tr.png)

28 saniyelik videoda sayaç 69 yerden 12 ile 15 arasında boş yer izliyor; araçlar ayrıldıkça sayı artıyor.

---

## 🎥 Nasıl Çalışır

Akış her video karesini temiz bir siyah-beyaz görüntüye çevirir, ardından her park dikdörtgeninin içindeki
beyaz pikselleri sayarak orada araç olup olmadığına karar verir:

1. **Gri tonlama** → gürültüyü azaltmak için **Gauss bulanıklaştırma**
2. **Uyarlamalı eşikleme** (`ADAPTIVE_THRESH_GAUSSIAN_C`) → ikili görüntü
3. Lekeleri temizlemek ve şekilleri belirginleştirmek için **medyan bulanıklaştırma** + **genişletme (dilate)**
4. Her park kutusu için `cv2.countNonZero` beyaz pikselleri sayar
   - eşikten (≈900) az → **boş** (yeşil kutu)
   - aksi halde → **dolu** (kırmızı kutu)
5. Boş yer sayısı `cvzone` ile karenin üzerine yazılır

Park yeri koordinatları etkileşimli seçici ile bir kez tanımlanır ve `CarParkPos` dosyasında (Python pickle)
saklanır; böylece `main.py` her çalıştırmada bunları yeniden kullanır.

### Akış

<details>
<summary>Ayrıntılı akış</summary>

```mermaid
flowchart LR
    VID["🎥 carPark.mp4 karesi"] --> GRAY["Gri tonlama + Gauss bulanıklaştırma"]
    GRAY --> THRESH["Uyarlamalı eşikleme"]
    THRESH --> MED["Medyan bulanıklaştırma + genişletme"]
    MED --> COUNT["Her park kutusu için countNonZero"]
    POS[("CarParkPos<br/>(kayıtlı konumlar)")] --> COUNT
    COUNT --> DEC{"sayı < ~900 ?"}
    DEC -->|evet| FREE["🟩 Boş"]
    DEC -->|hayır| BUSY["🟥 Dolu"]
    FREE --> OUT["Canlı boş yer sayısı"]
    BUSY --> OUT
```

</details>

---

## 📁 Proje Yapısı

```text
CarParkProject/
├── main.py                 # Videoda tespiti çalıştırır, canlı boş yer sayısını gösterir
├── ParkingSpacePicker.py   # Park yerlerini işaretlemek/silmek için etkileşimli araç
├── CarParkPos              # Kayıtlı park yeri koordinatları (pickle)
├── carPark.mp4             # Kaynak otopark videosu
└── carParkImg.png          # Yer seçicinin kullandığı referans kare
scripts/
└── make_demo.py            # docs/images içindeki GIF, görsel ve grafiği yeniden üretir
```

---

## 🚀 Kurulum

```bash
git clone https://github.com/yagmurtncr/Car-Park-Project.git
cd Car-Park-Project/CarParkProject
pip install -r ../requirements.txt
```

> Betikler `carPark.mp4`, `carParkImg.png` ve `CarParkPos` dosyalarını göreli yolla yükler,
> bu yüzden onları `CarParkProject/` klasörünün içinden çalıştırın.

---

## 💻 Kullanım

**1. (İsteğe bağlı) Park yerlerini işaretleyin**

```bash
python ParkingSpacePicker.py
```

- Park dikdörtgeni eklemek için referans görüntüye **sol tıklayın**
- Silmek için dikdörtgenin içine **sağ tıklayın**
- Konumlar otomatik olarak `CarParkPos` dosyasına kaydedilir

**2. Canlı sayacı çalıştırın**

```bash
python main.py
```

Bir pencere videoyu yeşil (boş) / kırmızı (dolu) kutularla ve toplam boş yer sayısıyla gösterir.
Video otomatik olarak başa sarar.

---

## 🛠️ Teknolojiler

- **Python**, **OpenCV** (`opencv-python`): video okuma ve görüntü işleme
- **cvzone**: kolay yazı/kutu çizimi
- **NumPy**: genişletme çekirdeği ve dizi işlemleri

---

## 📄 Lisans

[MIT Lisansı](LICENSE) ile yayınlanmıştır.

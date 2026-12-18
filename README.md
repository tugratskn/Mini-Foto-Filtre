# Mini Foto Filtre

Python, NumPy, Pillow ve Tkinter kullanılarak katmanlı mimari (çekirdek + arayüz) ile geliştirilmiş masaüstü görüntü işleme uygulaması.

## Özellikler
- **Temel İşlemler:** Fotoğraf açma, sıfırlama, kaydetme
- **Geometrik İşlemler:** 90° saat yönünde döndürme, yatay aynalama
- **Filtreler:** Gri tonlama, parlaklık (+ / –), negatif, eşikleme, sepya, bulanıklaştırma, kenar bulma, keskinleştirme
- **Damga:** Sağ alt köşeye yarı saydam özel metin damgası ekleme
- **Canlı Parlaklık Kaydırıcısı:** Anlık önizleme
- **Canlı Histogram (Veri Analizi):** `np.histogram` ile piksel parlaklık dağılımının canlı çubuk grafikte gösterimi

## Kurulum ve Çalıştırma
```bash
pip install pillow numpy
python main.py
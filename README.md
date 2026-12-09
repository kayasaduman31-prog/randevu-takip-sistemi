# Sağlıklı Yaşam Kompleksi - Randevu Takip Sistemi

Terminal üzerinden çalışan Python randevu ve gelir/kâr takip uygulamasıdır.

## Özellikler
- Randevu ekleme (çakışma kontrolü ile), listeleme, müşteri adına göre arama, iptal etme ve tamamlama
- JSON dosyası ile kalıcı veri saklama (`randevular.json`)
- NumPy ile ortalama hizmet ücreti hesaplama
- Pandas ile hizmet türüne göre tamamlanan randevu, gelir ve kâr analizi

## Çalıştırma
```bash
pip install numpy pandas
python main.py
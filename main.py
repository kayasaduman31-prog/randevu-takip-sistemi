from datetime import datetime
import json
import os
import numpy as np
import pandas as pd

DOSYA_ADI = "randevular.json"

HIZMETLER = {
    "1": {"ad": "Masaj Terapisi", "ucret": 800, "maliyet": 250},
    "2": {"ad": "Diyetisyen Görüşmesi", "ucret": 600, "maliyet": 100},
    "3": {"ad": "Fizyoterapi Seansı", "ucret": 1000, "maliyet": 300},
    "4": {"ad": "Pilates (Bireysel)", "ucret": 500, "maliyet": 150},
}


class Randevu:
    def __init__(self, randevu_id, musteri_adi, tarih, saat, durum="Aktif"):
        self.randevu_id = randevu_id
        self.musteri_adi = musteri_adi
        self.tarih = tarih
        self.saat = saat
        self.durum = durum

# Randevu temel sinifindan turetilen kalitim sinifi
class SaglikRandevusu(Randevu):
    def __init__(
        self,
        randevu_id,
        musteri_adi,
        tarih,
        saat,
        hizmet_adi,
        ucret,
        maliyet,
        durum="Aktif",
    ):
        super().__init__(randevu_id, musteri_adi, tarih, saat, durum)
        self.hizmet_adi = hizmet_adi
        self.ucret = ucret
        self.maliyet = maliyet

    def sozluge_cevir(self):
        return {
            "id": self.randevu_id,
            "musteri_adi": self.musteri_adi,
            "tarih": self.tarih,
            "saat": self.saat,
            "hizmet_adi": self.hizmet_adi,
            "ucret": self.ucret,
            "maliyet": self.maliyet,
            "durum": self.durum,
        }


def verileri_yukle():
    if not os.path.exists(DOSYA_ADI):
        return []
    try:
        with open(DOSYA_ADI, "r", encoding="utf-8") as f:
            icerik = f.read().strip()
            if not icerik:
                return []
            veri = json.loads(icerik)
            return veri if isinstance(veri, list) else []
    except (json.JSONDecodeError, OSError):
        print("Uyarı: JSON dosyası okunamadı, boş liste ile devam ediliyor.")
        return []


def verileri_kaydet(randevular):
    with open(DOSYA_ADI, "w", encoding="utf-8") as f:
        json.dump(randevular, f, ensure_ascii=False, indent=4)


def tarih_gecerli_mi(tarih_str):
    try:
        datetime.strptime(tarih_str, "%d.%m.%Y")
        return True
    except ValueError:
        return False


def saat_gecerli_mi(saat_str):
    try:
        datetime.strptime(saat_str, "%H:%M")
        return True
    except ValueError:
        return False


def cakisma_var_mi(randevular, tarih, saat):
    for r in randevular:
        if r.get("tarih") == tarih and r.get("saat") == saat and r.get("durum") == "Aktif":
            return True
    return False


def yeni_id_uret(randevular):
    if not randevular:
        return 1
    mevcut_idler = [r.get("id", 0) for r in randevular if isinstance(r.get("id"), int)]
    return max(mevcut_idler, default=0) + 1


def randevu_ekle(randevular):
    musteri_adi = input("Müşteri adı soyadı: ").strip()
    if not musteri_adi:
        print("Uyarı: Müşteri adı boş bırakılamaz.")
        return
# Tarih, saat ve ayni saat cakisma kontrolleri
    tarih = input("Tarih (GG.AA.YYYY, örn. 15.12.2026): ").strip()
    if not tarih_gecerli_mi(tarih):
        print("Uyarı: Geçersiz tarih formatı. Lütfen GG.AA.YYYY girin.")
        return

    saat = input("Saat (SS:DD, örn. 14:00): ").strip()
    if not saat_gecerli_mi(saat):
        print("Uyarı: Geçersiz saat formatı. Lütfen SS:DD girin.")
        return

    if cakisma_var_mi(randevular, tarih, saat):
        print("Uyarı: Bu tarih ve saatte zaten aktif bir randevu bulunuyor!")
        return

    print("\nHizmet Seçenekleri:")
    for anahtar, bilgi in HIZMETLER.items():
        print(f"  {anahtar}. {bilgi['ad']} - {bilgi['ucret']} TL")

    secim = input("Hizmet numarası seçin: ").strip()
    if secim not in HIZMETLER:
        print("Uyarı: Geçersiz hizmet seçimi.")
        return

    hizmet = HIZMETLER[secim]
    randevu_nesnesi = SaglikRandevusu(
        randevu_id=yeni_id_uret(randevular),
        musteri_adi=musteri_adi,
        tarih=tarih,
        saat=saat,
        hizmet_adi=hizmet["ad"],
        ucret=hizmet["ucret"],
        maliyet=hizmet["maliyet"],
        durum="Aktif",
    )

    randevular.append(randevu_nesnesi.sozluge_cevir())
    verileri_kaydet(randevular)
    print("Randevu başarıyla eklendi ve kaydedildi.")


def randevulari_listele(randevular):
    if not randevular:
        print("Kayıtlı randevu bulunmuyor.")
        return

    print("\n--- KAYITLI RANDEVULAR ---")
    for r in randevular:
        print(
            f"ID: {r['id']} | Müşteri: {r['musteri_adi']} | "
            f"Tarih: {r['tarih']} | Saat: {r['saat']} | "
            f"Hizmet: {r['hizmet_adi']} ({r['ucret']} TL) | Durum: {r['durum']}"
        )


def randevu_ara(randevular):
    aranan = input("Aranacak müşteri adı: ").strip().lower()
    if not aranan:
        print("Uyarı: Arama için bir isim girin.")
        return

    bulunanlar = [r for r in randevular if aranan in r.get("musteri_adi", "").lower()]
    if not bulunanlar:
        print("Eşleşen randevu bulunamadı.")
        return

    print("\n--- ARAMA SONUÇLARI ---")
    for r in bulunanlar:
        print(
            f"ID: {r['id']} | Müşteri: {r['musteri_adi']} | "
            f"Tarih: {r['tarih']} {r['saat']} | Hizmet: {r['hizmet_adi']} | Durum: {r['durum']}"
        )


def randevu_iptal_et(randevular):
    try:
        secilen_id = int(input("İptal edilecek randevu ID: ").strip())
    except ValueError:
        print("Uyarı: Lütfen geçerli bir sayısal ID girin.")
        return

    for r in randevular:
        if r.get("id") == secilen_id:
            if r.get("durum") == "İptal Edildi":
                print("Bu randevu zaten iptal edilmiş.")
                return
            r["durum"] = "İptal Edildi"
            verileri_kaydet(randevular)
            print("Randevu iptal edildi.")
            return

    print("Belirtilen ID ile randevu bulunamadı.")


def randevu_tamamla(randevular):
    try:
        secilen_id = int(input("Tamamlandı işaretlenecek randevu ID: ").strip())
    except ValueError:
        print("Uyarı: Lütfen geçerli bir sayısal ID girin.")
        return

    for r in randevular:
        if r.get("id") == secilen_id:
            if r.get("durum") == "İptal Edildi":
                print("Uyarı: İptal edilmiş bir randevu tamamlandı olarak işaretlenemez.")
                return
            if r.get("durum") == "Tamamlandı":
                print("Bu randevu zaten tamamlanmış.")
                return
            r["durum"] = "Tamamlandı"
            verileri_kaydet(randevular)
            print("Randevu tamamlandı olarak işaretlendi.")
            return

    print("Belirtilen ID ile randevu bulunamadı.")

# NumPy ile ortalama ucret ve Pandas ile hizmet bazli gelir/kar ozeti
def gelir_kar_hesapla(randevular):
    tamamlananlar = [r for r in randevular if r.get("durum") == "Tamamlandı"]
    if not tamamlananlar:
        print("Henüz tamamlanmış randevu bulunmuyor.")
        return

    ucretler = np.array([r["ucret"] for r in tamamlananlar], dtype=float)
    ortalama_ucret = float(np.mean(ucretler))

    df = pd.DataFrame(tamamlananlar)
    df["kar"] = df["ucret"] - df["maliyet"]

    toplam_gelir = float(df["ucret"].sum())
    toplam_kar = float(df["kar"].sum())
    kar_yuzdesi = (toplam_kar / toplam_gelir * 100) if toplam_gelir > 0 else 0.0

    print("\n--- GELİR VE KÂR ÖZETİ ---")
    print(f"Tamamlanan Randevu Sayısı: {len(tamamlananlar)}")
    print(f"Toplam Gelir: {toplam_gelir:.2f} TL")
    print(f"Toplam Net Kâr: {toplam_kar:.2f} TL")
    print(f"Kâr Yüzdesi: %{kar_yuzdesi:.2f}")
    print(f"Tamamlanan Hizmetlerin Ortalama Ücreti (NumPy): {ortalama_ucret:.2f} TL\n")

    ozet = df.groupby("hizmet_adi").agg(
        Tamamlanan_Adet=("id", "count"),
        Toplam_Gelir=("ucret", "sum"),
        Toplam_Kar=("kar", "sum"),
    )
    print("--- Hizmet Türlerine Göre Dağılım (Pandas) ---")
    print(ozet)


def menu_goster():
    print("\n=== SAĞLIKLI YAŞAM KOMPLEKSİ - RANDEVU TAKİP SİSTEMİ ===")
    print("1. Randevu Ekle")
    print("2. Randevuları Listele")
    print("3. Randevu Ara")
    print("4. Randevu İptal Et")
    print("5. Randevu Tamamla")
    print("6. Gelir / Kâr Hesapla")
    print("0. Çıkış")


def calistir():
    randevular = verileri_yukle()
    while True:
        menu_goster()
        secim = input("Seçiminiz: ").strip()

        try:
            if secim == "1":
                randevu_ekle(randevular)
            elif secim == "2":
                randevulari_listele(randevular)
            elif secim == "3":
                randevu_ara(randevular)
            elif secim == "4":
                randevu_iptal_et(randevular)
            elif secim == "5":
                randevu_tamamla(randevular)
            elif secim == "6":
                gelir_kar_hesapla(randevular)
            elif secim == "0":
                verileri_kaydet(randevular)
                print("Veriler kaydedildi. Çıkış yapılıyor...")
                break
            else:
                print("Uyarı: Lütfen 0 ile 6 arasında geçerli bir değer girin.")
        except Exception as hata:
            print(f"Beklenmeyen bir hata oluştu: {hata}")


if __name__ == "__main__":
    calistir()
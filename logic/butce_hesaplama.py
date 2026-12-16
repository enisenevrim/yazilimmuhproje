def aylik_ozet_hesapla(islemler, yil_ay):
    """Belirtilen ay (örn: '2026-12') için toplam gelir, gider ve net bakiyeyi hesaplar."""
    toplam_gelir = 0.0
    toplam_gider = 0.0

    for islem in islemler:
        tarih = str(islem.get("tarih", ""))
        if tarih.startswith(yil_ay):
            tutar = float(islem.get("tutar", 0.0))
            tur = islem.get("tur", "")
            if tur == "gelir":
                toplam_gelir += tutar
            elif tur == "gider":
                toplam_gider += tutar

    net_bakiye = round(toplam_gelir - toplam_gider, 2)
    return {
        "toplam_gelir": round(toplam_gelir, 2),
        "toplam_gider": round(toplam_gider, 2),
        "net_bakiye": net_bakiye,
    }


def kategori_dagilimi(islemler, yil_ay):
    """Belirtilen aydaki giderlerin kategorilere göre tutarını ve yüzdelik dağılımını döndürür."""
    kategori_toplamlari = {}
    toplam_gider = 0.0

    for islem in islemler:
        tarih = str(islem.get("tarih", ""))
        if tarih.startswith(yil_ay) and islem.get("tur") == "gider":
            kategori = islem.get("kategori", "Diğer")
            tutar = float(islem.get("tutar", 0.0))
            kategori_toplamlari[kategori] = kategori_toplamlari.get(kategori, 0.0) + tutar
            toplam_gider += tutar

    sonuc = {}
    for kategori, tutar in kategori_toplamlari.items():
        yuzde = round((tutar / toplam_gider) * 100, 1) if toplam_gider > 0 else 0.0
        sonuc[kategori] = {
            "tutar": round(tutar, 2),
            "yuzde": yuzde,
        }

    return sonuc


def limit_durumu_kontrol(toplam_gider, aylik_limit):
    """Aylık giderin limite oranını hesaplar; %80'de sarı, %100'de kırmızı uyarı döndürür."""
    toplam_gider = float(toplam_gider)
    aylik_limit = float(aylik_limit)

    if aylik_limit <= 0:
        return {
            "oran": 0.0,
            "renk": "gri",
            "mesaj": "Aylık bütçe limiti belirlenmedi.",
        }

    oran = round((toplam_gider / aylik_limit) * 100, 1)

    if oran >= 100.0:
        return {
            "oran": oran,
            "renk": "kirmizi",
            "mesaj": f"DİKKAT: Aylık bütçe limitini aştınız! (%{oran})",
        }
    elif oran >= 80.0:
        return {
            "oran": oran,
            "renk": "sari",
            "mesaj": f"UYARI: Bütçe limitinin %80'ine ulaştınız! (%{oran})",
        }
    else:
        return {
            "oran": oran,
            "renk": "yesil",
            "mesaj": f"Bütçe durumu normal. (%{oran})",
        }


def rozetleri_kontrol_et(islemler, aylik_limit, yil_ay, hedefler=None):
    """Kullanıcının ilgili ayda 7 farklı neşeli rozeti kazanıp kazanmadığını kontrol eder."""
    ozet = aylik_ozet_hesapla(islemler, yil_ay)
    aylik_islemler = [i for i in islemler if str(i.get("tarih", "")).startswith(yil_ay)]
    hedefler = hedefler or []

    # 1. Disiplinli Bütçeci
    disiplinli = aylik_limit > 0 and 0 < ozet["toplam_gider"] <= aylik_limit

    # 2. Hedef Avcısı
    hedef_tamam = any(h.get("tamamlandi_mi") for h in hedefler)
    hedef_avcisi = hedef_tamam or (ozet["toplam_gelir"] > 0 and ozet["net_bakiye"] >= (ozet["toplam_gelir"] * 0.20))

    # 3. Düzenli Kayıtçı
    farkli_gunler = {str(i.get("tarih", "")) for i in aylik_islemler if i.get("tarih")}
    duzenli_kayitci = len(farkli_gunler) >= 5

    # 4. İlk Adım Ustası: En az 1 gelir ve 1 gider kaydı varsa
    gelir_var = any(i.get("tur") == "gelir" for i in islemler)
    gider_var = any(i.get("tur") == "gider" for i in islemler)
    ilk_adim = gelir_var and gider_var

    # 5. Kahve Bütçesi Koruyucusu: Eğlence harcaması 500 TL altındaysa (ve en az 1 gider varsa)
    eglence_gideri = sum(float(i.get("tutar", 0)) for i in aylik_islemler if i.get("tur") == "gider" and i.get("kategori") == "eglence")
    kahve_koruyucu = ozet["toplam_gider"] > 0 and eglence_gideri < 500.0

    # 6. Kumbara Kraliçesi: Hedeflerde biriken toplam para >= 5000 TL ise
    toplam_birikim = sum(float(h.get("birikmis_tutar", 0)) for h in hedefler)
    kumbara_kralicesi = toplam_birikim >= 5000.0

    # 7. Tasarruf Canavarı: Net bakiye toplam gelirin %50'sinden fazlaysa
    tasarruf_canavari = ozet["toplam_gelir"] > 0 and ozet["net_bakiye"] >= (ozet["toplam_gelir"] * 0.50)

    return {
        "Disiplinli Bütçeci": disiplinli,
        "Hedef Avcısı": hedef_avcisi,
        "Düzenli Kayıtçı": duzenli_kayitci,
        "İlk Adım Ustası": ilk_adim,
        "Kahve Bütçesi Koruyucusu": kahve_koruyucu,
        "Kumbara Kraliçesi": kumbara_kralicesi,
        "Tasarruf Canavarı": tasarruf_canavari,
    }
    


if __name__ == "__main__":
    ornek_islemler = [
        {"id": 1, "tur": "gelir", "kategori": "Maaş", "tutar": 10000.0, "tarih": "2026-12-01"},
        {"id": 2, "tur": "gider", "kategori": "Kira", "tutar": 5000.0, "tarih": "2026-12-02"},
        {"id": 3, "tur": "gider", "kategori": "Market", "tutar": 1500.0, "tarih": "2026-12-05"},
        {"id": 4, "tur": "gider", "kategori": "Fatura", "tutar": 800.0, "tarih": "2026-12-10"},
        {"id": 5, "tur": "gider", "kategori": "Ulaşım", "tutar": 700.0, "tarih": "2026-12-15"},
    ]

    ozet = aylik_ozet_hesapla(ornek_islemler, "2026-12")
    print("Aylık Özet:", ozet)
    print("Kategori Dağılımı:", kategori_dagilimi(ornek_islemler, "2026-12"))
    print("Limit Durumu (%80):", limit_durumu_kontrol(ozet["toplam_gider"], 10000.0))
    print("Rozetler:", rozetleri_kontrol_et(ornek_islemler, 10000.0, "2026-12"))

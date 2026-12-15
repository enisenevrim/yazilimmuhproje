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


def rozetleri_kontrol_et(islemler, aylik_limit, yil_ay):
    """Kullanıcının ilgili ayda 3 temel rozeti kazanıp kazanmadığını kontrol eder."""
    ozet = aylik_ozet_hesapla(islemler, yil_ay)
    aylik_islemler = [i for i in islemler if str(i.get("tarih", "")).startswith(yil_ay)]

    # 1. Disiplinli Bütçeci: Limit tanımlıysa ve ay içinde en az 1 gider olup limit aşılmadıysa
    disiplinli = aylik_limit > 0 and 0 < ozet["toplam_gider"] <= aylik_limit

    # 2. Hedef Avcısı: Gelir varsa ve net bakiye gelirin en az %20'si kadarsa
    hedef_avcisi = ozet["toplam_gelir"] > 0 and ozet["net_bakiye"] >= (ozet["toplam_gelir"] * 0.20)

    # 3. Düzenli Kayıtçı: Aynı ay içinde en az 5 farklı günde işlem kaydı girildiyse
    farkli_gunler = {

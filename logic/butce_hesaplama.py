from datetime import datetime


def aylik_ozet_hesapla(islemler, yil_ay):
  """Belirtilen ay (örn: '2026-11') için toplam gelir, gider ve net bakiyeyi hesaplar."""
  toplam_gelir = 0.0
  toplam_gider = 0.0

  for islem in islemler:
    if islem["tarih"].startswith(yil_ay):
      if islem["tur"] == "gelir":
        toplam_gelir += islem["tutar"]
      elif islem["tur"] == "gider":
        toplam_gider += islem["tutar"]

  net_bakiye = round(toplam_gelir - toplam_gider, 2)
  return {
      "toplam_gelir": round(toplam_gelir, 2),
      "toplam_gider": round(toplam_gider, 2),
      "net_bakiye": net_bakiye,
  }


def kategori_dagilimi(islemler, yil_ay):
  """Giderlerin kategorilere göre tutarını ve yüzdesini döndürür."""
  kategori_toplamlari = {}
  toplam_gider = 0.0

  for islem in islemler:
    if islem["tarih"].startswith(yil_ay) and islem["tur"] == "gider":
      kat = islem["kategori"]
      tutar = islem["tutar"]
      kategori_toplamlari[kat] = kategori_toplamlari.get(kat, 0.0) + tutar
      toplam_gider += tutar

  sonuc = {}
  for kat, tutar in kategori_toplamlari.items():
    yuzde = round((tutar / toplam_gider) * 100, 1) if toplam_gider > 0 else 0.0
    sonuc[kat] = {"tutar": round(tutar, 2), "yuzde": yuzde}
  return sonuc


def limit_durumu_kontrol(toplam_gider, aylik_limit):
  """Hocanın istediği %80 sarı, %100 kırmızı uyarı mantığını döndürür."""
  if aylik_limit <= 0:
    return {
        "oran": 0,
        "renk": "gri",
        "mesaj": "Aylık bütçe limiti belirlenmedi.",
    }

  oran = round((toplam_gider / aylik_limit) * 100, 1)

  if oran >= 100:
    return {
        "oran": oran,
        "renk": "kirmizi",
        "mesaj": f"DİKKAT: Aylık bütçe limitini aştınız! (%{oran})",
    }
  elif oran >= 80:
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
  """3 temel rozetin kazanılıp kazanılmadığını kontrol eder."""
  ozet = aylik_ozet_hesapla(islemler, yil_ay)
  aylik_islemler = [i for i in islemler if i["tarih"].startswith(yil_ay)]

  # 1. Disiplinli Bütçeci: Ay sonunda gider limitin altında kaldıysa (en az 1 gider varsa)
  disiplinli = aylik_limit > 0 and 0 < ozet["toplam_gider"] <= aylik_limit

  # 2. Hedef Avcısı: Gelir giderden en az %20 fazlaysa (tasarruf hedefi)
  hedef_avcisi = ozet["toplam_gelir"] > 0 and ozet["net_bakiye"] >= (
      ozet["toplam_gelir"] * 0.20
  )

  # 3. Düzenli Kayıtçı: Aynı ay içinde en az 5 farklı günde işlem kaydı girildiyse
  farkli_gunler = set(i["tarih"] for i in aylik_islemler)
  duzenli_kayitci = len(farkli_gunler) >= 5

  return {
      "Disiplinli Bütçeci": disiplinli,
      "Hedef Avcısı": hedef_avcisi,
      "Düzenli Kayıtçı": duzenli_kayitci,
  }


if __name__ == "__main__":
  ornek_islemler = [
      {
          "id": 1,
          "tur": "gelir",
          "kategori": "Maaş",
          "tutar": 10000.0,
          "tarih": "2026-11-01",
      },
      {
          "id": 2,
          "tur": "gider",
          "kategori": "Kira",
          "tutar": 8000.0,
          "tarih": "2026-11-05",
      },
  ]
  ozet = aylik_ozet_hesapla(ornek_islemler, "2026-11")
  print("Özet:", ozet)
  print("Limit Durumu (%80):", limit_durumu_kontrol(ozet["toplam_gider"],
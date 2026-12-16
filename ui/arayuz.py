import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

# Beyza (veri_yonetimi) ve Nezehat (butce_hesaplama) modülleri
try:
    from models import veri_yonetimi as vm
    VERI_MODULU_AKTIF = True
except (ImportError, AttributeError):
    VERI_MODULU_AKTIF = False

try:
    from logic import butce_hesaplama as bh
    MANTIK_MODULU_AKTIF = True
except (ImportError, AttributeError):
    MANTIK_MODULU_AKTIF = False

KATEGORI_GORUNUM_TO_KOD = {
    "Market": "market",
    "Ulaşım": "ulasim",
    "Fatura": "fatura",
    "Eğlence": "eglence",
    "Eğitim": "egitim",
    "Burs / Maaş": "burs_maas"
}
KATEGORI_KOD_TO_GORUNUM = {v: k for k, v in KATEGORI_GORUNUM_TO_KOD.items()}

# ==========================================
# PASTEL / GIRLY RENK PALETİ
# ==========================================
BG_ANA = "#FFF5F8"          # Pudra pembe arka plan
BG_KART = "#FFFFFF"         # Beyaz kart yüzeyi
BG_HEADER = "#AD1457"       # Koyu ahududu üst bar
PEMBE_ANA = "#E91E63"       # Canlı gül pembesi buton
PEMBE_ACIK = "#FCE4EC"      # Yumuşak pembe vurgu alanı
PEMBE_KENAR = "#F8BBD0"     # İnce pastel çerçeve
YAZI_KOYU = "#4A152C"       # Mürdüm-kahve ana metin
YAZI_SOLUK = "#8E5A70"      # Alt başlık metni


class BudgetTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Budget Tracker 🎀 Kişisel Bütçe & Tasarruf Asistanı")
        self.root.geometry("1060x730")
        self.root.configure(bg=BG_ANA)

        self.stilleri_ayarla()

        self.aktif_kullanici = None
        self.guncel_ay = datetime.now().strftime("%Y-%m")
        self.yedek_veriler = self.ornek_veri_olustur()
        self.giris_ekrani_olustur()

    def stilleri_ayarla(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TNotebook", background=BG_ANA, borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background=PEMBE_ACIK,
            foreground=YAZI_KOYU,
            padding=[18, 9],
            font=("Segoe UI", 10, "bold"),
            borderwidth=0
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", PEMBE_ANA)],
            foreground=[("selected", "#FFFFFF")]
        )

        style.configure(
            "Treeview",
            background="#FFFFFF",
            foreground=YAZI_KOYU,
            fieldbackground="#FFFFFF",
            rowheight=30,
            font=("Segoe UI", 9),
            borderwidth=0
        )
        style.configure(
            "Treeview.Heading",
            background=PEMBE_ACIK,
            foreground=BG_HEADER,
            font=("Segoe UI", 9, "bold"),
            relief="flat"
        )
        style.map("Treeview", background=[("selected", "#F8BBD0")], foreground=[("selected", YAZI_KOYU)])

        style.configure(
            "Pink.Horizontal.TProgressbar",
            troughcolor=PEMBE_ACIK,
            background=PEMBE_ANA,
            thickness=16,
            borderwidth=0
        )

    def ornek_veri_olustur(self):
        return {
            "kullanicilar": [
                {
                    "id": 1,
                    "kullanici_adi": "Enise Havva",
                    "eposta": "enise@mail.com",
                    "sifre": "123456",
                    "rozetler": []
                }
            ],
            "islemler": [
                {"id": 1, "kullanici_id": 1, "tur": "gelir", "tutar": 5000.00, "kategori": "burs_maas", "tarih": f"{self.guncel_ay}-01", "aciklama": "KYK Bursu"},
                {"id": 2, "kullanici_id": 1, "tur": "gider", "tutar": 850.00, "kategori": "market", "tarih": f"{self.guncel_ay}-10", "aciklama": "Haftalık mutfak"},
                {"id": 3, "kullanici_id": 1, "tur": "gider", "tutar": 820.00, "kategori": "eglence", "tarih": f"{self.guncel_ay}-15", "aciklama": "Kahve & sinema"}
            ],
            "limitler": [
                {"kullanici_id": 1, "kategori": "market", "ay": self.guncel_ay, "limit_tutari": 1500.00},
                {"kullanici_id": 1, "kategori": "eglence", "ay": self.guncel_ay, "limit_tutari": 1000.00}
            ],
            "hedefler": [
                {"id": 1, "kullanici_id": 1, "baslik": "Yeni MacBook / Laptop", "hedef_tutar": 25000.00, "birikmis_tutar": 7500.00, "tamamlandi_mi": False}
            ]
        }

    def ekrani_temizle(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    # ==========================================
    # 1. GİRİŞ VE KAYIT EKRANI
    # ==========================================
    def giris_ekrani_olustur(self):
        self.ekrani_temizle()
        cerceve = tk.Frame(
            self.root, bg=BG_KART, padx=45, pady=40,
            highlightbackground=PEMBE_KENAR, highlightthickness=2
        )
        cerceve.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(cerceve, text="🎀 Budget Tracker", font=("Segoe UI", 22, "bold"), bg=BG_KART, fg=BG_HEADER).pack(pady=(0, 4))
        tk.Label(cerceve, text="Kişisel Bütçe & Harcama Planlayıcın", font=("Segoe UI", 10), bg=BG_KART, fg=YAZI_SOLUK).pack(pady=(0, 22))

        tk.Label(cerceve, text="Kullanıcı Adı (Kayıt İçin):", bg=BG_KART, fg=YAZI_KOYU, font=("Segoe UI", 9, "bold"), anchor="w").pack(fill="x")
        self.ent_ad = ttk.Entry(cerceve, width=36, font=("Segoe UI", 10))
        self.ent_ad.pack(pady=(3, 12))

        tk.Label(cerceve, text="E-posta:", bg=BG_KART, fg=YAZI_KOYU, font=("Segoe UI", 9, "bold"), anchor="w").pack(fill="x")
        self.ent_eposta = ttk.Entry(cerceve, width=36, font=("Segoe UI", 10))
        self.ent_eposta.insert(0, "enise@mail.com")
        self.ent_eposta.pack(pady=(3, 12))

        tk.Label(cerceve, text="Şifre (En az 6 karakter):", bg=BG_KART, fg=YAZI_KOYU, font=("Segoe UI", 9, "bold"), anchor="w").pack(fill="x")
        self.ent_sifre = ttk.Entry(cerceve, width=36, show="•", font=("Segoe UI", 10))
        self.ent_sifre.insert(0, "123456")
        self.ent_sifre.pack(pady=(3, 24))

        btn_frame = tk.Frame(cerceve, bg=BG_KART)
        btn_frame.pack(fill="x")

        tk.Button(
            btn_frame, text="Giriş Yap ✨", bg=PEMBE_ANA, fg="white",
            activebackground=BG_HEADER, activeforeground="white",
            font=("Segoe UI", 10, "bold"), relief="flat", padx=16, pady=8, cursor="hand2",
            command=self.giris_yap_tiklandi
        ).pack(side="left", expand=True, fill="x", padx=(0, 6))

        tk.Button(
            btn_frame, text="Kayıt Ol 🌸", bg=PEMBE_ACIK, fg=BG_HEADER,
            activebackground=PEMBE_KENAR, activeforeground=YAZI_KOYU,
            font=("Segoe UI", 10, "bold"), relief="flat", padx=16, pady=8, cursor="hand2",
            command=self.kayit_ol_tiklandi
        ).pack(side="right", expand=True, fill="x", padx=(6, 0))

    def giris_yap_tiklandi(self):
        eposta = self.ent_eposta.get().strip()
        sifre = self.ent_sifre.get().strip()

        if VERI_MODULU_AKTIF and hasattr(vm, "kullanici_giris"):
            basarili, kullanici, mesaj = vm.kullanici_giris(eposta, sifre)
            if basarili:
                self.aktif_kullanici = kullanici
                self.ana_ekran_olustur()
            else:
                messagebox.showerror("Giriş Hatası", mesaj)
        else:
            for k in self.yedek_veriler["kullanicilar"]:
                if k["eposta"] == eposta and k["sifre"] == sifre:
                    self.aktif_kullanici = k
                    self.ana_ekran_olustur()
                    return
            messagebox.showerror("Giriş Hatası", "Hatalı e-posta veya şifre!")

    def kayit_ol_tiklandi(self):
        ad = self.ent_ad.get().strip()
        eposta = self.ent_eposta.get().strip()
        sifre = self.ent_sifre.get().strip()

        if VERI_MODULU_AKTIF and hasattr(vm, "kullanici_kaydet"):
            basarili, kullanici, mesaj = vm.kullanici_kaydet(ad, eposta, sifre)
            if basarili:
                messagebox.showinfo("Hoş Geldin 🌸", mesaj)
            else:
                messagebox.showerror("Kayıt Hatası", mesaj)
        else:
            if not ad or not eposta or len(sifre) < 6:
                messagebox.showwarning("Eksik Bilgi", "Tüm alanları doldurun ve şifreyi en az 6 karakter girin.")
                return
            if any(k["eposta"] == eposta for k in self.yedek_veriler["kullanicilar"]):
                messagebox.showerror("Kayıt Hatası", "Bu e-posta zaten kayıtlı.")
                return
            yeni_id = max([k["id"] for k in self.yedek_veriler["kullanicilar"]], default=0) + 1
            self.yedek_veriler["kullanicilar"].append({"id": yeni_id, "kullanici_adi": ad, "eposta": eposta, "sifre": sifre, "rozetler": []})
            messagebox.showinfo("Hoş Geldin 🌸", "Kayıt tamamlandı! Şimdi giriş yapabilirsin.")

    def cikis_yap_tiklandi(self):
        if VERI_MODULU_AKTIF and hasattr(vm, "kullanici_cikis"):
            vm.kullanici_cikis(self.aktif_kullanici)
        self.aktif_kullanici = None
        self.giris_ekrani_olustur()

    # ==========================================
    # 2. ANA KONTROL PANELİ (DASHBOARD)
    # ==========================================
    def ana_ekran_olustur(self):
        self.ekrani_temizle()

        ust_bar = tk.Frame(self.root, bg=BG_HEADER, height=68, padx=24)
        ust_bar.pack(fill="x")

        tk.Label(
            ust_bar, text=f"🎀 Hoş Geldin, {self.aktif_kullanici['kullanici_adi']}",
            font=("Segoe UI", 13, "bold"), bg=BG_HEADER, fg="white"
        ).pack(side="left", pady=18)

        bakiye_kutu = tk.Frame(ust_bar, bg=PEMBE_ACIK, padx=14, pady=5)
        bakiye_kutu.pack(side="left", padx=35, pady=14)
        self.lbl_bakiye = tk.Label(
            bakiye_kutu, text="Güncel Bakiye: 0.00 TL",
            font=("Segoe UI", 11, "bold"), bg=PEMBE_ACIK, fg=BG_HEADER
        )
        self.lbl_bakiye.pack()

        tk.Button(
            ust_bar, text="Çıkış Yap", bg="#FFFFFF", fg=BG_HEADER,
            font=("Segoe UI", 9, "bold"), relief="flat", padx=12, pady=5, cursor="hand2",
            command=self.cikis_yap_tiklandi
        ).pack(side="right", pady=18)

        self.uyari_alani = tk.Frame(self.root, bg=BG_ANA, padx=24, pady=4)
        self.uyari_alani.pack(fill="x")

        sekmeler = ttk.Notebook(self.root)
        sekmeler.pack(fill="both", expand=True, padx=24, pady=(6, 20))

        self.sekme_islemler = tk.Frame(sekmeler, bg=BG_KART, padx=18, pady=18)
        self.sekme_butce = tk.Frame(sekmeler, bg=BG_KART, padx=18, pady=18)
        self.sekme_hedefler = tk.Frame(sekmeler, bg=BG_KART, padx=18, pady=18)

        sekmeler.add(self.sekme_islemler, text="  ✨ Gelir / Gider İşlemleri  ")
        sekmeler.add(self.sekme_butce, text="  📊 Bütçe Limitleri & Özet  ")
        sekmeler.add(self.sekme_hedefler, text="  🎯 Tasarruf & Rozetler  ")

        self.islemler_sekmesini_doldur()
        self.butce_sekmesini_doldur()
        self.hedefler_sekmesini_doldur()
        self.ekrani_guncelle()

    # ==========================================
    # SEKME 1: İŞLEM EKLEME, SİLME VE FİLTRELEME
    # ==========================================
    def islemler_sekmesini_doldur(self):
        form = tk.LabelFrame(
            self.sekme_islemler, text=" Yeni İşlem Ekle ", bg=BG_KART, fg=BG_HEADER,
            font=("Segoe UI", 10, "bold"), padx=12, pady=12
        )
        form.pack(fill="x", pady=(0, 12))

        tk.Label(form, text="Tür:", bg=BG_KART, fg=YAZI_KOYU).grid(row=0, column=0, padx=5)
        self.cmb_tur = ttk.Combobox(form, values=["gider", "gelir"], width=9, state="readonly")
        self.cmb_tur.set("gider")
        self.cmb_tur.grid(row=0, column=1, padx=5)

        tk.Label(form, text="Tutar (TL):", bg=BG_KART, fg=YAZI_KOYU).grid(row=0, column=2, padx=5)
        self.ent_tutar = ttk.Entry(form, width=11)
        self.ent_tutar.grid(row=0, column=3, padx=5)

        tk.Label(form, text="Kategori:", bg=BG_KART, fg=YAZI_KOYU).grid(row=0, column=4, padx=5)
        self.cmb_kategori = ttk.Combobox(form, values=list(KATEGORI_GORUNUM_TO_KOD.keys()), width=14, state="readonly")
        self.cmb_kategori.set("Market")
        self.cmb_kategori.grid(row=0, column=5, padx=5)

        tk.Label(form, text="Açıklama:", bg=BG_KART, fg=YAZI_KOYU).grid(row=0, column=6, padx=5)
        self.ent_aciklama = ttk.Entry(form, width=22)
        self.ent_aciklama.grid(row=0, column=7, padx=5)

        tk.Button(
            form, text="+ Ekle ✨", bg=PEMBE_ANA, fg="white",
            font=("Segoe UI", 9, "bold"), relief="flat", width=11, pady=4, cursor="hand2",
            command=self.islem_ekle_tiklandi
        ).grid(row=0, column=8, padx=10)

        filtre_bar = tk.Frame(self.sekme_islemler, bg=BG_KART, pady=6)
        filtre_bar.pack(fill="x")
        tk.Label(filtre_bar, text="Kategoriye Göre Filtrele:", bg=BG_KART, fg=YAZI_KOYU, font=("Segoe UI", 9, "bold")).pack(side="left")
        self.cmb_filtre_kat = ttk.Combobox(filtre_bar, values=["Tümü"] + list(KATEGORI_GORUNUM_TO_KOD.keys()), width=15, state="readonly")
        self.cmb_filtre_kat.set("Tümü")
        self.cmb_filtre_kat.pack(side="left", padx=8)
        self.cmb_filtre_kat.bind("<<ComboboxSelected>>", lambda e: self.ekrani_guncelle())

        kolonlar = ("id", "tarih", "tur", "kategori", "tutar", "aciklama")
        self.tablo = ttk.Treeview(self.sekme_islemler, columns=kolonlar, show="headings", height=11)
        for kol, baslik in zip(kolonlar, ["ID", "Tarih", "Tür", "Kategori", "Tutar (TL)", "Açıklama"]):
            self.tablo.heading(kol, text=baslik)
            self.tablo.column(kol, width=110 if kol != "aciklama" else 240, anchor="center")
        self.tablo.pack(fill="both", expand=True)

        self.lbl_bos_liste = tk.Label(self.sekme_islemler, text="", bg=BG_KART, fg=YAZI_SOLUK, font=("Segoe UI", 10, "italic"))
        self.lbl_bos_liste.pack(pady=4)

        tk.Button(
            self.sekme_islemler, text="Seçili İşlemi Sil 🗑️", bg="#C2185B", fg="white",
            font=("Segoe UI", 9, "bold"), relief="flat", padx=12, pady=5, cursor="hand2",
            command=self.islem_sil_tiklandi
        ).pack(anchor="e", pady=5)

    def islem_ekle_tiklandi(self):
        tur = self.cmb_tur.get()
        tutar_metni = self.ent_tutar.get().strip()
        kat_kodu = KATEGORI_GORUNUM_TO_KOD[self.cmb_kategori.get()]
        aciklama = self.ent_aciklama.get().strip()
        kid = self.aktif_kullanici["id"]

        if VERI_MODULU_AKTIF and hasattr(vm, "islem_ekle"):
            basarili, _, mesaj = vm.islem_ekle(kid, tur, tutar_metni, kat_kodu, aciklama=aciklama)
            if not basarili:
                messagebox.showerror("Hata", mesaj)
                return
        else:
            try:
                tutar = round(float(tutar_metni.replace(",", ".")), 2)
                if tutar <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Hata", "Tutar sıfırdan büyük olmalıdır!")
                return
            yeni_id = max([i["id"] for i in self.yedek_veriler["islemler"]], default=0) + 1
            self.yedek_veriler["islemler"].append({
                "id": yeni_id, "kullanici_id": kid, "tur": tur, "tutar": tutar,
                "kategori": kat_kodu, "tarih": datetime.now().strftime("%Y-%m-%d"), "aciklama": aciklama or "-"
            })

        self.ent_tutar.delete(0, tk.END)
        self.ent_aciklama.delete(0, tk.END)
        self.ekrani_guncelle()

    def islem_sil_tiklandi(self):
        secili = self.tablo.selection()
        if not secili:
            messagebox.showwarning("Seçim Yok", "Silmek için tablodan bir işlem seçin.")
            return
        islem_id = int(self.tablo.item(secili[0])["values"][0])
        kid = self.aktif_kullanici["id"]

        if VERI_MODULU_AKTIF and hasattr(vm, "islem_sil"):
            basarili, mesaj = vm.islem_sil(kid, islem_id)
            if not basarili:
                messagebox.showerror("Hata", mesaj)
                return
        else:
            self.yedek_veriler["islemler"] = [i for i in self.yedek_veriler["islemler"] if i["id"] != islem_id]

        self.ekrani_guncelle()

    # ==========================================
    # SEKME 2: BÜTÇE LİMİTLERİ VE ÖZET
    # ==========================================
    def butce_sekmesini_doldur(self):
        sol = tk.LabelFrame(
            self.sekme_butce, text=f" Kategori Limiti Belirle ({self.guncel_ay}) ",
            bg=BG_KART, fg=BG_HEADER, font=("Segoe UI", 10, "bold"), padx=16, pady=16
        )
        sol.pack(side="left", fill="both", expand=True, padx=(0, 10))

        tk.Label(sol, text="Kategori:", bg=BG_KART, fg=YAZI_KOYU).pack(anchor="w")
        gider_kategorileri = [k for k in KATEGORI_GORUNUM_TO_KOD.keys() if k != "Burs / Maaş"]
        self.cmb_limit_kat = ttk.Combobox(sol, values=gider_kategorileri, state="readonly")
        self.cmb_limit_kat.set("Market")
        self.cmb_limit_kat.pack(fill="x", pady=(3, 12))

        tk.Label(sol, text="Aylık Limit Tutarı (TL):", bg=BG_KART, fg=YAZI_KOYU).pack(anchor="w")
        self.ent_limit_tutar = ttk.Entry(sol)
        self.ent_limit_tutar.pack(fill="x", pady=(3, 14))

        tk.Button(
            sol, text="Limiti Kaydet / Güncelle 🌸", bg=PEMBE_ANA, fg="white",
            font=("Segoe UI", 9, "bold"), relief="flat", pady=6, cursor="hand2",
            command=self.limit_guncelle_tiklandi
        ).pack(fill="x")

        self.lbl_limit_listesi = tk.Label(sol, text="", bg=BG_KART, fg=YAZI_KOYU, justify="left", font=("Segoe UI", 10))
        self.lbl_limit_listesi.pack(anchor="w", pady=16)

        sag = tk.LabelFrame(
            self.sekme_butce, text=f" Aylık Özet & Kategori Dağılımı ({self.guncel_ay}) ",
            bg=BG_KART, fg=BG_HEADER, font=("Segoe UI", 10, "bold"), padx=16, pady=16
        )
        sag.pack(side="right", fill="both", expand=True, padx=(10, 0))

        self.lbl_aylik_ozet = tk.Label(sag, text="", bg=BG_KART, fg=YAZI_KOYU, justify="left", font=("Segoe UI", 11))
        self.lbl_aylik_ozet.pack(anchor="w")

    def limit_guncelle_tiklandi(self):
        kat_kodu = KATEGORI_GORUNUM_TO_KOD[self.cmb_limit_kat.get()]
        tutar_metni = self.ent_limit_tutar.get().strip()
        kid = self.aktif_kullanici["id"]

        if VERI_MODULU_AKTIF and hasattr(vm, "limit_belirle"):
            basarili, _, mesaj = vm.limit_belirle(kid, kat_kodu, tutar_metni, self.guncel_ay)
            if not basarili:
                messagebox.showerror("Hata", mesaj)
                return
        else:
            try:
                yeni_limit = round(float(tutar_metni.replace(",", ".")), 2)
                if yeni_limit <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Hata", "Limit tutarı pozitif olmalıdır.")
                return
            for l in self.yedek_veriler["limitler"]:
                if l["kullanici_id"] == kid and l["kategori"] == kat_kodu and l["ay"] == self.guncel_ay:
                    l["limit_tutari"] = yeni_limit
                    break
            else:
                self.yedek_veriler["limitler"].append({"kullanici_id": kid, "kategori": kat_kodu, "ay": self.guncel_ay, "limit_tutari": yeni_limit})

        self.ent_limit_tutar.delete(0, tk.END)
        self.ekrani_guncelle()

    # ==========================================
    # SEKME 3: TASARRUF HEDEFLERİ VE ROZETLER
    # ==========================================
    def hedefler_sekmesini_doldur(self):
        ust = tk.LabelFrame(
            self.sekme_hedefler, text=" 🎯 Tasarruf Hedeflerim ",
            bg=BG_KART, fg=BG_HEADER, font=("Segoe UI", 10, "bold"), padx=16, pady=16
        )
        ust.pack(fill="x", pady=(0, 15))

        hedef_form = tk.Frame(ust, bg=BG_KART)
        hedef_form.pack(fill="x", pady=(0, 12))
        tk.Label(hedef_form, text="Hedef Başlığı:", bg=BG_KART, fg=YAZI_KOYU).pack(side="left")
        self.ent_hedef_baslik = ttk.Entry(hedef_form, width=24)
        self.ent_hedef_baslik.pack(side="left", padx=6)
        tk.Label(hedef_form, text="Hedef Tutar (TL):", bg=BG_KART, fg=YAZI_KOYU).pack(side="left")
        self.ent_hedef_tutar = ttk.Entry(hedef_form, width=12)
        self.ent_hedef_tutar.pack(side="left", padx=6)
        tk.Button(
            hedef_form, text="+ Hedef Oluştur ✨", bg=PEMBE_ANA, fg="white",
            font=("Segoe UI", 9, "bold"), relief="flat", padx=12, pady=4, cursor="hand2",
            command=self.hedef_ekle_tiklandi
        ).pack(side="left", padx=8)

        self.hedef_cercevesi = tk.Frame(ust, bg=BG_KART)
        self.hedef_cercevesi.pack(fill="x")

        alt = tk.LabelFrame(
            self.sekme_hedefler, text=" 🏆 Kazanılan Rozetlerim ",
            bg=BG_KART, fg=BG_HEADER, font=("Segoe UI", 10, "bold"), padx=16, pady=16
        )
        alt.pack(fill="both", expand=True)

        self.lbl_rozetler = tk.Label(alt, text="", bg=BG_KART, font=("Segoe UI", 11, "bold"), fg=BG_HEADER, justify="left")
        self.lbl_rozetler.pack(anchor="w")

    def hedef_ekle_tiklandi(self):
        baslik = self.ent_hedef_baslik.get().strip()
        tutar_metni = self.ent_hedef_tutar.get().strip()
        kid = self.aktif_kullanici["id"]

        if VERI_MODULU_AKTIF and hasattr(vm, "hedef_olustur"):
            basarili, _, mesaj = vm.hedef_olustur(kid, baslik, tutar_metni)
            if not basarili:
                messagebox.showerror("Hata", mesaj)
                return
        else:
            try:
                tutar = round(float(tutar_metni.replace(",", ".")), 2)
                if not baslik or tutar <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Hata", "Geçerli bir hedef başlığı ve pozitif tutar girin.")
                return
            yeni_id = max([h["id"] for h in self.yedek_veriler["hedefler"]], default=0) + 1
            self.yedek_veriler["hedefler"].append({
                "id": yeni_id, "kullanici_id": kid, "baslik": baslik,
                "hedef_tutar": tutar, "birikmis_tutar": 0.00, "tamamlandi_mi": False
            })

        self.ent_hedef_baslik.delete(0, tk.END)
        self.ent_hedef_tutar.delete(0, tk.END)
        self.ekrani_guncelle()

    def hedefe_para_ekle_tiklandi(self, hedef_id, tutar_kutusu):
        tutar_metni = tutar_kutusu.get().strip()
        if not tutar_metni:
            messagebox.showwarning("Eksik Bilgi", "Lütfen ayırmak istediğiniz tutarı girin.")
            return

        kid = self.aktif_kullanici["id"]
        if VERI_MODULU_AKTIF and hasattr(vm, "hedefe_para_ayir"):
            basarili, hedef, mesaj = vm.hedefe_para_ayir(kid, hedef_id, tutar_metni)
            if not basarili:
                messagebox.showerror("Hata", mesaj)
                return
            if hedef and hedef.get("tamamlandi_mi"):
                messagebox.showinfo("Tebrikler 🎀", f"'{hedef['baslik']}' hedefine ulaştın ve 'Hedef Avcısı' rozetini kazandın!")
        else:
            try:
                miktar = round(float(tutar_metni.replace(",", ".")), 2)
                if miktar <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Geçersiz Tutar", "Tutar sıfırdan büyük sayısal bir değer olmalıdır!")
                return

            for h in self.yedek_veriler["hedefler"]:
                if h["id"] == hedef_id and not h["tamamlandi_mi"]:
                    h["birikmis_tutar"] = round(h["birikmis_tutar"] + miktar, 2)
                    if h["birikmis_tutar"] >= h["hedef_tutar"]:
                        h["tamamlandi_mi"] = True
                        if "Hedef Avcısı" not in self.aktif_kullanici["rozetler"]:
                            self.aktif_kullanici["rozetler"].append("Hedef Avcısı")
                            messagebox.showinfo("Tebrikler 🎀", f"'{h['baslik']}' hedefine ulaştın ve 'Hedef Avcısı' rozetini kazandın!")
                    break
        self.ekrani_guncelle()

    # ==========================================
    # TÜM EKRANI GÜNCELLEME (Beyza + Nezehat Entegrasyonu)
    # ==========================================
    def ekrani_guncelle(self):
        kid = self.aktif_kullanici["id"]

        if VERI_MODULU_AKTIF and hasattr(vm, "islemleri_listele"):
            tum_islemler, _ = vm.islemleri_listele(kid)
            limitler = vm.limitleri_listele(kid, self.guncel_ay)
            hedefler = vm.hedefleri_listele(kid)
        else:
            tum_islemler = [i for i in self.yedek_veriler["islemler"] if i["kullanici_id"] == kid]
            limitler = [l for l in self.yedek_veriler["limitler"] if l["kullanici_id"] == kid and l["ay"] == self.guncel_ay]
            hedefler = [h for h in self.yedek_veriler["hedefler"] if h["kullanici_id"] == kid]

        for satir in self.tablo.get_children():
            self.tablo.delete(satir)

        secili_filtre = self.cmb_filtre_kat.get()
        gosterilecek = [
            i for i in tum_islemler
            if secili_filtre == "Tümü" or i["kategori"] == KATEGORI_GORUNUM_TO_KOD[secili_filtre]
        ]

        if not gosterilecek:
            self.lbl_bos_liste.config(text="Henüz kayıtlı işleminiz yok.")
        else:
            self.lbl_bos_liste.config(text="")
            for i in sorted(gosterilecek, key=lambda x: x["tarih"], reverse=True):
                kat_gorunum = KATEGORI_KOD_TO_GORUNUM.get(i["kategori"], i["kategori"])
                self.tablo.insert("", tk.END, values=(i["id"], i["tarih"], i["tur"].upper(), kat_gorunum, f"{i['tutar']:.2f}", i.get("aciklama") or "-"))

        if MANTIK_MODULU_AKTIF and hasattr(bh, "aylik_ozet_hesapla"):
            ozet = bh.aylik_ozet_hesapla(tum_islemler, self.guncel_ay)
            toplam_gelir = ozet["toplam_gelir"]
            toplam_gider = ozet["toplam_gider"]
            kalan = ozet["net_bakiye"]
            dagilim = bh.kategori_dagilimi(tum_islemler, self.guncel_ay)
        else:
            aylik = [i for i in tum_islemler if str(i["tarih"]).startswith(self.guncel_ay)]
            toplam_gelir = sum(i["tutar"] for i in aylik if i["tur"] == "gelir")
            toplam_gider = sum(i["tutar"] for i in aylik if i["tur"] == "gider")
            kalan = toplam_gelir - toplam_gider
            dagilim = {}
            for k in set(i["kategori"] for i in aylik if i["tur"] == "gider"):
                kt = sum(i["tutar"] for i in aylik if i["tur"] == "gider" and i["kategori"] == k)
                dagilim[k] = {"tutar": kt, "yuzde": round((kt / toplam_gider) * 100, 1) if toplam_gider > 0 else 0.0}

        self.lbl_bakiye.config(text=f"💰 Güncel Bakiye: {kalan:.2f} TL")

        dagilim_metni = "\nKategori Harcama Dağılımı:\n"
        if dagilim:
            for k, bilgi in dagilim.items():
                kat_adi = KATEGORI_KOD_TO_GORUNUM.get(k, k)
                dagilim_metni += f"• {kat_adi}: {bilgi['tutar']:.2f} TL (%{bilgi['yuzde']:.1f})\n"
        else:
            dagilim_metni += "• Bu ay henüz gider kaydı bulunmuyor.\n"

        self.lbl_aylik_ozet.config(
            text=f"Toplam Gelir: {toplam_gelir:.2f} TL\n"
                 f"Toplam Gider: {toplam_gider:.2f} TL\n"
                 f"Kalan Bakiye: {kalan:.2f} TL\n"
                 f"{dagilim_metni}"
        )

        for w in self.uyari_alani.winfo_children():
            w.destroy()

        aylik_islemler = [i for i in tum_islemler if str(i["tarih"]).startswith(self.guncel_ay)]
        limit_metni = f"{self.guncel_ay} Dönemi Limitleri:\n"

        for lim in limitler:
            kat_kodu = lim["kategori"]
            kat_adi = KATEGORI_KOD_TO_GORUNUM.get(kat_kodu, kat_kodu)
            limit_tutari = lim["limit_tutari"]
            harcanan = sum(i["tutar"] for i in aylik_islemler if i["tur"] == "gider" and i["kategori"] == kat_kodu)

            limit_metni += f"• {kat_adi}: {harcanan:.2f} / {limit_tutari:.2f} TL\n"

            if MANTIK_MODULU_AKTIF and hasattr(bh, "limit_durumu_kontrol"):
                durum = bh.limit_durumu_kontrol(harcanan, limit_tutari)
                if durum["renk"] == "kirmizi":
                    tk.Label(
                        self.uyari_alani,
                        text=f"🚨 {kat_adi}: {durum['mesaj']}",
                        bg="#D32F2F", fg="white", font=("Segoe UI", 9, "bold"), padx=12, pady=5
                    ).pack(fill="x", pady=2)
                elif durum["renk"] == "sari":
                    tk.Label(
                        self.uyari_alani,
                        text=f"⚠️ {kat_adi}: {durum['mesaj']}",
                        bg="#FBC02D", fg="#3E2723", font=("Segoe UI", 9, "bold"), padx=12, pady=5
                    ).pack(fill="x", pady=2)
            else:
                if harcanan > limit_tutari:
                    tk.Label(self.uyari_alani, text=f"🚨 KIRMIZI UYARI: {kat_adi} limiti aşıldı!", bg="#D32F2F", fg="white", font=("Segoe UI", 9, "bold"), padx=12, pady=5).pack(fill="x", pady=2)
                elif harcanan >= limit_tutari * 0.80:
                    tk.Label(self.uyari_alani, text=f"⚠️ SARI UYARI: {kat_adi} limitin %80'ine ulaştı!", bg="#FBC02D", fg="#3E2723", font=("Segoe UI", 9, "bold"), padx=12, pady=5).pack(fill="x", pady=2)

        self.lbl_limit_listesi.config(text=limit_metni)

        for w in self.hedef_cercevesi.winfo_children():
            w.destroy()

        for h in hedefler:
            satir_frame = tk.Frame(self.hedef_cercevesi, bg=BG_KART)
            satir_frame.pack(fill="x", pady=6)

            oran = min(100, (h["birikmis_tutar"] / h["hedef_tutar"]) * 100)
            durum = " ✨ [TAMAMLANDI]" if h["tamamlandi_mi"] else ""
            tk.Label(
                satir_frame,
                text=f"{h['baslik']}{durum} — {h['birikmis_tutar']:.2f} / {h['hedef_tutar']:.2f} TL (%{oran:.1f})",
                bg=BG_KART, fg=YAZI_KOYU, font=("Segoe UI", 10, "bold")
            ).pack(anchor="w")

            alt_satir = tk.Frame(satir_frame, bg=BG_KART)
            alt_satir.pack(fill="x", pady=3)
            bar = ttk.Progressbar(alt_satir, style="Pink.Horizontal.TProgressbar", length=360, mode="determinate", value=oran)
            bar.pack(side="left")

            if not h["tamamlandi_mi"]:
                tk.Label(alt_satir, text="Tutar (TL):", bg=BG_KART, fg=YAZI_SOLUK, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(12, 4))
                ent_miktar = ttk.Entry(alt_satir, width=10)
                ent_miktar.pack(side="left")

                tk.Button(
                    alt_satir, text="+ Para Ayır 🎀", bg=PEMBE_ACIK, fg=BG_HEADER,
                    font=("Segoe UI", 8, "bold"), relief="flat", padx=10, pady=3, cursor="hand2",
                    command=lambda hid=h["id"], kutu=ent_miktar: self.hedefe_para_ekle_tiklandi(hid, kutu)
                ).pack(side="left", padx=8)

        toplam_limit = sum(l["limit_tutari"] for l in limitler)
        if MANTIK_MODULU_AKTIF and hasattr(bh, "rozetleri_kontrol_et"):
            try:
                rozet_durumu = bh.rozetleri_kontrol_et(tum_islemler, toplam_limit, self.guncel_ay, hedefler)
            except TypeError:
                rozet_durumu = bh.rozetleri_kontrol_et(tum_islemler, toplam_limit, self.guncel_ay)

            for rozet_adi, kazanildi in rozet_durumu.items():
                if kazanildi and VERI_MODULU_AKTIF and hasattr(vm, "rozet_ekle"):
                    vm.rozet_ekle(kid, rozet_adi)

        if VERI_MODULU_AKTIF and hasattr(vm, "kullanici_rozetlerini_getir"):
            rozetler = vm.kullanici_rozetlerini_getir(kid)
        else:
            rozetler = self.aktif_kullanici.get("rozetler", [])

        rozet_rehberi = [
            ("Disiplinli Bütçeci", "Tebrikler, bu ay sıkı birikimci! Bütçe limitlerini hiç aşmadan tamamladın."),
            ("Hedef Avcısı", "Vurdu gol oldu! İlk tasarruf hedefini tamamladın veya gelirinin %20'sini biriktirdin."),
            ("Düzenli Kayıtçı", "Disiplin kraliçesi! Farklı günlerde üşenmeden düzenli gelir/gider kaydı girdin."),
            ("İlk Adım Ustası", "Bütçe yolculuğuna resmen başladın! İlk gelir ve gider kayıtlarını girdin."),
            ("Kahve Bütçesi Koruyucusu", "Dışarıda eğlence/kahve harcamalarını 500 TL altında tuttun, cüzdanın mutlu!"),
            ("Kumbara Kraliçesi", "Tasarruf hedeflerinde toplam 5.000 TL ve üzeri birikim yaptın, helal olsun!"),
            ("Tasarruf Canavarı", "Bu ay gelirinin yarısından fazlasını (%50+) harcamayıp cebinde tuttun!")
        ]

        satirlar = []
        for ad, aciklama in rozet_rehberi:
            if ad in rozetler:
                satirlar.append(f"🏆 [KAZANILDI] {ad} ✨ — {aciklama}")
            else:
                satirlar.append(f"🔒 [KİLİTLİ] {ad} — ({aciklama})")

        self.lbl_rozetler.config(text="\n\n".join(satirlar))
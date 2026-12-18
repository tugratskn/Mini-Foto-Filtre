import os
import tkinter as tk
from tkinter import filedialog, messagebox
import numpy as np
from PIL import Image, ImageTk

from src.core import islemler as F


# Renk paleti (koyu tema)
ARKA_PLAN = "#16212e"
BUTON_BG = "#223040"
BUTON_FG = "#e6eef5"
VURGU_BG = "#2c6693"
GIRIS_BG = "#0f1720"
METIN_IKINCIL = "#9fb3c8"


class Uygulama:
    def __init__(self, kok: tk.Tk) -> None:
        self.kok = kok
        self.kok.title("Mini Foto Filtre")
        self.kok.configure(bg=ARKA_PLAN)
        self.kok.resizable(False, False)

        self.orijinal: np.ndarray | None = None
        self.taban: np.ndarray | None = None
        self.dizi: np.ndarray | None = None
        self.tk_resim: ImageTk.PhotoImage | None = None

        self._arayuzu_kur()
        self._ornek_yukle()

    def _arayuzu_kur(self) -> None:
        # 1) Görüntü alanı
        self.resim_etiketi = tk.Label(
            self.kok, bg="#0d131a", bd=1, relief="solid"
        )
        self.resim_etiketi.pack(padx=14, pady=(14, 10))

        # 2) Üst çubuk: Aç · Sıfırla · Döndür · Aynala · Kaydet
        self._buton_cubugu([
            ("📂 Aç", self.ac),
            ("↩ Sıfırla", self.sifirla),
            ("↻ Döndür", lambda: self.uygula(F.dondur)),
            ("⇄ Aynala", lambda: self.uygula(F.aynala)),
            ("💾 Kaydet", self.kaydet),
        ])

        # 3) Filtre satırı 1
        self._buton_cubugu([
            ("Gri", lambda: self.uygula(F.gri)),
            ("Parlak +", lambda: self.uygula(lambda d: F.parlaklik(d, 40))),
            ("Karart –", lambda: self.uygula(lambda d: F.parlaklik(d, -40))),
            ("Negatif", lambda: self.uygula(F.negatif)),
        ])

        # 4) Filtre satırı 2
        self._buton_cubugu([
            ("Eşikle", lambda: self.uygula(lambda d: F.esik(d, 128))),
            ("Sepya", lambda: self.uygula(F.sepya)),
            ("Bulanık", lambda: self.uygula(lambda d: F.bulanik(d, 3))),
            ("Kenar", lambda: self.uygula(F.kenar)),
            ("Keskinleştir", lambda: self.uygula(F.keskinlestir)),
        ])

        # 5) Damga satırı
        damga_cerceve = tk.Frame(self.kok, bg=ARKA_PLAN)
        damga_cerceve.pack(pady=6)

        self.damga_metni = tk.Entry(
            damga_cerceve,
            width=24,
            bg=GIRIS_BG,
            fg=BUTON_FG,
            insertbackground=BUTON_FG,
            relief="flat",
            font=("Segoe UI", 10),
        )
        self.damga_metni.insert(0, "© Adınız")
        self.damga_metni.pack(side="left", ipady=6, padx=(0, 8))

        tk.Button(
            damga_cerceve,
            text="Damga Ekle",
            command=self.damgala,
            bg=VURGU_BG,
            fg="white",
            activebackground="#377db3",
            activeforeground="white",
            relief="flat",
            padx=16,
            pady=6,
            font=("Segoe UI", 10),
            cursor="hand2",
        ).pack(side="left")

        # 6) Canlı parlaklık kaydırıcısı
        kaydirici_cerceve = tk.Frame(self.kok, bg=ARKA_PLAN)
        kaydirici_cerceve.pack(fill="x", padx=24, pady=(4, 4))

        tk.Label(
            kaydirici_cerceve,
            text="Parlaklık",
            bg=ARKA_PLAN,
            fg=METIN_IKINCIL,
            font=("Segoe UI", 10),
        ).pack(side="left", padx=(0, 10))

        self.kaydirici = tk.Scale(
            kaydirici_cerceve,
            from_=-100,
            to=100,
            orient="horizontal",
            command=self.kaydir,
            bg=ARKA_PLAN,
            fg=BUTON_FG,
            troughcolor=GIRIS_BG,
            highlightthickness=0,
            length=300,
        )
        self.kaydirici.pack(side="left", fill="x", expand=True)

        # 7) Histogram (Veri Analizi) alanı
        hist_cerceve = tk.Frame(self.kok, bg=ARKA_PLAN)
        hist_cerceve.pack(fill="x", padx=24, pady=(4, 6))

        tk.Label(
            hist_cerceve,
            text="Parlaklık Histogramı (0 = Siyah  →  255 = Beyaz)",
            bg=ARKA_PLAN,
            fg=METIN_IKINCIL,
            font=("Segoe UI", 9),
        ).pack(anchor="w")

        self.hist_tuval = tk.Canvas(
            hist_cerceve,
            width=420,
            height=70,
            bg=GIRIS_BG,
            highlightthickness=1,
            highlightbackground="#2a3b4e",
        )
        self.hist_tuval.pack(fill="x", pady=(2, 0))

        # 8) Durum çubuğu
        self.durum = tk.Label(
            self.kok,
            text="Başlamak için bir fotoğraf açın.",
            bg=ARKA_PLAN,
            fg=METIN_IKINCIL,
            anchor="w",
            font=("Segoe UI", 9),
        )
        self.durum.pack(fill="x", padx=14, pady=(2, 10))

    def _buton_cubugu(self, ogeler: list[tuple[str, object]]) -> None:
        cerceve = tk.Frame(self.kok, bg=ARKA_PLAN)
        cerceve.pack(pady=3)
        for metin, komut in ogeler:
            tk.Button(
                cerceve,
                text=metin,
                command=komut,
                bg=BUTON_BG,
                fg=BUTON_FG,
                activebackground="#304359",
                activeforeground="white",
                relief="flat",
                width=11,
                pady=6,
                font=("Segoe UI", 10),
                cursor="hand2",
            ).pack(side="left", padx=3)

    def _ornek_yukle(self) -> None:
        ornek_yol = os.path.join("ornek", "araba.jpg")
        if os.path.exists(ornek_yol):
            self._dosyadan_yukle(ornek_yol)

    def _dosyadan_yukle(self, yol: str) -> None:
        try:
            self.orijinal = F.yukle(yol)
        except Exception as hata:
            messagebox.showerror("Hata", f"Fotoğraf açılamadı:\n{hata}")
            return

        self.dizi = self.orijinal.copy()
        self.taban = self.dizi.copy()
        self.kaydirici.set(0)
        self.goster()

        h, w = self.dizi.shape[0], self.dizi.shape[1]
        ad = os.path.basename(yol)
        self.durum.config(text=f"Açıldı: {ad}  ·  {w}×{h} piksel")

    def goster(self) -> None:
        """Güncel numpy dizisini pencerede göster ve histogramı güncelle."""
        if self.dizi is None:
            return

        im = Image.fromarray(self.dizi.astype(np.uint8))
        # Çok büyük fotoğraflar pencereyi taşırmasın diye önizlemeyi sığdır
        im.thumbnail((520, 360))
        self.tk_resim = ImageTk.PhotoImage(im)
        self.resim_etiketi.config(
            image=self.tk_resim, width=im.width, height=im.height
        )
        self._histogram_ciz()

    def _histogram_ciz(self) -> None:
        """Güncel görüntünün parlaklık histogramını çubuk grafik olarak çizer."""
        self.hist_tuval.delete("all")
        if self.dizi is None:
            return

        sayimlar = F.histogram(self.dizi, kutu=32)
        en_buyuk = int(sayimlar.max())
        if en_buyuk == 0:
            return

        genislik = 420
        yukseklik = 70
        kutu_sayisi = len(sayimlar)
        cubuk_g = genislik / kutu_sayisi

        for i, adet in enumerate(sayimlar):
            oran = adet / en_buyuk
            cubuk_h = oran * (yukseklik - 8)
            x0 = i * cubuk_g + 1
            x1 = (i + 1) * cubuk_g - 1
            y0 = yukseklik - cubuk_h
            y1 = yukseklik

            # Soldan sağa (koyu tondan açık tona) hafif renk geçişi
            ton = int(70 + (i / (kutu_sayisi - 1)) * 165)
            renk = f"#{ton:02x}{min(255, ton + 20):02x}{255:02x}"
            self.hist_tuval.create_rectangle(x0, y0, x1, y1, fill=renk, outline="")

    def uygula(self, fn) -> None:
        """Seçilen filtreyi güncel görüntüye uygula."""
        if self.dizi is None:
            return
        self.dizi = fn(self.dizi)
        self.taban = self.dizi.copy()
        self.kaydirici.set(0)
        self.goster()
        self.durum.config(
            text="Filtre uygulandı. (Sıfırla ile orijinale dönebilirsiniz.)"
        )

    def kaydir(self, deger: str) -> None:
        """Parlaklık kaydırıcısı oynadıkça taban üzerine canlı uygular."""
        if self.taban is None:
            return
        self.dizi = F.parlaklik(self.taban, int(deger))
        self.goster()

    def damgala(self) -> None:
        """Metin kutusundaki yazıyı görüntüye damga olarak bas."""
        if self.dizi is None:
            return
        metin = self.damga_metni.get().strip() or "© Foto Filtre"
        self.dizi = F.damga(self.dizi, metin)
        self.taban = self.dizi.copy()
        self.kaydirici.set(0)
        self.goster()
        self.durum.config(text=f"Damga eklendi: “{metin}”")

    def ac(self) -> None:
        yol = filedialog.askopenfilename(
            title="Fotoğraf Seç",
            filetypes=[("Görüntü Dosyaları", "*.png *.jpg *.jpeg *.bmp")],
        )
        if yol:
            self._dosyadan_yukle(yol)

    def sifirla(self) -> None:
        if self.orijinal is None:
            return
        self.dizi = self.orijinal.copy()
        self.taban = self.dizi.copy()
        self.kaydirici.set(0)
        self.goster()
        self.durum.config(text="Görüntü orijinal hâline sıfırlandı.")

    def kaydet(self) -> None:
        if self.dizi is None:
            return
        yol = filedialog.asksaveasfilename(
            title="Fotoğrafı Kaydet",
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")],
        )
        if yol:
            F.kaydet(self.dizi, yol)
            self.durum.config(text=f"Kaydedildi: {os.path.basename(yol)}")


def calistir() -> None:
    kok = tk.Tk()
    Uygulama(kok)
    kok.mainloop()
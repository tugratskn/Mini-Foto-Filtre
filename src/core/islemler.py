import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def yukle(yol: str) -> np.ndarray:
    """Dosyadan oku, RGB'ye çevir, numpy dizisi döndür."""
    return np.array(Image.open(yol).convert("RGB"))


def kaydet(d: np.ndarray, yol: str) -> None:
    """numpy dizisini dosyaya yaz."""
    Image.fromarray(d.astype(np.uint8)).save(yol)


def gri(d: np.ndarray) -> np.ndarray:
    """Gri tonlama: ağırlıklı ortalama (0.299·R + 0.587·G + 0.114·B)."""
    g = 0.299 * d[:, :, 0] + 0.587 * d[:, :, 1] + 0.114 * d[:, :, 2]
    g = g.astype(np.uint8)
    return np.stack([g, g, g], axis=2)


def parlaklik(d: np.ndarray, miktar: int) -> np.ndarray:
    """Her piksele 'miktar' ekle/çıkar. Taşmayı önlemek için int16 + clip kullanılır."""
    sonuc = d.astype(np.int16) + miktar
    return np.clip(sonuc, 0, 255).astype(np.uint8)


def negatif(d: np.ndarray) -> np.ndarray:
    """Negatif: her değeri 255'ten çıkar."""
    return (255 - d).astype(np.uint8)


def esik(d: np.ndarray, t: int = 128) -> np.ndarray:
    """Eşikleme: gri yap, t ve üzeri beyaz (255), altı siyah (0)."""
    g = gri(d)[:, :, 0]
    bw = np.where(g >= t, 255, 0).astype(np.uint8)
    return np.stack([bw, bw, bw], axis=2)


def sepya(d: np.ndarray) -> np.ndarray:
    """Sepya (eski fotoğraf tonu): kanalların ağırlıklı karışımı."""
    r, g, b = d[:, :, 0], d[:, :, 1], d[:, :, 2]
    yr = 0.393 * r + 0.769 * g + 0.189 * b
    yg = 0.349 * r + 0.686 * g + 0.168 * b
    yb = 0.272 * r + 0.534 * g + 0.131 * b
    out = np.stack([yr, yg, yb], axis=2)
    return np.clip(out, 0, 255).astype(np.uint8)


def dondur(d: np.ndarray) -> np.ndarray:
    """90° saat yönünde döndür (geometrik işlem)."""
    return np.rot90(d, k=-1).copy()


def aynala(d: np.ndarray) -> np.ndarray:
    """Yatay aynalama (sağ-sol ters çevir)."""
    return np.fliplr(d).copy()


def bulanik(d: np.ndarray, yaricap: float = 3) -> np.ndarray:
    """Gauss bulanıklaştırma (Pillow)."""
    im = Image.fromarray(d).filter(ImageFilter.GaussianBlur(yaricap))
    return np.array(im)


def kenar(d: np.ndarray) -> np.ndarray:
    """Kenar bulma (Pillow FIND_EDGES)."""
    im = Image.fromarray(d).convert("L").filter(ImageFilter.FIND_EDGES)
    k = np.array(im).astype(np.uint8)
    return np.stack([k, k, k], axis=2)


def keskinlestir(d: np.ndarray) -> np.ndarray:
    """Keskinleştirme (Pillow SHARPEN)."""
    im = Image.fromarray(d).filter(ImageFilter.SHARPEN)
    return np.array(im)


def damga(d: np.ndarray, metin: str = "© Foto Filtre") -> np.ndarray:
    """Görüntünün sağ-alt köşesine yarı saydam metin damgası basar."""
    im = Image.fromarray(d.astype(np.uint8)).convert("RGBA")
    h, w = d.shape[0], d.shape[1]
    punto = max(14, w // 16)
    try:
        font = ImageFont.truetype("arialbd.ttf", punto)
    except OSError:
        font = ImageFont.load_default()

    katman = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ciz = ImageDraw.Draw(katman)
    sol, ust, sag, alt = ciz.textbbox((0, 0), metin, font=font)
    tw, th = sag - sol, alt - ust
    pay = punto // 3
    x, y = w - tw - 2 * pay - 6, h - th - 2 * pay - 6

    ciz.rectangle(
        [x - pay, y - pay, x + tw + pay, y + th + pay],
        fill=(0, 0, 0, 110),
    )
    ciz.text((x - sol, y - ust), metin, fill=(255, 255, 255, 235), font=font)

    return np.array(Image.alpha_composite(im, katman).convert("RGB"))


def histogram(d: np.ndarray, kutu: int = 32) -> np.ndarray:
    """Piksel parlaklık dağılımını (0-255) 'kutu' adet aralığa böler ve frekansları döndürür."""
    g = gri(d)[:, :, 0]
    sayim, _ = np.histogram(g, bins=kutu, range=(0, 256))
    return sayim
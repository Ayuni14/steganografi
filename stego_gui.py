import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image

TANDA_AKHIR = "#####"   # penanda akhir pesan
FORMAT_AMAN = (".png", ".bmp", ".tif", ".tiff")   # format lossless untuk hasil

# ================= LOGIKA STEGANOGRAFI (LSB) =================

def sembunyikan(gambar_asli, pesan, gambar_hasil):
    img = Image.open(gambar_asli).convert("RGB")
    data = bytearray(img.tobytes())          # semua nilai R,G,B berurutan

    pesan += TANDA_AKHIR
    bits = "".join(format(b, "08b") for b in pesan.encode("utf-8"))

    if len(bits) > len(data):
        raise ValueError("Pesan terlalu panjang untuk gambar ini")

    for i, bit in enumerate(bits):
        data[i] = (data[i] & 0b11111110) | int(bit)   # ganti bit terakhir

    if not gambar_hasil.lower().endswith(FORMAT_AMAN):
        raise ValueError("Gambar hasil harus PNG, BMP, atau TIFF.\n"
                         "Format seperti JPG merusak pesan yang disisipkan.")
    Image.frombytes("RGB", img.size, bytes(data)).save(gambar_hasil)

def baca(gambar):
    img = Image.open(gambar).convert("RGB")
    data = img.tobytes()
    tanda = TANDA_AKHIR.encode()

    hasil = bytearray()
    for i in range(0, len(data) - 7, 8):
        byte = 0
        for k in range(8):
            byte = (byte << 1) | (data[i + k] & 1)    # ambil bit terakhir
        hasil.append(byte)
        if hasil.endswith(tanda):
            return hasil[:-len(tanda)].decode("utf-8", errors="replace")
    return None

# ================= TAMPILAN (GUI) =================

def pilih_gambar():
    # MEMBUKA: boleh semua jenis gambar
    path = filedialog.askopenfilename(
        filetypes=[("Semua gambar", "*.png *.jpg *.jpeg *.bmp *.gif *.tif *.tiff *.webp"),
                   ("Semua file", ".")])
    if path:
        var_gambar.set(path)

def tombol_sembunyikan():
    gambar = var_gambar.get()
    pesan = kotak_pesan.get("1.0", "end").strip()
    if not gambar or not pesan:
        messagebox.showwarning("Belum lengkap", "Pilih gambar dan tulis pesannya dulu.")
        return
    # MENYIMPAN: hanya format lossless
    simpan = filedialog.asksaveasfilename(
        defaultextension=".png",
        filetypes=[("PNG", ".png"), ("BMP", ".bmp"), ("TIFF", "*.tif")])
    if not simpan:
        return
    try:
        sembunyikan(gambar, pesan, simpan)
        messagebox.showinfo("Berhasil", "Pesan tersimpan di:\n" + simpan)
    except Exception as e:
        messagebox.showerror("Gagal", str(e))

def tombol_baca():
    gambar = var_gambar.get()
    if not gambar:
        messagebox.showwarning("Belum lengkap", "Pilih gambarnya dulu.")
        return
    try:
        pesan = baca(gambar)
    except Exception as e:
        messagebox.showerror("Gagal", str(e))
        return
    kotak_pesan.delete("1.0", "end")
    if pesan is None:
        messagebox.showinfo("Hasil", "Tidak ditemukan pesan di gambar ini.")
    else:
        kotak_pesan.insert("1.0", pesan)
        messagebox.showinfo("Hasil", "Pesan ditemukan, lihat di kotak pesan.")

jendela = tk.Tk()
jendela.title("Aplikasi Steganografi LSB")
jendela.geometry("520x380")

tk.Label(jendela, text="Aplikasi Steganografi", font=("Segoe UI", 16, "bold")).pack(pady=10)

baris = tk.Frame(jendela)
baris.pack(fill="x", padx=20)
var_gambar = tk.StringVar()
tk.Entry(baris, textvariable=var_gambar).pack(side="left", fill="x", expand=True)
tk.Button(baris, text="Pilih Gambar", command=pilih_gambar).pack(side="left", padx=5)

tk.Label(jendela, text="Pesan rahasia:").pack(anchor="w", padx=20, pady=(15, 0))
kotak_pesan = tk.Text(jendela, height=8)
kotak_pesan.pack(fill="both", expand=True, padx=20)

tombol = tk.Frame(jendela)
tombol.pack(pady=15)
tk.Button(tombol, text="Sembunyikan Pesan", width=20, command=tombol_sembunyikan).pack(side="left", padx=5)
tk.Button(tombol, text="Baca Pesan", width=20, command=tombol_baca).pack(side="left", padx=5)

jendela.mainloop()
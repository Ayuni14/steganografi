from PIL import Image

TANDA_AKHIR = "#####"   # penanda supaya program tahu pesan sudah habis

def sembunyikan(gambar_asli, pesan, gambar_hasil):
    img = Image.open(gambar_asli).convert("RGB")
    pesan += TANDA_AKHIR

    # 1. ubah pesan jadi deretan bit, contoh "A" -> "01000001"
    bits = "".join(format(b, "08b") for b in pesan.encode("utf-8"))

    pixels = list(img.getdata())
    if len(bits) > len(pixels) * 3:
        raise ValueError("Pesan terlalu panjang untuk gambar ini")

    # 2. titipkan tiap bit ke LSB nilai R, G, B
    hasil = []
    i = 0
    for r, g, b in pixels:
        warna = [r, g, b]
        for k in range(3):
            if i < len(bits):
                warna[k] = (warna[k] & 0b11111110) | int(bits[i])
                i += 1
        hasil.append(tuple(warna))

    # 3. simpan sebagai gambar baru
    img.putdata(hasil)
    img.save(gambar_hasil, "PNG")

def baca(gambar):
    img = Image.open(gambar).convert("RGB")

    # 1. ambil LSB dari semua nilai warna
    bits = "".join(str(w & 1) for px in img.getdata() for w in px)

    # 2. gabungkan tiap 8 bit jadi 1 karakter, berhenti di penanda akhir
    data = bytearray()
    for i in range(0, len(bits), 8):
        data.append(int(bits[i:i+8], 2))
        if data.endswith(TANDA_AKHIR.encode()):
            return data[:-len(TANDA_AKHIR)].decode("utf-8")
    return "Tidak ditemukan pesan"

# ---------- MENU ----------
while True:
    print("\n=== APLIKASI STEGANOGRAFI ===")
    print("1. Sembunyikan pesan")
    print("2. Baca pesan")
    print("3. Keluar")
    pilih = input("Pilih: ")

    if pilih == "1":
        asli = input("Nama gambar asli (contoh asli.png): ")
        pesan = input("Pesan rahasia: ")
        hasil = input("Nama gambar hasil (contoh hasil.png): ")
        sembunyikan(asli, pesan, hasil)
        print("Berhasil! Pesan tersimpan di", hasil)
    elif pilih == "2":
        gambar = input("Nama gambar: ")
        print("Pesan:", baca(gambar))
    elif pilih == "3":
        break
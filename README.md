# Steganografi LSB - Web Application

Aplikasi web untuk menyembunyikan dan membaca pesan rahasia dalam gambar menggunakan teknik Least Significant Bit (LSB).

## Fitur

✨ **Sembunyikan Pesan** - Simpan pesan rahasia ke dalam gambar
🔓 **Baca Pesan** - Ekstrak pesan dari gambar yang sudah disembunyikan
💖 **UI Modern** - Desain yang cantik dengan warna soft pink
🎨 **Responsive** - Bekerja di desktop dan mobile

## Instalasi

### 1. Setup Virtual Environment

```bash
uv venv
.venv\Scripts\activate
```

### 2. Install Dependencies

```bash
uv pip install -r requirements.txt
```

## Menjalankan Aplikasi

```bash
python app.py
```

Kemudian buka browser dan akses:
```
http://localhost:5000
```

## Teknologi

- **Backend**: Flask (Python)
- **Frontend**: HTML5, CSS3, JavaScript
- **Image Processing**: Pillow

## Cara Kerja

Aplikasi menggunakan teknik **LSB Steganography**:
- Menyembunyikan pesan dengan memodifikasi bit terakhir (LSB) dari nilai RGB setiap pixel
- Pesan ditandai dengan penanda khusus (#####) untuk mendeteksi akhir pesan
- Format gambar output: PNG (format lossless)

## Keamanan

⚠️ **Catatan**: Aplikasi ini untuk keperluan edukasi dan demonstrasi. Untuk penggunaan serius, pertimbangkan enkripsi tambahan.

## Author

Dibuat dengan ❤️ oleh Kiro

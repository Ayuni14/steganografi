from flask import Flask, request, send_file, jsonify
from PIL import Image
import os
from werkzeug.utils import secure_filename
import io

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024

TANDA_AKHIR = "#####"
FORMAT_AMAN = (".png", ".bmp", ".tif", ".tiff")

def sembunyikan(gambar_asli, pesan, gambar_hasil):
    """Sembunyikan pesan ke dalam gambar menggunakan LSB"""
    img = Image.open(gambar_asli).convert("RGB")
    data = bytearray(img.tobytes())
    
    pesan += TANDA_AKHIR
    bits = "".join(format(b, "08b") for b in pesan.encode("utf-8"))
    
    if len(bits) > len(data):
        raise ValueError("Pesan terlalu panjang untuk gambar ini")
    
    for i, bit in enumerate(bits):
        data[i] = (data[i] & 0b11111110) | int(bit)
    
    if not gambar_hasil.lower().endswith(FORMAT_AMAN):
        raise ValueError("Gambar hasil harus PNG, BMP, atau TIFF")
    
    Image.frombytes("RGB", img.size, bytes(data)).save(gambar_hasil)

def baca(gambar):
    """Baca pesan dari gambar"""
    img = Image.open(gambar).convert("RGB")
    data = img.tobytes()
    tanda = TANDA_AKHIR.encode()
    
    hasil = bytearray()
    for i in range(0, len(data) - 7, 8):
        byte = 0
        for k in range(8):
            byte = (byte << 1) | (data[i + k] & 1)
        hasil.append(byte)
        if hasil.endswith(tanda):
            return hasil[:-len(tanda)].decode("utf-8", errors="replace")
    return None

HTML_CONTENT = """<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Steganografi LSB - Sembunyikan Pesan kamu</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        :root {
            --soft-pink: #FFB6C1;
            --light-pink: #FFD1DC;
            --darker-pink: #FF69B4;
            --white: #ffffff;
            --gray: #f5f5f5;
            --dark-gray: #333333;
            --shadow: 0 4px 15px rgba(255, 182, 193, 0.2);
            --shadow-hover: 0 6px 20px rgba(255, 182, 193, 0.3);
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #FFD1DC 0%, #FFE4E1 100%);
            min-height: 100vh;
            padding: 20px;
            color: var(--dark-gray);
        }

        .container {
            max-width: 1000px;
            margin: 0 auto;
        }

        .header {
            text-align: center;
            margin-bottom: 40px;
            padding: 30px 0;
        }

        .header h1 {
            font-size: 2.5em;
            color: var(--darker-pink);
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(255, 255, 255, 0.5);
        }

        .header p {
            font-size: 1.1em;
            color: var(--dark-gray);
            opacity: 0.8;
        }

        .content {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-bottom: 40px;
        }

        .card {
            background: var(--white);
            border-radius: 15px;
            padding: 30px;
            box-shadow: var(--shadow);
            transition: all 0.3s ease;
        }

        .card:hover {
            box-shadow: var(--shadow-hover);
            transform: translateY(-5px);
        }

        .card h2 {
            color: var(--darker-pink);
            font-size: 1.5em;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .card-icon {
            font-size: 1.8em;
        }

        .form-group {
            margin-bottom: 20px;
        }

        label {
            display: block;
            margin-bottom: 8px;
            font-weight: 600;
            color: var(--dark-gray);
            font-size: 0.95em;
        }

        .file-input-wrapper {
            position: relative;
            display: inline-block;
            width: 100%;
        }

        .file-input-wrapper input[type="file"] {
            display: none;
        }

        .file-input-label {
            display: block;
            padding: 12px 15px;
            background: var(--light-pink);
            color: var(--darker-pink);
            border-radius: 8px;
            cursor: pointer;
            text-align: center;
            font-weight: 600;
            transition: all 0.3s ease;
            border: 2px dashed var(--soft-pink);
        }

        .file-input-label:hover {
            background: var(--soft-pink);
            border-color: var(--darker-pink);
        }

        .file-name {
            display: block;
            margin-top: 8px;
            font-size: 0.9em;
            color: #666;
            word-break: break-all;
        }

        textarea {
            width: 100%;
            padding: 12px 15px;
            border: 2px solid var(--light-pink);
            border-radius: 8px;
            font-family: inherit;
            font-size: 1em;
            resize: vertical;
            transition: all 0.3s ease;
        }

        textarea:focus {
            outline: none;
            border-color: var(--darker-pink);
            box-shadow: 0 0 0 3px rgba(255, 182, 193, 0.2);
        }

        .btn-container {
            display: flex;
            gap: 10px;
            margin-top: 25px;
        }

        button {
            flex: 1;
            padding: 12px 20px;
            border: none;
            border-radius: 8px;
            font-size: 1em;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .btn-primary {
            background: linear-gradient(135deg, var(--soft-pink), var(--darker-pink));
            color: white;
            box-shadow: var(--shadow);
        }

        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: var(--shadow-hover);
        }

        .btn-primary:active {
            transform: translateY(0);
        }

        .btn-secondary {
            background: var(--light-pink);
            color: var(--darker-pink);
            border: 2px solid var(--soft-pink);
        }

        .btn-secondary:hover {
            background: var(--soft-pink);
            border-color: var(--darker-pink);
        }

        button:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }

        .message-box {
            padding: 15px;
            border-radius: 8px;
            margin-top: 15px;
            display: none;
            animation: slideIn 0.3s ease;
        }

        .message-box.success {
            background: #E8F5E9;
            color: #2E7D32;
            border-left: 4px solid #4CAF50;
            display: block;
        }

        .message-box.error {
            background: #FFEBEE;
            color: #C62828;
            border-left: 4px solid #F44336;
            display: block;
        }

        .message-box.info {
            background: #E3F2FD;
            color: #1565C0;
            border-left: 4px solid #2196F3;
            display: block;
        }

        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateY(-10px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .loading {
            display: none;
            text-align: center;
            margin-top: 20px;
        }

        .spinner {
            display: inline-block;
            width: 30px;
            height: 30px;
            border: 3px solid var(--light-pink);
            border-radius: 50%;
            border-top-color: var(--darker-pink);
            animation: spin 0.8s linear infinite;
        }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }

        .loading.active {
            display: block;
        }

        .info-text {
            font-size: 0.85em;
            color: #666;
            margin-top: 8px;
            line-height: 1.4;
        }

        @media (max-width: 768px) {
            .content {
                grid-template-columns: 1fr;
            }

            .header h1 {
                font-size: 2em;
            }

            .btn-container {
                flex-direction: column;
            }
        }

        .result-preview {
            margin-top: 20px;
            padding: 15px;
            background: var(--gray);
            border-radius: 8px;
            max-height: 150px;
            overflow-y: auto;
            white-space: normal !important;
            word-wrap: break-word;
            font-family: "Google Sans", sans-serif;
            display: none;
            text-align: left !important;
            width: 100%;
        }

        .result-preview.active {
            display: block;
            white-space: normal !important;
        }

        .info-banner {
            background: linear-gradient(135deg, rgba(255, 182, 193, 0.1), rgba(255, 192, 203, 0.1));
            border-left: 4px solid var(--soft-pink);
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 20px;
            font-size: 0.95em;
            color: var(--dark-gray);
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔐 Steganografi LSB</h1>
            <p>Sembunyikan pesan rahasia kamu dalam gambar dengan aman</p>
        </div>

        <div class="content">
            <!-- CARD SEMBUNYIKAN -->
            <div class="card">
                <h2><span class="card-icon">🔒</span> Sembunyikan Pesan</h2>
                <div class="info-banner">
                    Simpan pesan rahasia kamu ke dalam gambar tanpa terlihat
                </div>

                <form id="form-sembunyikan">
                    <div class="form-group">
                        <label for="gambar-sembunyikan">Pilih Gambar</label>
                        <div class="file-input-wrapper">
                            <input type="file" id="gambar-sembunyikan" accept="image/*" required>
                            <label class="file-input-label" for="gambar-sembunyikan">
                                📁 Klik untuk memilih gambar
                            </label>
                            <span class="file-name" id="file-name-1"></span>
                        </div>
                        <p class="info-text">Format: PNG, JPG, BMP, GIF, dll (Hasil akan PNG)</p>
                    </div>

                    <div class="form-group">
                        <label for="pesan-sembunyikan">Pesan Rahasia</label>
                        <textarea id="pesan-sembunyikan" placeholder="Ketik pesan Anda di sini..." rows="6" required></textarea>
                        <p class="info-text" id="char-count">0 karakter</p>
                    </div>

                    <div class="btn-container">
                        <button type="submit" class="btn-primary">
                            Sembunyikan & Download
                        </button>
                        <button type="reset" class="btn-secondary">
                            Bersihkan
                        </button>
                    </div>

                    <div class="loading" id="loading-sembunyikan">
                        <div class="spinner"></div>
                        <p style="margin-top: 10px; color: var(--darker-pink);">Memproses...</p>
                    </div>
                </form>

                <div class="message-box" id="message-sembunyikan"></div>
            </div>

            <!-- CARD BACA -->
            <div class="card">
                <h2><span class="card-icon">🔓</span> Baca Pesan</h2>
                <div class="info-banner">
                    Ekstrak pesan rahasia dari gambar yang sudah disembunyikan
                </div>

                <form id="form-baca">
                    <div class="form-group">
                        <label for="gambar-baca">Pilih Gambar Stego</label>
                        <div class="file-input-wrapper">
                            <input type="file" id="gambar-baca" accept="image/*" required>
                            <label class="file-input-label" for="gambar-baca">
                                📁 Klik untuk memilih gambar
                            </label>
                            <span class="file-name" id="file-name-2"></span>
                        </div>
                        <p class="info-text">Pilih gambar yang sudah berisi pesan tersembunyi</p>
                    </div>

                    <div class="btn-container">
                        <button type="submit" class="btn-primary">
                            Baca Pesan
                        </button>
                        <button type="reset" class="btn-secondary">
                            Bersihkan
                        </button>
                    </div>

                    <div class="loading" id="loading-baca">
                        <div class="spinner"></div>
                        <p style="margin-top: 10px; color: var(--darker-pink);">Membaca pesan...</p>
                    </div>
                </form>

                <div class="result-preview" id="result-preview">
                    <strong>Pesan yang ditemukan:</strong><br><br>
                    <span id="preview-text"></span>
                </div>

                <div class="message-box" id="message-baca"></div>
            </div>
        </div>

        <div style="text-align: center; color: var(--dark-gray); opacity: 0.7; font-size: 0.9em; margin-top: 50px;">
            <p> Made by Fathimah Ismaili dan Ayuni Maynisa</p>
        </div>
    </div>

    <script>
        // Update nama file di input 1
        document.getElementById('gambar-sembunyikan').addEventListener('change', function(e) {
            document.getElementById('file-name-1').textContent = this.files[0]?.name || '';
        });

        // Update nama file di input 2
        document.getElementById('gambar-baca').addEventListener('change', function(e) {
            document.getElementById('file-name-2').textContent = this.files[0]?.name || '';
        });

        // Update karakter count
        document.getElementById('pesan-sembunyikan').addEventListener('input', function() {
            const count = this.value.length;
            document.getElementById('char-count').textContent = `${count} karakter`;
        });

        // Fungsi untuk menampilkan message
        function showMessage(elementId, message, type) {
            const element = document.getElementById(elementId);
            element.textContent = message;
            element.className = `message-box ${type}`;
            setTimeout(() => {
                element.className = 'message-box';
            }, 5000);
        }

        // Form Sembunyikan
        document.getElementById('form-sembunyikan').addEventListener('submit', async function(e) {
            e.preventDefault();

            const gambar = document.getElementById('gambar-sembunyikan').files[0];
            const pesan = document.getElementById('pesan-sembunyikan').value;

            if (!gambar || !pesan.trim()) {
                showMessage('message-sembunyikan', 'Semua field harus diisi!', 'error');
                return;
            }

            const formData = new FormData();
            formData.append('gambar', gambar);
            formData.append('pesan', pesan);

            const loading = document.getElementById('loading-sembunyikan');
            loading.classList.add('active');

            try {
                const response = await fetch('/api/sembunyikan', {
                    method: 'POST',
                    body: formData
                });

                if (response.ok) {
                    const blob = await response.blob();
                    const url = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = gambar.name.replace(/\.[^/.]+$/, '') + '_stego.png';
                    document.body.appendChild(a);
                    a.click();
                    window.URL.revokeObjectURL(url);
                    document.body.removeChild(a);

                    showMessage('message-sembunyikan', '✓ Pesan berhasil disembunyikan! Gambar sedang diunduh...', 'success');
                    this.reset();
                    document.getElementById('file-name-1').textContent = '';
                    document.getElementById('char-count').textContent = '0 karakter';
                } else {
                    const data = await response.json();
                    showMessage('message-sembunyikan', `✗ Error: ${data.error}`, 'error');
                }
            } catch (error) {
                showMessage('message-sembunyikan', `✗ Gagal: ${error.message}`, 'error');
            } finally {
                loading.classList.remove('active');
            }
        });

        // Form Baca
        document.getElementById('form-baca').addEventListener('submit', async function(e) {
            e.preventDefault();

            const gambar = document.getElementById('gambar-baca').files[0];

            if (!gambar) {
                showMessage('message-baca', 'Pilih gambar terlebih dahulu!', 'error');
                return;
            }

            const formData = new FormData();
            formData.append('gambar', gambar);

            const loading = document.getElementById('loading-baca');
            loading.classList.add('active');

            try {
                const response = await fetch('/api/baca', {
                    method: 'POST',
                    body: formData
                });

                const data = await response.json();

                if (response.ok) {
                    if (data.ditemukan) {
                        document.getElementById('preview-text').textContent = data.pesan;
                        const resultPreview = document.getElementById('result-preview');
                        resultPreview.classList.add('active');
                        resultPreview.style.whiteSpace = 'normal';
                        showMessage('message-baca', '✓ Pesan ditemukan!', 'success');
                    } else {
                        document.getElementById('result-preview').classList.remove('active');
                        showMessage('message-baca', 'ℹ Tidak ada pesan tersembunyi di gambar ini', 'info');
                    }
                } else {
                    document.getElementById('result-preview').classList.remove('active');
                    showMessage('message-baca', `✗ Error: ${data.error}`, 'error');
                }
            } catch (error) {
                document.getElementById('result-preview').classList.remove('active');
                showMessage('message-baca', `✗ Gagal: ${error.message}`, 'error');
            } finally {
                loading.classList.remove('active');
            }
        });
    </script>

</body>
</html>"""

@app.route('/')
def index():
    return HTML_CONTENT

@app.route('/api/sembunyikan', methods=['POST'])
def api_sembunyikan():
    try:
        if 'gambar' not in request.files or 'pesan' not in request.form:
            return jsonify({'error': 'Gambar dan pesan harus diisi'}), 400
        
        file = request.files['gambar']
        pesan = request.form['pesan']
        
        if file.filename == '':
            return jsonify({'error': 'Tidak ada file yang dipilih'}), 400
        
        if not pesan.strip():
            return jsonify({'error': 'Pesan tidak boleh kosong'}), 400
        
        temp_dir = '/tmp'
        os.makedirs(temp_dir, exist_ok=True)
        
        filename = secure_filename(file.filename)
        name, ext = os.path.splitext(filename)
        input_path = os.path.join(temp_dir, filename)
        output_filename = f"{name}_stego.png"
        output_path = os.path.join(temp_dir, output_filename)
        
        file.save(input_path)
        
        sembunyikan(input_path, pesan, output_path)
        
        with open(output_path, 'rb') as f:
            img_data = f.read()
        
        try:
            os.remove(input_path)
            os.remove(output_path)
        except:
            pass
        
        return send_file(
            io.BytesIO(img_data),
            mimetype='image/png',
            as_attachment=True,
            download_name=output_filename
        )
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Terjadi kesalahan: {str(e)}'}), 500

@app.route('/api/baca', methods=['POST'])
def api_baca():
    try:
        if 'gambar' not in request.files:
            return jsonify({'error': 'Gambar harus diisi'}), 400
        
        file = request.files['gambar']
        if file.filename == '':
            return jsonify({'error': 'Tidak ada file yang dipilih'}), 400
        
        temp_dir = '/tmp'
        os.makedirs(temp_dir, exist_ok=True)
        
        filename = secure_filename(file.filename)
        filepath = os.path.join(temp_dir, filename)
        file.save(filepath)
        
        pesan = baca(filepath)
        
        try:
            os.remove(filepath)
        except:
            pass
        
        if pesan is None:
            return jsonify({'pesan': '', 'ditemukan': False})
        
        return jsonify({'pesan': pesan, 'ditemukan': True})
    except Exception as e:
        return jsonify({'error': f'Terjadi kesalahan: {str(e)}'}), 500

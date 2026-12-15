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

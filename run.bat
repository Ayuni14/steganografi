@echo off
echo Mengaktifkan virtual environment...
call .venv\Scripts\activate.bat

echo.
echo Menjalankan aplikasi Steganografi LSB...
echo.
echo Buka browser dan akses: http://localhost:5000
echo.
echo Tekan Ctrl+C untuk menghentikan aplikasi
echo.

python app.py

pause

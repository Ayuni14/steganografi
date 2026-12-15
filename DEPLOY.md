# Steganografi LSB - Panduan Deploy ke Vercel

## Prasyarat
- GitHub account
- Vercel account (login via GitHub)

## Langkah Deploy

### 1. Push ke GitHub
```bash
git add .
git commit -m "Siap untuk deploy ke Vercel"
git push
```

### 2. Deploy ke Vercel
1. Buka https://vercel.com
2. Klik "Add New..." → "Project"
3. Import repository GitHub Anda
4. Konfigurasi:
   - Framework: Other
   - Build Command: (kosongkan)
   - Output Directory: (kosongkan)
5. Deploy!

## Struktur Folder

```
├── api/
│   └── index.py          # Backend Flask (serverless function)
├── public/
│   └── index.html        # Frontend (static files)
├── vercel.json           # Konfigurasi Vercel
├── requirements.txt      # Python dependencies
└── README.md
```

## Troubleshooting

### Error: "Function Invocation Failed"
- Pastikan `api/index.py` dan `requirements.txt` ada
- Verifikasi format `vercel.json`

### Image Processing Error
- Vercel serverless functions punya timeout 10 detik
- Gambar besar mungkin timeout
- Batasi ukuran upload di frontend jika perlu

### Static Files Not Found
- Pastikan HTML ada di `public/` bukan `templates/`
- Reload browser dengan Ctrl+Shift+R

## Tips

✅ Vercel CLI untuk test lokal:
```bash
npm i -g vercel
vercel dev
```

✅ Lihat logs:
```
vercel logs [project-name] --tail
```

✅ Set Environment Variables:
```
vercel env add VARIABLE_NAME
```

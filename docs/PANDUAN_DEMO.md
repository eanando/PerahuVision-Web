# Panduan Demo PerahuVision Web

## 1. Menjalankan aplikasi di Windows

Buka terminal pertama pada folder proyek. Jika menggunakan environment GPU pengembangan yang sudah tersedia:

```powershell
D:\PerahuVision\.venv\Scripts\python.exe -m uvicorn server:app --host 127.0.0.1 --port 7860
```

Pastikan server menampilkan:

```text
Application startup complete.
Uvicorn running on http://127.0.0.1:7860
```

Buka `http://127.0.0.1:7860` di browser.

## 2. Memeriksa layanan

Buka `http://127.0.0.1:7860/health`. Respons yang diharapkan berisi `status: ok`, nama aplikasi, nama model, dan prompt.

Dokumentasi API tersedia pada `http://127.0.0.1:7860/docs`.

## 3. Membuat tautan demo publik sementara

Biarkan terminal Uvicorn tetap berjalan. Buka terminal PowerShell kedua pada folder yang berisi `cloudflared.exe`, kemudian:

```powershell
.\cloudflared.exe tunnel --url http://127.0.0.1:7860
```

Salin alamat `https://....trycloudflare.com` yang muncul. Quick Tunnel dapat diakses siapa saja yang memiliki URL, kecuali jika akses dibatasi dengan fitur autentikasi email. URL berhenti berfungsi ketika proses `cloudflared` dihentikan dan akan berubah ketika Quick Tunnel dibuat ulang.

Quick Tunnel sesuai untuk demo/pengujian sementara, bukan hosting permanen. Laptop, koneksi internet, Uvicorn, dan `cloudflared` harus aktif selama demo.

## 4. Mengakhiri demo

1. Tekan `Ctrl+C` pada terminal Cloudflare untuk menghentikan URL publik.
2. Tekan `Ctrl+C` pada terminal Uvicorn untuk menghentikan aplikasi lokal.

## 5. Checklist demonstrasi

- [ ] Halaman Beranda terbuka.
- [ ] Navigasi Klasifikasi, Jenis Perahu, Metodologi, dan Tentang dapat dibuka.
- [ ] Mode terang dan gelap dapat diganti.
- [ ] Foto perahu dapat diunggah dan dianalisis.
- [ ] Hasil menampilkan skor cosine similarity.
- [ ] Foto non-perahu dapat diuji untuk melihat pemeriksaan di luar kategori.
- [ ] Foto perahu dengan dua skor teratas berdekatan dapat diuji untuk melihat peringatan ambigu.
- [ ] Link publik dapat diakses dari perangkat lain selama tunnel aktif.

## 6. Batasan keamanan

Quick Tunnel tanpa autentikasi bersifat publik. Pengunjung dapat mengirim gambar dan menggunakan sumber daya komputer host. Jalankan hanya saat diperlukan, bagikan URL kepada audiens yang sesuai, jangan memasukkan data sensitif, dan hentikan tunnel setelah demo. Untuk penggunaan jangka panjang, siapkan hosting yang dikelola dengan autentikasi, HTTPS, pembatasan laju, pemantauan, dan kebijakan akses yang sesuai.

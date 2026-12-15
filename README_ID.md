# PerahuVision Web (FastAPI + HTML)

Versi web PerahuVision tanpa Streamlit. Backend tetap memakai OpenAI CLIP ViT-L/14, prompt E7, tiga kelas yang sama, cosine similarity, dan argmax. Antarmuka dibuat dengan HTML/CSS/JavaScript biasa; API menggunakan FastAPI.

## A. Menjalankan di laptop (cara paling cepat)

Aplikasi lokal sebelumnya sudah menggunakan `D:\PerahuVision\.venv` dengan PyTorch 2.5.1+cu121. Kita dapat memakai environment itu agar CUDA RTX 4050 tetap tersedia.

1. Ekstrak folder ini, misalnya ke `D:\PerahuVision_Web_Free`.
2. Buka PowerShell pada folder hasil ekstraksi.
3. Pasang dependensi web tanpa memasang ulang PyTorch:

```powershell
D:\PerahuVision\.venv\Scripts\python.exe -m pip install -r requirements-local-gpu.txt
```

4. Jalankan server:

```powershell
D:\PerahuVision\.venv\Scripts\python.exe -m uvicorn server:app --host 127.0.0.1 --port 7860
```

5. Buka `http://127.0.0.1:7860`.

Model akan diunduh saat klasifikasi pertama bila belum ada di cache. Model dan embedding teks akan disimpan satu kali per proses.

## B. Membagikan tautan publik gratis untuk demo sementara

Quick Tunnel Cloudflare memberi URL `trycloudflare.com` ke server lokal. Ini bukan hosting 24/7: laptop, internet, server Uvicorn, dan proses `cloudflared` harus tetap aktif. URL berubah saat tunnel dibuat ulang. Quick Tunnel ditujukan untuk pengujian/pengembangan, bukan produksi.

1. Pasang `cloudflared` di Windows (sekali saja):

```powershell
winget install --id Cloudflare.cloudflared
```

2. Biarkan server Uvicorn berjalan di terminal pertama.
3. Buka terminal PowerShell kedua dan jalankan:

```powershell
cloudflared tunnel --url http://localhost:7860
```

4. Salin URL `https://....trycloudflare.com` yang muncul. Itulah tautan demo untuk dibagikan.
5. Untuk menghentikan akses publik, tekan `Ctrl+C` pada terminal `cloudflared`. Untuk mematikan aplikasi, tekan `Ctrl+C` pada terminal Uvicorn.

Catatan privasi: siapa pun yang memiliki URL Quick Tunnel dapat membuka aplikasi dan mengirim gambar untuk diproses oleh laptopmu. Jangan bagikan tautan secara publik secara luas; matikan tunnel setelah demo.

## C. Hosting server gratis yang lebih permanen (Oracle Cloud Always Free)

Oracle Cloud Always Free menyediakan VM Ampere A1 ARM hingga total 2 OCPU dan 12 GB RAM per tenancy (di region home, tergantung ketersediaan kapasitas). Ini dapat memberi ruang RAM lebih lega untuk model daripada batas 2.7 GB yang dialami di Streamlit Community Cloud, tetapi VM ini CPU-only dan inferensi akan lebih lambat daripada RTX 4050. Oracle meminta kartu debit/kredit yang memenuhi syarat untuk verifikasi identitas; penggunaan di luar jatah Always Free dapat dikenakan biaya jika akun ditingkatkan, jadi pantau halaman biaya dan jatah.

Ringkasan langkah:

1. Buat akun Oracle Cloud Free Tier dan pilih region home yang tersedia.
2. Buat VM Ubuntu ARM (`VM.Standard.A1.Flex`) dengan 2 OCPU dan 12 GB RAM, jika kapasitas tersedia.
3. Atur aturan jaringan ingress TCP 7860 pada subnet/security list dan firewall VM.
4. Salin folder proyek ini ke VM (atau clone repository Git yang berisi folder ini).
5. Pasang Python 3.12, buat virtual environment, lalu:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

6. Jalankan untuk tes:

```bash
uvicorn server:app --host 0.0.0.0 --port 7860
```

7. Buka `http://PUBLIC_IP_VM:7860` setelah firewall dan aturan jaringan mengizinkan port tersebut.

Untuk server 24/7, jalankan Uvicorn sebagai `systemd` service dan gunakan reverse proxy HTTPS. Jangan membiarkan port aplikasi terbuka tanpa firewall. Perhatikan kebijakan idle-instance Oracle dan ketersediaan kapasitas A1.

## Konfigurasi

- Model: `ViT-L/14`
- Prompt: `E7`
- Kelas: Katinting, Bagan Perahu, Koli-koli
- Keputusan: cosine similarity tertinggi (`argmax`)
- Batas unggah: 15 MB
- Perangkat: otomatis CUDA bila tersedia; selain itu CPU

Skor cosine similarity bukan probabilitas atau jaminan prediksi benar.

# PerahuVision Web

**Aplikasi klasifikasi zero-shot citra perahu tradisional Sulawesi Tenggara** menggunakan OpenAI CLIP ViT-L/14, prompt E7, FastAPI, dan antarmuka HTML/CSS/JavaScript.

Repository: <https://github.com/eanando/PerahuVision-Web>

## Ringkasan

PerahuVision Web adalah aplikasi demonstrasi penelitian computer vision. Pengguna dapat mengunggah satu gambar, kemudian sistem membandingkan representasi gambar dengan representasi teks untuk tiga kelas perahu:

- **Katinting**
- **Bagan Perahu**
- **Koli-koli**

Aplikasi menggunakan model pralatih OpenAI CLIP **ViT-L/14** dengan strategi prompt **E7**. Model tidak dilatih ulang ketika pengguna mengunggah gambar. Antarmuka menyediakan Beranda, Klasifikasi, Jenis Perahu, Metodologi, Tentang, serta pilihan mode terang dan gelap.

## Tampilan hasil aplikasi

### Prediksi ambigu

Contoh ketika dua skor tertinggi sangat berdekatan. Sistem menampilkan kandidat tertinggi, tetapi meminta hasil ditinjau secara manual.

![Contoh hasil prediksi ambigu](docs/screenshots/classification-ambiguous.webp)

### Gambar di luar kategori

Contoh ketika skor kemiripan tertinggi berada di bawah ambang pemeriksaan awal. Sistem tidak memberikan prediksi kelas final.

![Contoh hasil gambar di luar kategori](docs/screenshots/classification-out-of-scope.webp)

> Screenshot di atas merupakan contoh demonstrasi aplikasi. Nilai yang terlihat bukan metrik akurasi keseluruhan model dan bukan probabilitas.

## Fitur

- Klasifikasi zero-shot menggunakan OpenAI CLIP ViT-L/14.
- Prompt E7 dengan dua deskripsi teks untuk setiap kelas.
- Perbandingan skor cosine similarity dan pemeringkatan kelas.
- Pemeriksaan heuristik gambar di luar kategori (*out-of-scope*).
- Peringatan hasil ambigu ketika selisih dua skor tertinggi terlalu kecil.
- Deteksi perangkat otomatis: CUDA jika tersedia, atau CPU.
- Antarmuka responsif untuk desktop dan perangkat seluler.
- Mode terang dan gelap.
- API FastAPI dengan dokumentasi interaktif di `/docs`.

## Arsitektur singkat

```text
Browser (HTML/CSS/JavaScript)
          |
          | POST /api/classify (multipart image)
          v
       FastAPI
          |
          v
 src/clip_engine.py  <---- src/prompts.py
          |                    |
          |              CLIP ViT-L/14
          |              Prompt E7
          v
 Image embedding + text embeddings
          |
          v
 Cosine similarity per class
          |
          v
 Argmax + pemeriksaan heuristik
          |
          v
 JSON result -> UI
```

## Menjalankan secara lokal

### Persyaratan

- Windows 10/11 atau Linux yang mendukung PyTorch.
- Python 3.12 direkomendasikan untuk lingkungan yang digunakan saat pengembangan.
- RAM dan ruang penyimpanan yang cukup untuk dependensi serta checkpoint CLIP.
- GPU NVIDIA dengan CUDA kompatibel direkomendasikan untuk inferensi lebih cepat; CPU juga didukung.

### Opsi A — Menggunakan environment GPU yang sudah ada

Dalam pengembangan proyek ini, environment lokal yang digunakan adalah `D:\PerahuVision\.venv` dengan PyTorch `2.5.1+cu121` dan torchvision `0.20.1+cu121`.

Dari folder proyek `PerahuVision_Web_Free`, jalankan PowerShell:

```powershell
D:\PerahuVision\.venv\Scripts\python.exe -m pip install -r requirements-local-gpu.txt
D:\PerahuVision\.venv\Scripts\python.exe -m uvicorn server:app --host 127.0.0.1 --port 7860
```

Kemudian buka:

- Aplikasi: <http://127.0.0.1:7860>
- Pemeriksaan kesehatan: <http://127.0.0.1:7860/health>
- Dokumentasi API: <http://127.0.0.1:7860/docs>

File `requirements-local-gpu.txt` **tidak memasang ulang PyTorch**. File ini mengasumsikan environment Python sudah memiliki versi PyTorch/torchvision yang sesuai dengan perangkat. Hal ini mencegah instalasi lokal CUDA terganti secara tidak sengaja.

### Opsi B — Membuat environment GPU baru

Buat dan aktifkan virtual environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

Pasang build PyTorch CUDA 12.1 yang sesuai dengan konfigurasi pengembangan proyek:

```powershell
python -m pip install torch==2.5.1+cu121 torchvision==0.20.1+cu121 --index-url https://download.pytorch.org/whl/cu121
python -m pip install -r requirements-local-gpu.txt
```

Jika konfigurasi CUDA pada komputer berbeda, pilih build PyTorch yang sesuai dengan driver dan perangkat dari panduan resmi PyTorch sebelum memasang dependensi aplikasi.

### Opsi C — Menjalankan pada CPU

Untuk environment CPU baru:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn server:app --host 127.0.0.1 --port 7860
```

Inferensi CPU dapat lebih lambat dibanding GPU. Jangan gunakan `requirements.txt` pada environment GPU yang sudah dikonfigurasi khusus CUDA tanpa memahami bahwa file tersebut memasang versi PyTorch/torchvision tersendiri.

## Cara menggunakan aplikasi

1. Buka halaman aplikasi pada browser.
2. Pilih menu **Klasifikasi**.
3. Unggah satu gambar perahu berformat JPG, PNG, WEBP, atau BMP.
4. Ukuran unggahan maksimum adalah **15 MB**.
5. Klik **Analisis gambar**.
6. Baca status keputusan, kandidat kelas, skor cosine similarity, perangkat yang digunakan, dan waktu inferensi.
7. Jika sistem menampilkan hasil ambigu, periksa gambar secara manual atau gunakan foto yang lebih jelas.

Model CLIP dan embedding teks dimuat sekali per proses aplikasi. Pada pemuatan pertama, checkpoint model dapat diunduh dan disimpan pada cache pengguna di `~/.cache/perahuvision/openai_clip`.

## Metode klasifikasi

1. Gambar dibaca, orientasi EXIF diperbaiki, dan dikonversi ke RGB.
2. Gambar dipraproses oleh transformasi CLIP.
3. Dua prompt E7 untuk setiap kelas diubah menjadi embedding teks.
4. Embedding teks setiap kelas dinormalisasi, dirata-ratakan, lalu dinormalisasi kembali.
5. Embedding gambar dinormalisasi.
6. Skor cosine similarity dihitung antara embedding gambar dan embedding masing-masing kelas.
7. Kandidat kelas dengan skor tertinggi diperoleh menggunakan `argmax`.
8. Pemeriksaan heuristik awal menentukan apakah hasil diterima, ambigu, atau mungkin di luar kategori.

Rincian prompt dan aturan keputusan tersedia di [`docs/METODOLOGI.md`](docs/METODOLOGI.md).

## Pemeriksaan gambar di luar kategori dan ambiguitas

Nilai awal yang digunakan aplikasi:

| Parameter | Nilai awal | Makna |
|---|---:|---|
| `PERAHUVISION_OOD_THRESHOLD` | `0.15` | Jika skor tertinggi lebih rendah dari nilai ini, hasil ditandai mungkin di luar kategori. |
| `PERAHUVISION_AMBIGUITY_MARGIN` | `0.01` | Jika selisih skor tertinggi dan kedua lebih rendah dari nilai ini, hasil ditandai ambigu. |

Kedua nilai tersebut adalah **ambang heuristik awal**, bukan ambang yang telah dikalibrasi atau divalidasi secara ilmiah. Nilai ini dapat menghasilkan *false rejection* (foto perahu ditolak) maupun *false acceptance* (foto non-perahu diterima). Kalibrasi memerlukan kumpulan gambar perahu dan non-perahu berlabel yang dipisahkan dari data pengembangan.

Nilai dapat diubah melalui environment variable sebelum server dijalankan. Contoh PowerShell:

```powershell
$env:PERAHUVISION_OOD_THRESHOLD = "0.15"
$env:PERAHUVISION_AMBIGUITY_MARGIN = "0.01"
$env:PERAHUVISION_DEVICE = "auto"
```

Pilihan perangkat `PERAHUVISION_DEVICE`: `auto`, `cuda`, atau `cpu`.

## API

| Method | Endpoint | Fungsi |
|---|---|---|
| `GET` | `/` | Menampilkan antarmuka web. |
| `GET` | `/health` | Mengembalikan status aplikasi, model, dan prompt. |
| `POST` | `/api/classify` | Mengklasifikasikan file gambar yang dikirim sebagai multipart form dengan field `file`. |
| `GET` | `/docs` | Dokumentasi interaktif API dari FastAPI. |

Format gambar yang diterima: JPEG, PNG, WEBP, BMP. Batas ukuran file: 15 MB.

## Struktur repository

```text
PerahuVision-Web/
├── server.py                     # Backend FastAPI dan endpoint
├── src/
│   ├── clip_engine.py             # Pemuatan CLIP, embedding, klasifikasi
│   └── prompts.py                 # Kelas dan dua prompt E7 per kelas
├── static/
│   └── index.html                 # Antarmuka web, navigasi, tema, hasil
├── docs/
│   ├── METODOLOGI.md              # Penjelasan metodologi dan batasan
│   └── screenshots/               # Screenshot contoh hasil
├── requirements.txt               # Dependensi server CPU
├── requirements-local-gpu.txt     # Dependensi aplikasi untuk environment GPU
├── install_local_gpu.bat          # Instal dependensi pada path environment yang disetel
├── run_local_gpu.bat              # Menjalankan server lokal
└── OCI_SYSTEMD_EXAMPLE.service    # Contoh unit systemd untuk deployment Linux
```

## Berbagi demo melalui Cloudflare Quick Tunnel

Quick Tunnel dapat memberikan URL publik sementara ke server lokal tanpa membeli domain. Jalankan Uvicorn pada terminal pertama, lalu pada terminal kedua:

```powershell
cloudflared tunnel --url http://127.0.0.1:7860
```

Salin URL `https://....trycloudflare.com` yang muncul pada terminal. Untuk menghentikan akses publik, hentikan proses `cloudflared` dengan `Ctrl+C`; untuk menghentikan aplikasi, hentikan proses Uvicorn dengan `Ctrl+C`.

**Penting:** Quick Tunnel ditujukan untuk pengujian dan pengembangan, bukan hosting produksi atau layanan 24/7. URL bersifat acak dan berubah saat tunnel dibuat ulang. Siapa pun yang memiliki URL dapat membuka aplikasi dan mengirim gambar untuk diproses oleh komputer host. Laptop, koneksi internet, Uvicorn, dan `cloudflared` harus tetap aktif selama demo. Jangan mengunggah gambar atau data sensitif. Lihat [dokumentasi Quick Tunnels Cloudflare](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/).

## Konteks penelitian dan batas cakupan

Aplikasi ini merupakan demonstrasi implementasi konfigurasi terpilih dari penelitian terkait:

> **Analisis Pengaruh Variasi Prompt dan Arsitektur Model Vision-Language CLIP terhadap Kinerja Klasifikasi Zero-Shot Citra Perahu Tradisional di Sulawesi Tenggara.**

Repository aplikasi ini menjalankan satu konfigurasi inferensi, yaitu **CLIP ViT-L/14 + prompt E7**. Repository ini bukan keseluruhan pipeline eksperimen perbandingan empat arsitektur dan sembilan variasi prompt. Notebook eksperimen, dataset penelitian, dan seluruh hasil evaluasi tidak disertakan di repository aplikasi ini.

Aplikasi tidak melakukan fine-tuning pada saat inferensi. Skor cosine similarity adalah ukuran kedekatan embedding gambar dan teks; skor tersebut **bukan probabilitas, confidence terkalibrasi, atau akurasi**.

## Batasan dan penggunaan yang bertanggung jawab

- Klasifikasi hanya mencakup tiga kelas yang tercantum di atas.
- Hasil sensitif terhadap kualitas, sudut, pencahayaan, jarak, latar belakang, dan keterlihatan bentuk perahu.
- Gambar yang memuat banyak objek atau menampilkan perahu secara kecil dapat menghasilkan skor yang sulit ditafsirkan.
- Ambang Open-Set dan ambiguitas belum tervalidasi; hasil sebaiknya ditinjau manusia.
- Server saat ini memproses unggahan untuk inferensi dan tidak menyediakan autentikasi, pembatasan laju, atau kontrol akses pengguna.
- Jangan mengekspos server ke internet secara langsung untuk penggunaan produksi tanpa autentikasi, HTTPS/reverse proxy, pembatasan permintaan, dan pengamanan tambahan.

## Referensi teknis

- [OpenAI CLIP repository](https://github.com/openai/CLIP)
- [FastAPI documentation](https://fastapi.tiangolo.com/)
- [FastAPI automatic API docs](https://fastapi.tiangolo.com/tutorial/first-steps/#interactive-api-docs)
- [Cloudflare Quick Tunnels](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/)

## Lisensi

Belum ada file lisensi yang ditetapkan pada repository ini. Penggunaan ulang kode dan aset harus mengikuti ketentuan lisensi masing-masing dependensi dan materi pihak ketiga.

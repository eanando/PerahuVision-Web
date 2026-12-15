# Metodologi PerahuVision Web

Dokumen ini menjelaskan alur inferensi yang diimplementasikan dalam `src/clip_engine.py`, `src/prompts.py`, dan `server.py`.

## 1. Konfigurasi model

| Komponen | Konfigurasi aplikasi |
|---|---|
| Model | OpenAI CLIP ViT-L/14 |
| Strategi prompt | E7 |
| Jenis inferensi | Zero-shot image classification |
| Kelas | Katinting, Bagan Perahu, Koli-koli |
| Fine-tuning saat inferensi | Tidak dilakukan |
| Perangkat | CUDA jika tersedia, jika tidak CPU (dapat diatur melalui environment variable) |

Model CLIP merupakan model vision-language pralatih yang memetakan gambar dan teks ke ruang embedding bersama. Aplikasi ini tidak memperbarui bobot model ketika pengguna mengunggah gambar.

## 2. Kelas dan prompt E7

Setiap kelas direpresentasikan oleh dua deskripsi teks berbahasa Inggris. Daftar berikut disalin dari konfigurasi `src/prompts.py`.

### Katinting

1. `A photo of a long wooden motorboat with an outboard engine and a seat at the stern.`
2. `A photo of a long painted wooden boat with a motor and a propeller shaft at the back.`

### Bagan Perahu

1. `A traditional bagan lift-net fishing boat with a large raised rectangular frame supported by tall poles above the hull.`
2. `A photo of a fishing vessel with a broad elevated net-support platform and several tall upright poles forming a clear framework.`

### Koli-koli

1. `A photo of a koli-koli, a small wooden canoe moved by a paddle.`
2. `A small narrow wooden canoe propelled by a paddle.`

## 3. Pembentukan embedding teks kelas

Untuk setiap kelas, aplikasi melakukan:

1. Tokenisasi dua deskripsi menggunakan tokenizer CLIP.
2. Encoding teks melalui text encoder CLIP.
3. Normalisasi setiap embedding teks.
4. Rata-rata dua embedding untuk menghasilkan satu vektor representasi kelas.
5. Normalisasi kembali vektor rata-rata tersebut.

Hasil akhirnya adalah tiga embedding teks kelas: satu untuk Katinting, satu untuk Bagan Perahu, dan satu untuk Koli-koli. `load_clip_assets()` menggunakan cache fungsi agar model, preprocessing, dan embedding teks dimuat satu kali per proses aplikasi.

## 4. Pembentukan embedding gambar

Ketika gambar diterima, API:

1. Memeriksa format file dan ukuran maksimum.
2. Membaca gambar dan memperbaiki orientasi EXIF.
3. Mengonversi gambar menjadi RGB.
4. Menerapkan preprocessing yang disediakan oleh CLIP.
5. Meng-encode gambar menggunakan image encoder CLIP.
6. Menormalisasi embedding gambar.

Format yang diterima adalah JPEG, PNG, WEBP, dan BMP dengan ukuran maksimum 15 MB.

## 5. Cosine similarity dan kandidat kelas

Karena embedding gambar dan embedding teks kelas telah dinormalisasi, cosine similarity dihitung sebagai hasil dot product antara embedding gambar dan setiap embedding kelas:

\[
 s_i = \hat{v}_{image}^{\top}\hat{v}_{text,i}
\]

Nilai terbesar menentukan kandidat kelas:

\[
 i^* = \operatorname{argmax}_i(s_i)
\]

Skor cosine similarity adalah ukuran kedekatan dua vektor embedding. Skor ini bukan probabilitas, bukan confidence yang telah dikalibrasi, dan bukan nilai akurasi.

## 6. Pemeriksaan out-of-scope dan ambiguitas

Setelah skor diurutkan, aplikasi menghitung:

- `top_score`: skor tertinggi.
- `second_score`: skor tertinggi kedua.
- `margin = top_score - second_score`: jarak antara dua kandidat teratas.

Aplikasi kemudian menggunakan dua aturan heuristik secara berurutan:

| Kondisi | `decision_status` | Perilaku UI |
|---|---|---|
| `top_score < 0.15` | `out_of_scope` | Tidak ada prediksi kelas final; kandidat tertinggi hanya ditampilkan sebagai informasi. |
| `top_score >= 0.15` dan `margin < 0.01` | `ambiguous` | Kandidat tertinggi ditampilkan sebagai kandidat yang perlu ditinjau manual. |
| Selain dua kondisi di atas | `accepted` | Kandidat tertinggi ditampilkan sebagai prediksi kelas. |

Nilai default dapat dikonfigurasi melalui:

- `PERAHUVISION_OOD_THRESHOLD` (default `0.15`)
- `PERAHUVISION_AMBIGUITY_MARGIN` (default `0.01`)

Contoh PowerShell:

```powershell
$env:PERAHUVISION_OOD_THRESHOLD = "0.15"
$env:PERAHUVISION_AMBIGUITY_MARGIN = "0.01"
$env:PERAHUVISION_DEVICE = "auto"
```

### Peringatan validitas

Ambang `0.15` dan `0.01` adalah heuristik awal untuk demonstrasi aplikasi. Ambang tersebut belum divalidasi secara ilmiah atau dikalibrasi dengan kumpulan data berlabel yang dirancang khusus untuk evaluasi open-set. Karena itu, aplikasi dapat mengalami:

- **False rejection:** gambar perahu yang valid ditandai di luar kategori.
- **False acceptance:** gambar non-perahu tidak tertolak oleh pemeriksaan awal.
- **Ambiguity warning:** dua kelas mendapatkan skor berdekatan sehingga hasil perlu ditinjau.

Kalibrasi yang lebih kuat memerlukan kumpulan gambar perahu (*in-scope*) dan non-perahu (*out-of-scope*) yang berlabel, dipisahkan dari data pengembangan. Evaluasi sebaiknya melaporkan konsekuensi kedua jenis kesalahan, bukan hanya satu angka ambang.

## 7. Alur API

```text
POST /api/classify
       |
       v
Validasi tipe dan ukuran file
       |
       v
Baca gambar, EXIF transpose, RGB
       |
       v
Muat/call cache model dan embedding E7
       |
       v
Encode image -> normalize embedding
       |
       v
Cosine similarity ke 3 embedding kelas
       |
       v
Ranking + argmax + heuristik OOD/ambiguity
       |
       v
JSON response -> browser menampilkan hasil
```

Endpoint yang tersedia:

| Method | Path | Keterangan |
|---|---|---|
| `GET` | `/` | Antarmuka web. |
| `GET` | `/health` | Status layanan, nama model, dan prompt. |
| `POST` | `/api/classify` | Inferensi gambar; field unggahan multipart bernama `file`. |
| `GET` | `/docs` | Dokumentasi API interaktif FastAPI. |

## 8. Ruang lingkup penelitian

Aplikasi ini memperlihatkan konfigurasi inferensi terpilih **ViT-L/14 + E7**. Aplikasi tidak menjalankan eksperimen variasi prompt E1–E9 atau perbandingan beberapa arsitektur model pada saat runtime. Proses inferensi tidak melakukan fine-tuning. Notebook eksperimen dan dataset penelitian dikelola terpisah dan tidak disertakan dalam repository aplikasi.

Judul penelitian terkait:

> Analisis Pengaruh Variasi Prompt dan Arsitektur Model Vision-Language CLIP terhadap Kinerja Klasifikasi Zero-Shot Citra Perahu Tradisional di Sulawesi Tenggara.

## 9. Catatan interpretasi

- Hasil klasifikasi bergantung pada kualitas dan komposisi gambar, sudut pengambilan, jarak, pencahayaan, latar belakang, dan keterlihatan ciri perahu.
- Jika gambar memuat beberapa objek atau bentuk perahu tidak dominan, skor dapat sulit diinterpretasikan.
- Status `accepted` hanya berarti gambar melewati dua aturan heuristik aplikasi dan kandidat teratas dipilih; bukan jaminan bahwa prediksi benar.
- Semua hasil demonstrasi sebaiknya ditinjau manusia.

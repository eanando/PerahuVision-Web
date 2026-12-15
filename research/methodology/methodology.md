# Metodologi Penelitian

## 1. Tujuan

Notebook menguji variasi prompt dan membandingkan konfigurasi model vision-language CLIP untuk klasifikasi zero-shot citra perahu tradisional di Sulawesi Tenggara. Analisis juga mengamati interaksi antara pilihan model dan prompt.

## 2. Kelas dan dataset

Tiga kelas yang digunakan:

- `katinting`
- `bagan perahu`
- `koli-koli`

Dataset pengembangan dibaca dari Google Drive pada folder `dataset perahu comvis/`. Setelah audit file valid dan duplikasi identik, notebook mencatat 148 citra unik dengan distribusi:

| Kelas | Jumlah citra |
|---|---:|
| Katinting | 50 |
| Bagan Perahu | 48 |
| Koli-koli | 50 |
| **Total** | **148** |

Audit duplikasi menggunakan SHA-256. Pemeriksaan ini mendeteksi file yang identik byte-for-byte, bukan gambar serupa yang telah diubah ukuran atau dikompresi ulang. File sumber tidak dihapus.

## 3. Model

Empat checkpoint pretrained dari implementasi resmi OpenAI CLIP yang dibandingkan:

| Model | Keluarga | Peran dalam eksperimen |
|---|---|---|
| ViT-B/32 | Vision Transformer | Baseline |
| ViT-B/16 | Vision Transformer | Pembanding |
| ViT-L/14 | Vision Transformer | Pembanding |
| RN50 | ResNet | Pembanding |

Seluruh model digunakan dalam kondisi frozen. Tidak dilakukan fine-tuning, optimizer, epoch, atau pelatihan classifier. Preprocessing citra mengikuti transform bawaan checkpoint masing-masing.

## 4. Variasi prompt

Sembilan variasi prompt E1–E9 dipertahankan persis seperti yang didefinisikan pada notebook v9. Secara ringkas, variasinya mencakup nama kelas sederhana, bahasa Indonesia, deskripsi visual, ensemble deskripsi, serta perubahan deskripsi yang menekankan ciri visual kelas tertentu.

Untuk satu kelas yang memiliki lebih dari satu prompt, embedding teks setiap prompt dinormalisasi, dirata-ratakan, kemudian dinormalisasi kembali. Urutan kelas pada notebook adalah Katinting, Bagan Perahu, dan Koli-koli.

## 5. Alur zero-shot

1. Memuat gambar dan mengaudit file yang gagal dibaca serta duplikasi identik.
2. Memuat satu checkpoint CLIP pada satu waktu.
3. Menghasilkan embedding citra dan embedding teks untuk prompt E1–E9.
4. Menormalisasi embedding fitur.
5. Menghitung dot product antara embedding yang telah dinormalisasi; operasi ini ekuivalen dengan cosine similarity.
6. Memilih kelas dengan skor similarity tertinggi (`argmax`).
7. Menyimpan matriks similarity dan prediksi untuk 4 × 9 = 36 kombinasi.
8. Menghitung metrik klasifikasi dan analisis lanjutan.

Embedding gambar disimpan di CPU agar empat model tidak perlu aktif bersamaan pada GPU. Ukuran batch citra default pada notebook adalah 4.

## 6. Rancangan evaluasi

Notebook memisahkan empat analisis:

**A. Perbandingan retrospektif 36 kombinasi.** Setiap model–prompt menghasilkan prediksi deterministik pada seluruh citra unik dataset pengembangan. Karena tidak ada fitting atau penyesuaian model pada fold, bagian ini bukan cross-validation dan bukan OOF.

**B. Analisis faktor prompt, model, dan interaksi.** Rata-rata metrik dihitung lintas model untuk setiap prompt, serta lintas prompt untuk setiap model. Heatmap menampilkan metrik tiap pasangan.

**C. McNemar berpasangan.** Uji McNemar eksak diterapkan pada seluruh 630 pasangan kandidat dan p-value dikoreksi menggunakan metode Holm. Analisis ini dinyatakan eksploratif karena kandidat diperingkat setelah melihat dataset dan prompt telah dikembangkan secara iteratif.

**D. Nested Stratified 5-Fold.** Pada setiap outer fold, inner 5-fold memilih satu pasangan model–prompt berdasarkan accuracy, kemudian macro F1. Pasangan terpilih dinilai pada outer test fold. Prediksi CLIP sendiri tetap deterministik dan frozen; proses fold mengevaluasi prosedur pemilihan kandidat, bukan melatih ulang model.

## 7. Analisis folder eksternal lama

Folder `eksternal/` lama diperiksa dengan SHA-256 terhadap dataset pengembangan dan terhadap duplikasi internal. Notebook mencatat 30 gambar sebelum audit, 0 exact overlap terhadap dataset pengembangan, 0 duplikasi internal, dan 30 gambar tersisa (10 per kelas).

Namun, foto-foto tersebut pernah dilihat/digunakan dalam eksperimen terdahulu. Karena itu, hasilnya hanya analisis eksploratif dan tidak boleh disebut uji eksternal independen.

## 8. Batasan metodologis

- Prompt E1–E9 dikembangkan secara iteratif setelah melihat hasil eksperimen terdahulu pada dataset yang sama. CV yang lebih terstruktur tidak menghapus paparan historis tersebut.
- Kandidat terbaik dipilih pada dataset pengembangan yang sama, sehingga skornya berpotensi optimistis.
- StratifiedKFold mempertahankan proporsi label, tetapi tidak mengelompokkan citra menurut identitas perahu atau sesi pengambilan gambar. Korelasi antarfoto dari objek/sesi yang sama mungkin terjadi.
- Perbandingan mencakup perbedaan checkpoint, keluarga model, ukuran, encoder, dan preprocessing. Hasil tidak mengisolasi efek satu komponen arsitektur saja.
- Diperlukan foto baru yang belum pernah digunakan dalam pengembangan prompt untuk evaluasi generalisasi yang lebih kuat.

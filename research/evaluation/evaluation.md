# Hasil Evaluasi dan Interpretasi

> Semua angka berikut berasal dari output yang tersimpan pada `CLIP_Perahu_Sultra_Final.ipynb`. Perbandingan 36 kombinasi merupakan evaluasi retrospektif pada dataset pengembangan, bukan pengujian independen.

## 1. Kandidat terbaik pada dataset pengembangan

Kombinasi teratas berdasarkan urutan pemilihan accuracy, kemudian macro F1 adalah **OpenAI CLIP ViT-L/14 + prompt E7**.

| Metrik | Hasil |
|---|---:|
| Accuracy | 91,89% (136/148) |
| Macro F1 | 91,96% |
| Weighted F1 | 91,91% |

### Metrik per kelas

| Kelas | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| Katinting | 85,45% | 94,00% | 89,52% | 50 |
| Bagan Perahu | 95,83% | 95,83% | 95,83% | 48 |
| Koli-koli | 95,56% | 86,00% | 90,53% | 50 |

Kandidat teratas memiliki 12 prediksi salah yang ditandai notebook untuk audit manual.

## 2. Rata-rata accuracy per prompt

Nilai adalah rata-rata accuracy lintas empat konfigurasi model pada dataset pengembangan.

| Prompt | Mean accuracy |
|---|---:|
| E1 | 61,32% |
| E2 | 37,50% |
| E3 | 77,70% |
| E4 | 50,51% |
| E5 | 76,86% |
| E6 | 85,47% |
| E7 | 84,46% |
| E8 | 82,09% |
| E9 | 84,63% |

E6 memiliki rata-rata accuracy tertinggi lintas empat model. Namun, kombinasi tunggal tertinggi tetap ViT-L/14 + E7. Ini menunjukkan bahwa nilai rata-rata prompt lintas model tidak sama dengan kombinasi model–prompt terbaik.

## 3. Rata-rata accuracy per model

Nilai adalah rata-rata accuracy lintas sembilan prompt pada dataset pengembangan.

| Model | Mean accuracy |
|---|---:|
| ViT-B/32 | 69,97% |
| ViT-B/16 | 67,72% |
| ViT-L/14 | 77,33% |
| RN50 | 69,67% |

Rata-rata tersebut hanya menggambarkan checkpoint dan prompt yang diuji. Nilai tidak membuktikan bahwa ukuran model atau satu komponen arsitektur tertentu sendirian menyebabkan perbedaan kinerja.

## 4. Nested Stratified 5-Fold

Notebook mencatat ViT-L/14 + E7 terpilih pada kelima outer fold. Metrik pooled untuk prosedur seleksi nested pada output notebook adalah:

| Metrik | Hasil |
|---|---:|
| Accuracy | 91,89% (136/148) |
| Macro F1 | 91,96% |
| Weighted F1 | 91,91% |

Interpretasi harus mengikuti catatan notebook: model zero-shot tetap frozen dan deterministik; fold digunakan untuk mengevaluasi aturan pemilihan pasangan model–prompt, bukan untuk melatih ulang CLIP. Karena prompt pernah dikembangkan secara iteratif menggunakan hasil dataset yang sama, hasil nested tetap retrospektif.

## 5. Uji McNemar berpasangan

Notebook menjalankan 630 perbandingan pasangan (36 pilih 2) dan mengoreksi p-value dengan Holm. Hasil dinyatakan eksploratif karena kandidat diperingkat pada dataset yang sama. Koreksi Holm tidak menghilangkan bias seleksi kandidat atau ketergantungan antar-foto.

Perbandingan terarah antara kandidat terbaik ViT-L/14 + E7 dan baseline ViT-B/32 + E6 pada output notebook menghasilkan p McNemar eksak 0,133801. Notebook sendiri mengingatkan agar p-value tidak diperlakukan sebagai bukti generalisasi.

## 6. Folder eksternal lama — eksploratif saja

| Keterangan | Hasil |
|---|---:|
| Foto valid sebelum audit hash | 30 |
| Exact overlap dengan dataset pengembangan | 0 |
| Duplikat identik internal folder eksternal | 0 |
| Foto tersisa untuk analisis | 30 |
| Katinting / Bagan Perahu / Koli-koli | 10 / 10 / 10 |
| Accuracy ViT-L/14 + E7 | 70,00% (21/30) |
| Macro F1 | 67,78% |
| Weighted F1 | 67,78% |

**Peringatan:** 30 foto lama tersebut telah dilihat/digunakan dalam eksperimen terdahulu. Hasil 70% ini bukan uji eksternal independen dan hanya boleh disebut analisis eksploratif.

### Metrik per kelas pada folder eksternal lama

| Kelas | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| Katinting | 80,00% | 40,00% | 53,33% | 10 |
| Bagan Perahu | 66,67% | 100,00% | 80,00% | 10 |
| Koli-koli | 70,00% | 70,00% | 70,00% | 10 |

## 7. Batasan dan rekomendasi pelaporan

1. Sebut hasil 36 kombinasi sebagai evaluasi retrospektif pada dataset pengembangan; jangan menyebutnya outer OOF atau cross-validation.
2. Laporkan nested CV sebagai evaluasi prosedur seleksi, dengan catatan keterbatasan historis pengembangan prompt.
3. Sebut hasil folder eksternal lama sebagai analisis eksploratif, bukan uji independen.
4. Cantumkan kemungkinan korelasi foto dari perahu atau sesi yang sama karena split dilakukan berdasarkan label, bukan grup objek/sesi.
5. Untuk klaim generalisasi, kumpulkan foto baru yang belum digunakan saat pengembangan prompt, idealnya dengan pemisahan berdasarkan identitas perahu atau sesi pengambilan gambar.
6. Lakukan audit manual terhadap 12 kesalahan kandidat teratas dan verifikasi label berdasarkan sumber/identitas objek, bukan hanya prediksi model.

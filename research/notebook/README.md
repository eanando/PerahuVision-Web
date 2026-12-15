# Notebook Eksperimen CLIP

File `CLIP_Perahu_Sultra_Final.ipynb` adalah notebook revisi akademik yang diunggah untuk dokumentasi repository.

## Isi notebook

1. Instalasi OpenAI CLIP dan pemeriksaan lingkungan.
2. Koneksi Google Drive dan konfigurasi dataset.
3. Definisi prompt E1–E9.
4. Audit file dataset dan duplikasi identik berbasis SHA-256.
5. Pembuatan embedding gambar dan teks.
6. Perbandingan empat model × sembilan prompt.
7. Evaluasi retrospektif 36 kombinasi.
8. Analisis rata-rata prompt, model, dan interaksi.
9. Metrik per kelas, confusion matrix, dan audit kesalahan.
10. McNemar berpasangan dengan koreksi Holm (eksploratif).
11. Nested Stratified 5-Fold untuk prosedur pemilihan pasangan.
12. Audit folder eksternal lama (eksploratif).
13. Ekspor laporan dan file hasil.

## Menjalankan

Notebook ditujukan untuk Google Colab. Hubungkan Google Drive dan siapkan:

```text
MyDrive/
└── dataset perahu comvis/
    ├── katinting/
    ├── bagan perahu/
    ├── koli-koli/
    └── eksternal/   # opsional; foto lama, eksploratif saja
```

Jalankan semua sel berurutan dari awal sampai akhir pada satu runtime. Notebook membuat subfolder output dengan ID run baru pada `MyDrive/hasil evaluasi comvis clip perahu/`.

Notebook yang disimpan di repository berisi kode dan output eksekusi yang tersedia pada saat pengunggahan. Untuk mereproduksi hasil, jalankan kembali menggunakan dataset dan lingkungan yang sesuai.

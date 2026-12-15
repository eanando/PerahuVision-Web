# Research Documentation — PerahuVision

Folder `research/` menyimpan notebook eksperimen dan dokumentasi penelitian yang mendasari aplikasi PerahuVision Web.

## Struktur

```text
research/
├── notebook/
│   ├── CLIP_Perahu_Sultra_Final.ipynb
│   └── README.md
├── methodology/
│   └── methodology.md
├── evaluation/
│   └── evaluation.md
├── figures/
│   ├── heatmap_accuracy_4x9.png
│   ├── heatmap_macro_f1_4x9.png
│   ├── confusion_matrix_nested_selection.png
│   └── README.md
└── README.md
```

## Ringkasan penelitian

Penelitian mengevaluasi klasifikasi zero-shot citra tiga jenis perahu tradisional Sulawesi Tenggara: Katinting, Bagan Perahu, dan Koli-koli. Eksperimen membandingkan empat checkpoint OpenAI CLIP (`ViT-B/32`, `ViT-B/16`, `ViT-L/14`, dan `RN50`) dengan sembilan variasi prompt (E1–E9), sehingga terdapat 36 kombinasi model–prompt.

Notebook menggunakan model pretrained dalam kondisi frozen. Tidak dilakukan fine-tuning, optimizer, epoch, atau pelatihan classifier. Prediksi didasarkan pada cosine similarity antara embedding citra dan embedding teks.

## Hasil utama yang tercatat pada notebook

- Dataset pengembangan setelah audit: 148 citra unik.
- Distribusi kelas: Katinting 50, Bagan Perahu 48, Koli-koli 50.
- Kombinasi teratas secara deskriptif: ViT-L/14 + E7.
- Accuracy: 91,89% (136 benar dari 148 citra).
- Macro F1: 91,96%; Weighted F1: 91,91%.

Nilai tersebut adalah hasil evaluasi pada dataset pengembangan yang juga digunakan dalam proses pengembangan prompt. Karena kandidat terbaik dipilih dari data yang sama dan prompt dikembangkan secara iteratif, skor kandidat teratas berpotensi optimistis. Hasil ini tidak boleh dipresentasikan sebagai estimasi independen atas generalisasi.

## Cara membaca hasil

- `methodology/methodology.md`: rancangan eksperimen dan alur zero-shot.
- `evaluation/evaluation.md`: hasil angka, evaluasi nested selection, dan keterbatasan interpretasi.
- `figures/`: grafik PNG yang diekstrak langsung dari output notebook.
- `notebook/`: notebook eksperimen lengkap beserta output yang tersimpan di dalamnya.

## Menjalankan notebook

Notebook dirancang untuk Google Colab dan membaca dataset dari Google Drive pada path `MyDrive/dataset perahu comvis/`. Struktur folder kelas harus berisi `katinting/`, `bagan perahu/`, dan `koli-koli/`. Folder `eksternal/` lama bersifat opsional dan hasilnya hanya dilaporkan secara eksploratif.

Jalankan seluruh sel dari atas ke bawah dalam satu runtime. Hasil setiap eksekusi ditulis ke folder run baru pada `MyDrive/hasil evaluasi comvis clip perahu/`.

## Batasan penting

1. Perbandingan seluruh 36 kombinasi adalah evaluasi retrospektif langsung pada dataset pengembangan, bukan outer OOF atau cross-validation.
2. Nested Stratified 5-Fold mengevaluasi prosedur pemilihan pasangan model–prompt; ia tidak melatih ulang CLIP. Karena pengembangan E1–E9 pernah menggunakan hasil pada dataset yang sama, nested result tetap retrospektif.
3. Stratified fold membagi berdasarkan label, bukan identitas perahu atau sesi pengambilan gambar. Foto dari perahu/sesi yang sama berpotensi berkorelasi.
4. Folder eksternal lama berisi 30 foto yang pernah dilihat/digunakan dalam eksperimen terdahulu. Hasilnya bukan uji eksternal independen.
5. Pemeriksaan SHA-256 mendeteksi duplikasi identik secara byte, bukan near-duplicate akibat resize atau kompresi.
6. Perbandingan checkpoint melibatkan konfigurasi model, encoder, ukuran, dan preprocessing berbeda. Hasil tidak membuktikan bahwa satu komponen arsitektur tertentu sendirian menyebabkan perbedaan kinerja.

Lihat dokumen metodologi dan evaluasi sebelum mengutip angka hasil penelitian.

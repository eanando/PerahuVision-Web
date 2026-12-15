"""Konfigurasi kelas dan prompt E7 yang dipertahankan dari notebook penelitian."""

APP_TITLE = "PerahuVision"
MODEL_NAME = "ViT-L/14"
MODEL_PROVIDER = "OpenAI CLIP"
PROMPT_NAME = "E7"

CLASSES = ["Katinting", "Bagan Perahu", "Koli-koli"]

# Urutan kelas harus sama dengan CLASSES.
# E7: deskripsi Katinting diperbarui dari E6, sedangkan Bagan dan Koli-koli
# dipertahankan dari E6. Teks berikut disalin dari notebook final penelitian.
E7_PROMPTS = {
    "Katinting": [
        "A photo of a long wooden motorboat with an outboard engine and a seat at the stern.",
        "A photo of a long painted wooden boat with a motor and a propeller shaft at the back.",
    ],
    "Bagan Perahu": [
        "A traditional bagan lift-net fishing boat with a large raised rectangular frame supported by tall poles above the hull.",
        "A photo of a fishing vessel with a broad elevated net-support platform and several tall upright poles forming a clear framework.",
    ],
    "Koli-koli": [
        "A photo of a koli-koli, a small wooden canoe moved by a paddle.",
        "A small narrow wooden canoe propelled by a paddle.",
    ],
}

CLASS_NOTES = {
    "Katinting": (
        "Deskripsi E7 menggambarkan perahu kayu panjang dengan mesin tempel atau motor "
        "serta kursi di buritan, termasuk deskripsi poros/baling-baling panjang di belakang."
    ),
    "Bagan Perahu": (
        "Deskripsi E7 menggambarkan perahu penangkap ikan dengan kerangka jaring angkat "
        "yang lebar dan terangkat, ditopang tiang-tiang tinggi di atas lambung."
    ),
    "Koli-koli": (
        "Deskripsi E7 menggambarkan kano/perahu kayu kecil dan ramping yang digerakkan "
        "dengan dayung."
    ),
}

assert list(E7_PROMPTS.keys()) == CLASSES
assert all(len(E7_PROMPTS[label]) == 2 for label in CLASSES)

"""Backend OpenAI CLIP ViT-L/14 + prompt E7 tanpa ketergantungan Streamlit."""
from __future__ import annotations

import os
import threading
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image, ImageOps

from src.prompts import CLASSES, E7_PROMPTS, MODEL_NAME


def _select_device() -> torch.device:
    mode = os.getenv("PERAHUVISION_DEVICE", "auto").strip().lower()
    if mode not in {"auto", "cpu", "cuda"}:
        raise ValueError("PERAHUVISION_DEVICE harus bernilai auto, cpu, atau cuda.")
    if mode == "cuda":
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA diminta tetapi tidak tersedia. Gunakan PERAHUVISION_DEVICE=auto atau cpu.")
        return torch.device("cuda:0")
    if mode == "cpu":
        return torch.device("cpu")
    return torch.device("cuda:0" if torch.cuda.is_available() else "cpu")


DEVICE = _select_device()
MODEL_CACHE_DIR = Path.home() / ".cache" / "perahuvision" / "openai_clip"
MODEL_CACHE_DIR.mkdir(parents=True, exist_ok=True)
_LOAD_LOCK = threading.Lock()

# Ambang heuristik awal untuk demonstrasi, bukan hasil kalibrasi ilmiah.
# Kalibrasikan menggunakan gambar perahu dan non-perahu berlabel yang terpisah.
try:
    OOD_SIMILARITY_THRESHOLD = float(os.getenv("PERAHUVISION_OOD_THRESHOLD", "0.15"))
    AMBIGUITY_MARGIN_THRESHOLD = float(os.getenv("PERAHUVISION_AMBIGUITY_MARGIN", "0.01"))
except ValueError as exc:
    raise ValueError("Ambang PerahuVision harus berupa angka desimal yang valid.") from exc

if not (-1.0 <= OOD_SIMILARITY_THRESHOLD <= 1.0):
    raise ValueError("PERAHUVISION_OOD_THRESHOLD harus berada pada rentang -1 sampai 1.")
if not (0.0 <= AMBIGUITY_MARGIN_THRESHOLD <= 2.0):
    raise ValueError("PERAHUVISION_AMBIGUITY_MARGIN harus berada pada rentang 0 sampai 2.")

if DEVICE.type == "cpu":
    try:
        torch.set_num_threads(max(1, min(2, os.cpu_count() or 2)))
    except RuntimeError:
        pass


def get_device_label() -> str:
    return f"GPU · {torch.cuda.get_device_name(DEVICE)}" if DEVICE.type == "cuda" else "CPU"


def normalize_features(features: torch.Tensor) -> torch.Tensor:
    return F.normalize(features.float(), dim=-1)


@lru_cache(maxsize=1)
def load_clip_assets() -> tuple[Any, Any, torch.Tensor, dict[str, Any]]:
    """Muat model dan embedding teks E7 sekali per proses aplikasi."""
    with _LOAD_LOCK:
        try:
            import clip
        except ImportError as exc:
            raise RuntimeError(
                "OpenAI CLIP belum terpasang. Jalankan pip install git+https://github.com/openai/CLIP.git"
            ) from exc

        model, preprocess = clip.load(
            MODEL_NAME,
            device=DEVICE,
            jit=True,
            download_root=str(MODEL_CACHE_DIR),
        )
        model.eval()
        # JIT mode returns a ScriptModule, which does not support requires_grad_().
        # torch.inference_mode() below already disables gradient tracking for inference.

        class_vectors: list[torch.Tensor] = []
        with torch.inference_mode():
            for class_name in CLASSES:
                tokens = clip.tokenize(E7_PROMPTS[class_name]).to(DEVICE)
                prompt_features = normalize_features(model.encode_text(tokens))
                mean_vector = prompt_features.mean(dim=0, keepdim=True)
                class_vectors.append(normalize_features(mean_vector))

        text_features = torch.cat(class_vectors, dim=0).to(DEVICE)
        parameter_count = int(sum(parameter.numel() for parameter in model.parameters()))
        model_info = {
            "model": MODEL_NAME,
            "provider": "OpenAI CLIP",
            "parameters": parameter_count,
            "parameters_millions": parameter_count / 1_000_000,
            "device": get_device_label(),
            "prompt": "E7",
        }
        return model, preprocess, text_features, model_info


def prepare_image(image: Image.Image) -> Image.Image:
    return ImageOps.exif_transpose(image).convert("RGB")


def classify_image(
    image: Image.Image,
    model: Any,
    preprocess: Any,
    text_features: torch.Tensor,
) -> dict[str, Any]:
    image = prepare_image(image)
    image_tensor = preprocess(image).unsqueeze(0).to(DEVICE)
    with torch.inference_mode():
        image_features = normalize_features(model.encode_image(image_tensor))
        similarities = (image_features @ text_features.T).squeeze(0)
    scores = similarities.detach().float().cpu().numpy().astype(float)
    ranking_indices = np.argsort(scores)[::-1]
    best_index = int(ranking_indices[0])
    second_index = int(ranking_indices[1])
    best_score = float(scores[best_index])
    second_score = float(scores[second_index])
    margin = best_score - second_score
    candidate_class = CLASSES[best_index]

    # Pemeriksaan luar-kategori memakai skor maksimum, sedangkan pemeriksaan
    # ambiguitas memakai jarak antara dua skor tertinggi. Keduanya heuristik.
    if best_score < OOD_SIMILARITY_THRESHOLD:
        decision_status = "out_of_scope"
        predicted_class = None
        decision_title = "Gambar mungkin di luar kategori"
        decision_message = (
            "Skor kemiripan tertinggi berada di bawah ambang pemeriksaan. "
            "Unggah foto yang jelas menampilkan salah satu dari tiga jenis perahu."
        )
    elif margin < AMBIGUITY_MARGIN_THRESHOLD:
        decision_status = "ambiguous"
        predicted_class = candidate_class
        decision_title = "Prediksi belum meyakinkan"
        decision_message = (
            f"Kandidat tertinggi adalah {candidate_class}, tetapi skor dua kelas teratas "
            "berdekatan. Periksa hasil secara manual atau gunakan foto yang lebih jelas."
        )
    else:
        decision_status = "accepted"
        predicted_class = candidate_class
        decision_title = "Prediksi kelas"
        decision_message = f"Kandidat tertinggi adalah {candidate_class} berdasarkan cosine similarity."

    return {
        "decision_status": decision_status,
        "decision_title": decision_title,
        "decision_message": decision_message,
        "predicted_class": predicted_class,
        "candidate_class": candidate_class,
        "top_score": best_score,
        "second_score": second_score,
        "margin": float(margin),
        "ood_threshold": OOD_SIMILARITY_THRESHOLD,
        "ambiguity_margin_threshold": AMBIGUITY_MARGIN_THRESHOLD,
        "scores": {CLASSES[i]: float(scores[i]) for i in range(len(CLASSES))},
        "ranking": [
            {"class": CLASSES[int(i)], "similarity": float(scores[int(i)])}
            for i in ranking_indices
        ],
        "device": get_device_label(),
    }

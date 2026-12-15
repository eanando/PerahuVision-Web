from __future__ import annotations

import time
from io import BytesIO

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from PIL import Image, UnidentifiedImageError

from src.clip_engine import classify_image, load_clip_assets, prepare_image
from src.prompts import CLASSES, MODEL_NAME, PROMPT_NAME

APP_DIR = __import__("pathlib").Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"
MAX_UPLOAD_BYTES = 15 * 1024 * 1024
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp", "image/bmp"}

app = FastAPI(
    title="PerahuVision API",
    description="Zero-shot classification perahu tradisional Sulawesi Tenggara dengan OpenAI CLIP.",
    version="1.0.0",
)


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "app": "PerahuVision", "model": MODEL_NAME, "prompt": PROMPT_NAME}


@app.post("/api/classify")
def classify(file: UploadFile = File(...)) -> dict:
    if file.content_type and file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(status_code=415, detail="Format gambar harus JPG, PNG, WEBP, atau BMP.")

    raw = file.file.read(MAX_UPLOAD_BYTES + 1)
    if not raw:
        raise HTTPException(status_code=400, detail="File gambar kosong.")
    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Ukuran gambar maksimal 15 MB.")

    try:
        image = prepare_image(Image.open(BytesIO(raw)))
    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(status_code=400, detail="File tidak dapat dibaca sebagai gambar.")

    try:
        load_start = time.perf_counter()
        model, preprocess, text_features, model_info = load_clip_assets()
        load_seconds = time.perf_counter() - load_start

        inference_start = time.perf_counter()
        result = classify_image(image, model, preprocess, text_features)
        inference_seconds = time.perf_counter() - inference_start
    except Exception as exc:
        # The detailed error remains in server logs; keep the public response concise.
        print(f"PerahuVision inference error: {type(exc).__name__}: {exc}", flush=True)
        raise HTTPException(
            status_code=503,
            detail=f"Model gagal dimuat atau inferensi tidak berhasil ({type(exc).__name__}). Periksa log server.",
        )

    return {
        **result,
        "model_info": model_info,
        "model_load_seconds": round(load_seconds, 3),
        "inference_seconds": round(inference_seconds, 3),
        "image_width": image.width,
        "image_height": image.height,
        "classes": CLASSES,
    }

# PerahuVision Web

A Streamlit-free web application for zero-shot image classification of traditional boats from Southeast Sulawesi. It uses **OpenAI CLIP ViT-L/14**, the **E7 prompt configuration**, **FastAPI**, and a responsive HTML/CSS/JavaScript interface.

Repository: <https://github.com/eanando/PerahuVision-Web> · Indonesian documentation: [README_ID.md](README_ID.md)

## Overview

PerahuVision compares an uploaded image embedding with text embeddings representing three classes:

- Katinting
- Bagan Perahu
- Koli-koli

The application provides five navigation sections (Home, Classification, Boat Types, Methodology, About), a light/dark theme switch, cosine-similarity ranking, and preliminary checks for out-of-scope and ambiguous results.

## Example outputs

**Ambiguous result:** the top two class scores are too close, so the leading candidate is shown for manual review rather than as a confident final prediction.

![Example ambiguous classification result](docs/screenshots/classification-ambiguous.webp)

**Out-of-scope result:** the highest similarity score is below the initial screening threshold, so no final class prediction is returned.

![Example out-of-scope result](docs/screenshots/classification-out-of-scope.webp)

These screenshots show example interactions, not overall model accuracy or calibrated probabilities.

## Main features

- OpenAI CLIP ViT-L/14 zero-shot inference.
- E7 text prompts: two descriptions per class.
- Cosine-similarity scores and class ranking.
- Preliminary out-of-scope screening and ambiguity warnings.
- Automatic CUDA selection when available, with CPU fallback.
- Responsive interface with light and dark themes.
- FastAPI endpoints and interactive API documentation at `/docs`.

## Quick start (Windows, existing CUDA environment)

The development environment used Python 3.12 and PyTorch 2.5.1+cu121 / torchvision 0.20.1+cu121. If you already have a matching PyTorch CUDA environment, install the web dependencies without replacing PyTorch:

```powershell
D:\PerahuVision\.venv\Scripts\python.exe -m pip install -r requirements-local-gpu.txt
D:\PerahuVision\.venv\Scripts\python.exe -m uvicorn server:app --host 127.0.0.1 --port 7860
```

Open <http://127.0.0.1:7860>.

For CPU setup, a new environment, API details, Cloudflare demo instructions, methodology, thresholds, and limitations, see **[README_ID.md](README_ID.md)** and [docs/METODOLOGI.md](docs/METODOLOGI.md).

## Research scope

The app demonstrates the selected inference configuration **ViT-L/14 + E7** from the related research project. It is not the full prompt/model comparison experiment. No fine-tuning occurs during an upload request. The app repository does not include research datasets or experiment notebooks.

## Important limitations

The initial out-of-scope threshold (`0.15`) and ambiguity margin (`0.01`) are heuristic demonstration settings, not scientifically calibrated operating points. Cosine similarity is not a probability, calibrated confidence, or accuracy. Results should be reviewed by a person, especially for blurry images, small/distant boats, unusual viewpoints, or images containing multiple objects.

Cloudflare Quick Tunnels provide temporary public demo URLs only. The host computer, internet connection, FastAPI process, and `cloudflared` process must remain active. Anyone with the URL can access the app. Do not use the anonymous Quick Tunnel as production hosting.

## Technical references

- [OpenAI CLIP](https://github.com/openai/CLIP)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Cloudflare Quick Tunnels](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/)

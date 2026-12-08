"""One-time job to stage Qwen4-35B-A3B-GSQ-RCO weights into a Modal Volume."""

from __future__ import annotations

import os
from pathlib import Path
import modal

REPO_ID = "ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF"
PART_1 = "Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf"
PART_2_SRC = "ngram/Qwen4-35B-A3B-ngram-Q8_0.gguf"
PART_2_LINK = "Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00002-of-00002.gguf"

app = modal.App("qwen4-model-downloader")
volume = modal.Volume.from_name("qwen4-weights", create_if_missing=True)

image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install("huggingface_hub>=0.26.0", "hf_transfer")
    .env({"HF_HUB_ENABLE_HF_TRANSFER": "1"})
)


@app.function(image=image, volumes={"/models": volume}, timeout=1800)
def download() -> None:
    from huggingface_hub import HfApi, hf_hub_download

    models_dir = Path("/models")
    models_dir.mkdir(parents=True, exist_ok=True)

    api = HfApi()
    files = api.list_repo_files(REPO_ID)
    print("Repo files:", files, flush=True)

    if PART_1 not in files:
        raise FileNotFoundError(f"Expected {PART_1} in {REPO_ID}; found {files}")

    print(f"Downloading {PART_1} and {PART_2_SRC}...", flush=True)

    hf_hub_download(repo_id=REPO_ID, filename=PART_1, local_dir=str(models_dir))
    hf_hub_download(repo_id=REPO_ID, filename=PART_2_SRC, local_dir=str(models_dir))

    link_path = models_dir / PART_2_LINK
    if link_path.exists() or link_path.is_symlink():
        link_path.unlink()
    os.symlink(PART_2_SRC, link_path)

    volume.commit()
    print("Committed weights to Modal Volume 'qwen4-weights':", sorted(os.listdir(models_dir)), flush=True)


@app.local_entrypoint()
def main() -> None:
    download.remote()

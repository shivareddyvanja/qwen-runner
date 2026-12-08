"""Serverless Modal L4 deployment for Qwen4-35B-A3B-GSQ-RCO via llama-server."""

from __future__ import annotations

import os
import shutil
import subprocess
import modal

MODEL_PATH = "/models/Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf"
MINUTES = 60

app = modal.App("qwen4-server")
volume = modal.Volume.from_name("qwen4-weights", create_if_missing=False)

image = modal.Image.from_registry(
    "ghcr.io/ggml-org/llama.cpp:server-cuda",
    add_python="3.11",
).entrypoint([])


@app.cls(
    image=image,
    gpu="L4",
    memory=32768,  # 32 GB RAM for mmap'd 21.76 GB Q8_0 n-gram table
    volumes={"/models": volume},
    scaledown_window=3 * MINUTES,
    timeout=20 * MINUTES,
)
@modal.concurrent(max_inputs=4)
class Qwen4Server:
    @modal.web_server(port=8000, startup_timeout=180, requires_proxy_auth=True)
    def serve(self) -> None:
        llama_bin = shutil.which("llama-server") or "/app/llama-server"
        cmd = [
            llama_bin,
            "-m", MODEL_PATH,
            "--host", "0.0.0.0",
            "--port", "8000",
            "--alias", "qwen4-35b-a3b",
            "-ngl", "99",
            "-ot", "per_layer_token_embd=CPU",
            "-fa", "on",
            "-c", "65536",
            "-b", "2048",
            "-ub", "512",
            "-ctk", "q8_0",
            "-ctv", "q8_0",
            "--parallel", "1",
            "--cache-reuse", "256",
            "--temp", "0.6",
            "--top-p", "0.95",
            "--top-k", "20",
            "--presence-penalty", "0.5",
            "--metrics",
        ]
        self.proc = subprocess.Popen(cmd)

    @modal.exit()
    def shutdown(self) -> None:
        if hasattr(self, "proc") and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()

"""Measure source-to-translation cosine similarity using Pun2Pun's procedure."""

from functools import lru_cache
import json
from math import hypot
import os
from urllib.request import Request, urlopen

from .common import parser_for, run

MODEL = "text-embedding-v3"
LOCAL_MODEL = "Qwen/Qwen3-Embedding-0.6B"
DIMENSIONS = 1024


def local_encoder(device):
    import torch
    from sentence_transformers import SentenceTransformer

    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    model = SentenceTransformer(LOCAL_MODEL, device=device)

    def encode(text):
        return model.encode(
            text, prompt="", normalize_embeddings=False, show_progress_bar=False
        ).tolist()

    return encode


def dashscope_encoder(base_url):
    key = os.environ.get("DASHSCOPE_API_KEY", "").strip()
    if not key or not base_url:
        raise ValueError("Set DASHSCOPE_API_KEY and DASHSCOPE_BASE_URL for text-embedding-v3")
    endpoint = base_url.rstrip("/") + "/embeddings"

    def encode(text):
        request = Request(
            endpoint,
            data=json.dumps({
                "model": MODEL,
                "input": text,
                "dimensions": DIMENSIONS,
                "encoding_format": "float",
            }).encode(),
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        )
        with urlopen(request, timeout=60) as response:
            payload = json.load(response)
        try:
            return payload["data"][0]["embedding"]
        except (KeyError, IndexError, TypeError) as error:
            raise ValueError("Embedding response is missing its vector") from error
    return encode


def prepare(args, rows):
    if not rows:
        return rows, None
    if args.backend == "dashscope":
        encode = dashscope_encoder(args.embedding_base_url)
        model_name = MODEL
    else:
        encode = local_encoder(args.device)
        model_name = LOCAL_MODEL

    @lru_cache(maxsize=512)
    def embed(text):
        vector = encode(text)
        if not isinstance(vector, list) or len(vector) != DIMENSIONS:
            raise ValueError(f"Expected an embedding with {DIMENSIONS} dimensions")
        norm = hypot(*vector)
        if not norm:
            raise ValueError("Embedding has zero norm")
        return vector, norm

    def evaluate(row):
        source, source_norm = embed(row["english_joke"])
        translation, translation_norm = embed(row["translated_joke"])
        dot = sum(a * b for a, b in zip(source, translation))
        return {
            "cosine": 100 * dot / (source_norm * translation_norm),
            "embedding_model": model_name,
        }

    return rows, evaluate


def main():
    parser = parser_for(__doc__)
    parser.add_argument("--backend", choices=("local", "dashscope"), default="local")
    parser.add_argument("--device", help="PyTorch device for the local backend (default: auto)")
    parser.add_argument(
        "--embedding-base-url",
        default=os.environ.get("DASHSCOPE_BASE_URL"),
        help="Model Studio OpenAI-compatible base URL (default: DASHSCOPE_BASE_URL)",
    )
    return run(parser, prepare, "cosine")


if __name__ == "__main__":
    raise SystemExit(main())

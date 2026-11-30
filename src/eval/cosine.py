"""Measure source-to-translation cosine similarity on a scale of -100 to 100."""

from functools import lru_cache

from .common import parser_for, run

MODEL = "Qwen/Qwen3-Embedding-0.6B"


def prepare(args, rows):
    if not rows:
        return rows, None

    import torch
    from sentence_transformers import SentenceTransformer

    device = args.device or ("cuda" if torch.cuda.is_available() else "cpu")
    options = {"torch_dtype": torch.float16} if device.startswith("cuda") else {}
    model = SentenceTransformer(MODEL, device=device, model_kwargs=options)

    @lru_cache(maxsize=512)
    def embed(text):
        return model.encode(
            text, normalize_embeddings=True, show_progress_bar=False
        ).astype("float32")

    def evaluate(row):
        source = embed(row["english_joke"])
        translation = embed(row["translated_joke"])
        return {"cosine": 100 * float((source @ translation).clip(-1, 1))}

    return rows, evaluate


def main():
    parser = parser_for(__doc__)
    parser.add_argument("--device", help="PyTorch device, e.g. cpu or cuda:0 (default: auto)")
    return run(parser, prepare, "cosine")


if __name__ == "__main__":
    raise SystemExit(main())

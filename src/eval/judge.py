"""Text judging through the same OpenAI API used for translation."""

from pathlib import Path

from src.data.filter_rjokes import DEFAULT_MODEL, create_response, read_api_key
from .common import ROOT


def add_judge_options(parser):
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--key-file", type=Path, default=ROOT / "gpt-key.txt")


def make_judge(args):
    key = read_api_key(args.key_file)

    def judge(instructions, prompt, *, properties=None):
        payload = {
            "model": args.model,
            "instructions": instructions,
            "input": prompt,
            "max_output_tokens": 2400,
            "store": False,
        }
        if properties is not None:
            payload["text"] = {"format": {
                "type": "json_schema",
                "name": "evaluation_result",
                "strict": True,
                "schema": {
                    "type": "object",
                    "properties": properties,
                    "required": list(properties),
                    "additionalProperties": False,
                },
            }}
        response = create_response(payload, key)
        if response.get("status") != "completed":
            raise ValueError(f"OpenAI response status: {response.get('status')}")
        parts = [
            part
            for item in response.get("output", [])
            if item.get("type") == "message"
            for part in item.get("content", [])
        ]
        if any(part.get("type") == "refusal" for part in parts):
            raise ValueError("OpenAI refused the evaluation")
        return "".join(
            part["text"] for part in parts if part.get("type") == "output_text"
        )

    return judge


def joke_pair(row):
    return {"source": row["english_joke"], "translation": row["translated_joke"]}

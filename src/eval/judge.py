"""Structured judging through the same OpenAI API used for translation."""

import json
from pathlib import Path

from src.data.filter_rjokes import DEFAULT_MODEL, create_response, read_api_key
from .common import ROOT


def add_judge_options(parser):
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--key-file", type=Path, default=ROOT / "gpt-key.txt")


def make_judge(args):
    key = read_api_key(args.key_file)

    def judge(name, instructions, data, properties):
        response = create_response({
            "model": args.model,
            "instructions": instructions,
            "input": json.dumps(data, ensure_ascii=False),
            "text": {"format": {
                "type": "json_schema",
                "name": name,
                "strict": True,
                "schema": {
                    "type": "object",
                    "properties": properties,
                    "required": list(properties),
                    "additionalProperties": False,
                },
            }},
            "max_output_tokens": 2400,
            "store": False,
        }, key)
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
        result = json.loads("".join(
            part["text"] for part in parts if part.get("type") == "output_text"
        ))
        for field, schema in properties.items():
            value = result.get(field) if isinstance(result, dict) else None
            if schema["type"] == "number":
                valid = type(value) in (int, float) and 0 <= value <= 100
            else:
                valid = type(value) is {"string": str, "boolean": bool}[schema["type"]]
            if not valid:
                raise ValueError(f"Invalid judge response field: {field}")
        return result

    return judge


def joke_pair(row):
    return {key: row[key] for key in ("english_joke", "translated_joke")}

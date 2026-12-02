"""Small helpers shared by the HTTP handler."""

import json
from urllib.parse import parse_qs, urlparse


def send_json(handler, status: int, payload: dict) -> None:
    body = json.dumps(payload).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Access-Control-Allow-Origin", "*")
    handler.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
    handler.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
    handler.end_headers()
    handler.wfile.write(body)


def request_path(handler) -> str:
    path = urlparse(handler.path).path.rstrip("/")
    return path or "/"


def read_values(handler) -> dict:
    length = int(handler.headers.get("Content-Length", "0") or 0)
    raw = handler.rfile.read(length).decode("utf-8", "replace") if length else ""
    content_type = handler.headers.get("Content-Type", "")

    if "application/json" in content_type:
        try:
            data = json.loads(raw or "{}")
        except json.JSONDecodeError:
            return {}
        if isinstance(data, dict):
            return {str(k): str(v) for k, v in data.items() if v is not None}
        return {}

    parsed = parse_qs(raw, keep_blank_values=True)
    return {key: vals[0] for key, vals in parsed.items() if vals}


def first_value(values: dict, *keys: str) -> str | None:
    for key in keys:
        value = values.get(key)
        if value not in (None, ""):
            return str(value)
    return None

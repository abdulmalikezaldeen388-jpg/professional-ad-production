#!/usr/bin/env python3
"""Optional FreeLLMAPI helper CLI for the professional-ad-production skill.

Connects to a local or remote FreeLLMAPI OpenAI-compatible router (/v1) for:
  - models : List ready models (GET /v1/models?execution_status=ready)
  - chat   : Arabic/bilingual ad scriptwriting, hook ideas, or Phase 2 proofreading
  - image  : Generate editorial backgrounds/textures/mood-board concepts (POST /v1/images/generations)

Credentials are loaded ONLY from environment variables (FREELLMAPI_URL,
FREELLMAPI_API_KEY) or an explicit local --env-file (never hardcoded).
"""

# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///

import argparse
import base64
import json
import os
import sys
import time
from urllib import error as urllib_error
from urllib import request as urllib_request


class RateLimitError(Exception):
    """Raised when FreeLLMAPI returns HTTP 429 after retries."""


def load_env_file(path: str | None) -> dict:
    data = {}
    if path and os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    data[k.strip()] = v.strip().strip('"').strip("'")
    return data


class FreeLLMClient:
    def __init__(self, base_url: str, api_key: str, requests_per_second: float = 1.0):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.delay = 1.0 / max(requests_per_second, 0.1)
        self.last_request_time = 0.0

    def _wait(self):
        elapsed = time.monotonic() - self.last_request_time
        if elapsed < self.delay:
            time.sleep(self.delay - elapsed)

    def request_json(self, path: str, method: str = "GET", payload: dict | None = None, timeout: int = 90, retries: int = 3):
        url = f"{self.base_url}{path}"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        for attempt in range(retries):
            self._wait()
            req = urllib_request.Request(url, data=data, headers=headers, method=method)
            try:
                with urllib_request.urlopen(req, timeout=timeout) as resp:
                    self.last_request_time = time.monotonic()
                    return json.loads(resp.read().decode("utf-8")), dict(resp.headers)
            except urllib_error.HTTPError as e:
                self.last_request_time = time.monotonic()
                body = e.read().decode("utf-8", errors="replace")[:1000]
                if e.code == 429:
                    wait = 2 ** attempt
                    print(f"Rate limited (429) on {url}, retry {attempt+1}/{retries} in {wait}s...", file=sys.stderr)
                    if attempt == retries - 1:
                        raise RateLimitError(f"HTTP 429 from {url} (limit ~{1/self.delay:.1f} req/s): {body}") from e
                    time.sleep(wait)
                    continue
                if e.code >= 500:
                    wait = 2 ** attempt
                    print(f"Server error {e.code} on {url}, retry {attempt+1}/{retries} in {wait}s...", file=sys.stderr)
                    if attempt == retries - 1:
                        raise RuntimeError(f"HTTP {e.code} from {url} after {retries} retries: {body}") from e
                    time.sleep(wait)
                    continue
                raise RuntimeError(f"HTTP {e.code} from {url}: {body}") from e
            except urllib_error.URLError as e:
                if attempt == retries - 1:
                    raise RuntimeError(f"Connection error on {url}: {e}") from e
                time.sleep(2 ** attempt)
        raise RuntimeError(f"Unexpected retry exhaustion for {url}")


def write_json(data: dict, output_path: str):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Success! Wrote output to: {output_path}")


def main():
    parser = argparse.ArgumentParser(description="FreeLLMAPI helper for professional-ad-production.")
    parser.add_argument("--url", help="FreeLLMAPI base URL (or FREELLMAPI_URL env)")
    parser.add_argument("--env-file", help="Optional path to local env file containing FREELLMAPI_URL/FREELLMAPI_API_KEY")
    sub = parser.add_subparsers(dest="command", required=True)

    p_m = sub.add_parser("models", help="List ready models from FreeLLMAPI")
    p_m.add_argument("--all", action="store_true", help="Include unavailable catalog models")
    p_m.add_argument("--output", required=True, help="Output JSON path")

    p_c = sub.add_parser("chat", help="Generate ad hooks, script drafts, or Arabic copy proofreading")
    p_c.add_argument("--prompt", help="User prompt text")
    p_c.add_argument("--prompt-file", help="UTF-8 file containing prompt")
    p_c.add_argument("--system", default="You are a senior Arabic/bilingual commercial copywriter and proofreader. Be concise and accurate.", help="System prompt")
    p_c.add_argument("--model", default="auto", help="Model ID or routing alias (default: auto)")
    p_c.add_argument("--max-tokens", type=int, default=400, help="Maximum completion tokens")
    p_c.add_argument("--output", required=True, help="Output JSON path")

    p_i = sub.add_parser("image", help="Generate editorial background/texture/mood concept image")
    p_i.add_argument("--prompt", required=True, help="Image prompt (specify 'no text, no watermark')")
    p_i.add_argument("--size", default="512x512", help="Output size (default: 512x512 for keyless AI Horde compatibility)")
    p_i.add_argument("--model", default="auto", help="Image model alias (default: auto)")
    p_i.add_argument("--source-image", help="Optional local PNG/JPEG/WebP for img2img editing")
    p_i.add_argument("--timeout", type=int, default=90, help="Request timeout in seconds")
    p_i.add_argument("--image-out", required=True, help="Output image file path")
    p_i.add_argument("--output", required=True, help="Output metadata JSON path")

    args = parser.parse_args()
    file_env = load_env_file(args.env_file)
    base_url = args.url or os.environ.get("FREELLMAPI_URL") or file_env.get("FREELLMAPI_URL") or "http://127.0.0.1:3001"
    api_key = os.environ.get("FREELLMAPI_API_KEY") or file_env.get("FREELLMAPI_API_KEY") or ""
    if not api_key:
        print(
            "ERROR: FREELLMAPI_API_KEY is missing. Set it in your environment or pass --env-file pointing to a chmod-600 client.env.",
            file=sys.stderr,
        )
        sys.exit(1)

    client = FreeLLMClient(base_url, api_key, requests_per_second=1.0)

    try:
        if args.command == "models":
            q = "" if args.all else "?execution_status=ready"
            data, _ = client.request_json(f"/v1/models{q}", method="GET", timeout=30)
            write_json(
                {"base_url": base_url, "count": len(data.get("data", [])), "models": [m.get("id") for m in data.get("data", [])], "raw": data},
                args.output,
            )

        elif args.command == "chat":
            prompt = args.prompt
            if args.prompt_file:
                with open(args.prompt_file, "r", encoding="utf-8") as f:
                    prompt = f.read().strip()
            if not prompt:
                raise RuntimeError("Provide --prompt or --prompt-file.")
            body, hdrs = client.request_json(
                "/v1/chat/completions",
                method="POST",
                payload={
                    "model": args.model,
                    "messages": [
                        {"role": "system", "content": args.system},
                        {"role": "user", "content": prompt},
                    ],
                    "max_tokens": args.max_tokens,
                },
                timeout=60,
            )
            reply = body.get("choices", [{}])[0].get("message", {}).get("content", "")
            write_json(
                {
                    "model": body.get("model"),
                    "routed_via": hdrs.get("X-Routed-Via") or hdrs.get("x-routed-via"),
                    "reply": reply,
                    "usage": body.get("usage"),
                },
                args.output,
            )

        elif args.command == "image":
            payload = {"model": args.model, "prompt": args.prompt, "size": args.size}
            if args.source_image:
                with open(args.source_image, "rb") as f:
                    payload["image"] = base64.b64encode(f.read()).decode("ascii")
            body, hdrs = client.request_json(
                "/v1/images/generations",
                method="POST",
                payload=payload,
                timeout=args.timeout,
                retries=2,
            )
            items = body.get("data") or []
            if not items or not items[0].get("b64_json"):
                raise RuntimeError(f"No b64_json image returned from FreeLLMAPI: {str(body)[:300]}")
            raw = base64.b64decode(items[0]["b64_json"])
            os.makedirs(os.path.dirname(os.path.abspath(args.image_out)), exist_ok=True)
            with open(args.image_out, "wb") as f:
                f.write(raw)
            write_json(
                {
                    "image_out": os.path.abspath(args.image_out),
                    "bytes": len(raw),
                    "size": args.size,
                    "routed_via": hdrs.get("X-Routed-Via") or hdrs.get("x-routed-via"),
                },
                args.output,
            )
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

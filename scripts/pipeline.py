import os
import sys
import base64
import mimetypes
import tempfile
import requests
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

GENERATION_MODEL = "google/gemini-3.1-flash-image-preview"


def _headers() -> dict:
    if not OPENROUTER_API_KEY:
        print("Error: OPENROUTER_API_KEY environment variable not set.", file=sys.stderr)
        sys.exit(1)
    return {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }


def _download_as_base64(url: str, tmp_dir: str) -> str | None:
    """Download an image to a temp file and return it as a base64 data URL."""
    try:
        resp = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()
        content_type = resp.headers.get("Content-Type", "image/jpeg").split(";")[0].strip()
        ext = mimetypes.guess_extension(content_type) or ".jpg"
        tmp_path = os.path.join(tmp_dir, f"img{ext}")
        with open(tmp_path, "wb") as f:
            f.write(resp.content)
        encoded = base64.b64encode(resp.content).decode("utf-8")
        return f"data:{content_type};base64,{encoded}"
    except Exception:
        return None


def generate_image(keywords: str, image_urls: list[str], output_path: str = "output.png") -> str:
    """Download images temporarily, send them with the keywords to the generation model, save result."""
    content = [{"type": "text", "text": keywords}]

    with tempfile.TemporaryDirectory() as tmp_dir:
        for url in image_urls:
            data_url = _download_as_base64(url, tmp_dir)
            if data_url:
                content.append({"type": "image_url", "image_url": {"url": data_url}})

    response = requests.post(
        OPENROUTER_URL,
        headers=_headers(),
        json={
            "model": GENERATION_MODEL,
            "messages": [{"role": "user", "content": content}],
            "modalities": ["image"],
        },
    )
    response.raise_for_status()

    data = response.json()
    image_data_url = data["choices"][0]["message"]["images"][0]["image_url"]["url"]

    base64_str = image_data_url.split(",", 1)[1]
    image_bytes = base64.b64decode(base64_str)

    with open(output_path, "wb") as f:
        f.write(image_bytes)

    return output_path

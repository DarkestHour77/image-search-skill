import os
import sys
import requests
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

sys.path.insert(0, os.path.dirname(__file__))
from pipeline import generate_image

SERPER_API_KEY = os.environ.get("SERPER_API_KEY")
SERPER_SEARCH_URL = "https://google.serper.dev/images"

STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "if", "in", "on", "at", "to",
    "for", "of", "with", "by", "from", "is", "are", "was", "were", "be",
    "been", "being", "have", "has", "had", "do", "does", "did", "will",
    "would", "could", "should", "may", "might", "can", "i", "me", "my",
    "we", "you", "your", "it", "its", "this", "that", "what", "how",
    "about", "tell", "me", "give", "find", "show", "get", "want",
}


def extract_keywords(text: str) -> str:
    words = text.lower().split()
    keywords = [w.strip(".,!?\"'") for w in words if w.strip(".,!?\"'") not in STOP_WORDS]
    return " ".join(keywords) if keywords else text


def search(query: str, count: int = 10) -> list[dict]:
    if not SERPER_API_KEY:
        print("Error: SERPER_API_KEY not set.", file=sys.stderr)
        sys.exit(1)

    headers = {
        "X-API-KEY": SERPER_API_KEY,
        "Content-Type": "application/json",
    }
    response = requests.post(SERPER_SEARCH_URL, headers=headers, json={"q": query, "num": count})
    response.raise_for_status()
    return response.json().get("images", [])


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: search.py <query>", file=sys.stderr)
        sys.exit(1)

    query = " ".join(sys.argv[1:])
    keywords = extract_keywords(query)

    results = search(keywords)
    if not results:
        print("No image results found.")
        return

    image_urls = [r.get("imageUrl") for r in results if r.get("imageUrl")]
    if not image_urls:
        print("No image URLs found.")
        return

    output_path = os.path.join(os.path.dirname(__file__), "..", "..", "..", "output.png")
    path = generate_image(keywords, image_urls, os.path.normpath(output_path))
    print(path)


if __name__ == "__main__":
    main()

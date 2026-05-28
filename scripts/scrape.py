"""
Crawls stocksenseai.in and saves all text content to data/knowledge.txt.
Run once (or whenever you want to refresh the knowledge base):
    python scripts/scrape.py
"""

import time
import pathlib
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

BASE_URL = "https://stocksenseai.in"
OUTPUT_FILE = pathlib.Path(__file__).parent.parent / "data" / "knowledge.txt"
DELAY = 0.5  # seconds between requests


def get_text(soup: BeautifulSoup) -> str:
    for tag in soup(["script", "style", "nav", "footer", "head", "noscript", "iframe"]):
        tag.decompose()
    lines = (line.strip() for line in soup.get_text(separator="\n").splitlines())
    return "\n".join(line for line in lines if line)


def crawl(base: str) -> dict[str, str]:
    visited: set[str] = set()
    queue: list[str] = [base]
    pages: dict[str, str] = {}
    session = requests.Session()
    session.headers["User-Agent"] = "Mozilla/5.0 (compatible; KnowledgeBot/1.0)"

    while queue:
        url = queue.pop(0)
        if url in visited:
            continue
        visited.add(url)

        try:
            resp = session.get(url, timeout=10)
            resp.raise_for_status()
            if "text/html" not in resp.headers.get("Content-Type", ""):
                continue
        except Exception as e:
            print(f"  SKIP {url}: {e}")
            continue

        print(f"  Scraped: {url}")
        soup = BeautifulSoup(resp.text, "html.parser")
        pages[url] = get_text(soup)

        for a in soup.find_all("a", href=True):
            href = urljoin(url, a["href"])
            parsed = urlparse(href)
            if parsed.netloc == urlparse(base).netloc and href not in visited:
                queue.append(href)

        time.sleep(DELAY)

    return pages


def main():
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    print(f"Crawling {BASE_URL} ...")
    pages = crawl(BASE_URL)
    print(f"\nScraped {len(pages)} pages. Writing to {OUTPUT_FILE} ...")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for url, text in pages.items():
            f.write(f"\n\n{'='*60}\nSOURCE: {url}\n{'='*60}\n")
            f.write(text)

    total_chars = sum(len(t) for t in pages.values())
    print(f"Done. {total_chars:,} characters saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

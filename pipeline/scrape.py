"""Step 1: scrape Wikipedia articles into clean, section-level text."""
import json
import re
import time
from typing import Dict, List, Optional

import requests
from bs4 import BeautifulSoup

import config

SKIP_SECTIONS = {
    "references", "external links", "see also", "notes", "further reading",
    "bibliography", "sources", "citations", "footnotes", "gallery",
}
_CITATION_RE = re.compile(r"\[(?:\d+|[a-z]|citation needed|note \d+)\]", re.I)


def clean_text(text: str) -> str:
    text = _CITATION_RE.sub("", text)
    text = text.replace("\xa0", " ")
    return re.sub(r"[ \t]+", " ", text).strip()


def parse_article(html: str, title: str, url: str) -> List[Dict]:
    """Split an article's HTML into [{title, section, url, text}] records."""
    soup = BeautifulSoup(html, "html.parser")
    content = soup.select_one("div.mw-parser-output")
    if content is None:
        return []

    for junk in content.select(
        "sup.reference, style, script, .mw-editsection, .reflist, .navbox, "
        ".infobox, .thumb, .hatnote, .sidebar, table, .toc, #toc"
    ):
        junk.decompose()

    display_title = title.replace("_", " ")
    current = "Introduction"
    buffers: Dict[str, List[str]] = {current: []}

    for el in content.children:
        name = getattr(el, "name", None)
        if name is None:
            continue
        classes = el.get("class", [])
        heading = None
        if name in ("h2", "h3"):
            heading = el.get_text(" ", strip=True)
        elif name == "div" and "mw-heading" in classes:
            h = el.find(["h2", "h3"])
            heading = h.get_text(" ", strip=True) if h else None

        if heading is not None:
            current = clean_text(heading)
            buffers.setdefault(current, [])
        elif name == "p":
            t = clean_text(el.get_text(" ", strip=True))
            if len(t) > 40:
                buffers[current].append(t)
        elif name in ("ul", "ol"):
            for li in el.find_all("li", recursive=False):
                t = clean_text(li.get_text(" ", strip=True))
                if len(t) > 40:
                    buffers[current].append(t)

    records = []
    for section, paragraphs in buffers.items():
        if section.lower() in SKIP_SECTIONS or not paragraphs:
            continue
        records.append(
            {"title": display_title, "section": section, "url": url, "text": "\n".join(paragraphs)}
        )
    return records


def fetch(title: str, session: requests.Session) -> Optional[str]:
    url = config.WIKI_BASE + title
    resp = session.get(url, timeout=20)
    if resp.status_code == 404:
        print(f"  ! not found, skipping: {title}")
        return None
    resp.raise_for_status()
    return resp.text


def main() -> None:
    config.DATA_DIR.mkdir(exist_ok=True)
    session = requests.Session()
    session.headers["User-Agent"] = config.USER_AGENT

    total = 0
    with open(config.RAW_PATH, "w", encoding="utf-8") as out:
        for title in config.ARTICLES:
            print(f"Scraping {title}")
            try:
                html = fetch(title, session)
            except requests.RequestException as exc:
                print(f"  ! failed ({exc}), skipping")
                continue
            if html:
                for rec in parse_article(html, title, config.WIKI_BASE + title):
                    out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    total += 1
            time.sleep(config.REQUEST_DELAY_SECONDS)
    print(f"\nSaved {total} sections to {config.RAW_PATH}")


if __name__ == "__main__":
    main()

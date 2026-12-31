"""Load Markdown articles from app/content/articles.

Only files with ``published: true`` are returned by default. The optional
``link`` front-matter field adds a related link at the end of an article.
"""
from pathlib import Path

CONTENT_DIR = Path(__file__).parent.parent / "content" / "articles"
_REQUIRED_FIELDS = ("title", "category", "category_slug", "summary")


def load_articles(include_drafts: bool = False, folder: Path = CONTENT_DIR) -> list:
    articles = []
    for path in sorted(folder.glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        front_matter, separator, body = raw.partition("\n---\n")
        if not separator:
            # Also accept CRLF files created on Windows.
            front_matter, separator, body = raw.replace("\r\n", "\n").partition("\n---\n")
        if not separator:
            raise ValueError(f"Article {path.name} is missing the --- front-matter separator")

        meta = {}
        for line in front_matter.splitlines():
            if ": " in line:
                key, value = line.split(": ", 1)
                meta[key.strip()] = value.strip()

        if meta.get("published", "false").lower() != "true" and not include_drafts:
            continue

        missing = [field for field in _REQUIRED_FIELDS if not meta.get(field)]
        if missing:
            raise ValueError(f"Article {path.name} is missing required metadata: {', '.join(missing)}")

        blocks = []
        for chunk in body.strip().split("\n\n"):
            for line in chunk.splitlines():
                if not line.strip():
                    continue
                kind = "heading" if line.startswith("## ") else "paragraph"
                blocks.append({"type": kind, "text": line[3:] if kind == "heading" else line})

        # A related link is optional; if supplied, require the documented URL|label format.
        related_link = meta.get("link", "")
        if related_link:
            if "|" not in related_link:
                raise ValueError(f"Article {path.name} has an invalid link field; use URL|Label")
            url, label = related_link.split("|", 1)
            if not url.strip() or not label.strip():
                raise ValueError(f"Article {path.name} has an invalid link field; URL and label are required")
            blocks.append({"type": "link", "url": url.strip(), "text": label.strip()})

        words = len(body.split())
        articles.append({
            "slug": path.stem,
            "title": meta["title"],
            "category": meta["category"],
            "category_slug": meta["category_slug"],
            "summary": meta["summary"],
            "tags": [tag.strip() for tag in meta.get("tags", "").split(",") if tag.strip()],
            "author": meta.get("author", "Belvo Ventures Group"),
            "author_role": "Editorial",
            "date": meta.get("date", ""),
            "cover_image": meta.get("cover_image", ""),
            "read_time": f"{max(1, round(words / 200))} min read",
            "featured": meta.get("featured", "false").lower() == "true",
            "takeaways": [],
            "content": blocks,
        })
    return articles

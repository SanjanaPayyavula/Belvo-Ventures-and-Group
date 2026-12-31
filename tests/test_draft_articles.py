from pathlib import Path

import pytest

from app.services.draft_articles import load_articles


def test_article_without_related_link_is_valid(tmp_path: Path):
    article = tmp_path / "plain-article.md"
    article.write_text(
        "title: Plain article\n"
        "category: Guidance\n"
        "category_slug: guidance\n"
        "summary: A short summary.\n"
        "published: true\n"
        "---\n"
        "A normal paragraph.\n\n"
        "## A heading\n"
        "More text.",
        encoding="utf-8",
    )

    result = load_articles(folder=tmp_path)

    assert len(result) == 1
    assert result[0]["title"] == "Plain article"
    assert not any(block["type"] == "link" for block in result[0]["content"])


def test_article_with_related_link_keeps_link_block(tmp_path: Path):
    article = tmp_path / "linked-article.md"
    article.write_text(
        "title: Linked article\n"
        "category: Guidance\n"
        "category_slug: guidance\n"
        "summary: A short summary.\n"
        "link: /about|About us\n"
        "published: true\n"
        "---\n"
        "Article body.",
        encoding="utf-8",
    )

    result = load_articles(folder=tmp_path)

    assert result[0]["content"][-1] == {
        "type": "link",
        "url": "/about",
        "text": "About us",
    }


def test_unpublished_article_is_not_loaded_by_default(tmp_path: Path):
    article = tmp_path / "draft.md"
    article.write_text(
        "title: Draft\n"
        "category: Guidance\n"
        "category_slug: guidance\n"
        "summary: A draft.\n"
        "published: false\n"
        "---\n"
        "Draft body.",
        encoding="utf-8",
    )

    assert load_articles(folder=tmp_path) == []
    assert len(load_articles(include_drafts=True, folder=tmp_path)) == 1


def test_invalid_related_link_reports_clear_error(tmp_path: Path):
    article = tmp_path / "bad-link.md"
    article.write_text(
        "title: Bad link\n"
        "category: Guidance\n"
        "category_slug: guidance\n"
        "summary: A short summary.\n"
        "link: missing-separator\n"
        "published: true\n"
        "---\n"
        "Article body.",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="URL\\|Label"):
        load_articles(folder=tmp_path)


def test_json_ld_escapes_script_closing_text():
    import json
    from types import SimpleNamespace

    from app.services.seo_service import SEOService

    venture = SimpleNamespace(
        name="Example </script><script>alert(1)</script>",
        slug="example",
        one_line="A & B",
    )
    serialized = SEOService.get_venture_schema(venture)

    assert "</script>" not in serialized
    assert "\\u003c/script\\u003e" in serialized
    assert json.loads(serialized)["name"] == venture.name

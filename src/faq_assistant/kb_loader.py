"""Knowledge-Base Markdown parser and section-aware text chunker."""

import re
from pathlib import Path
from typing import Dict, List, Tuple

from faq_assistant.models import Article, ArticleStatus, Chunk


def parse_frontmatter(raw_text: str) -> Tuple[Dict[str, str], str]:
    """Extract YAML-style key-value frontmatter and return (metadata, body)."""
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw_text, flags=re.DOTALL)
    if not match:
        return {}, raw_text.strip()

    meta_block, body = match.group(1), match.group(2).strip()
    metadata: Dict[str, str] = {}
    for line in meta_block.splitlines():
        line = line.strip()
        if not line or ":" not in line:
            continue
        key, value = line.split(":", 1)
        metadata[key.strip()] = value.strip()
    return metadata, body


def load_articles(kb_dir: Path) -> List[Article]:
    """Load all Markdown articles from the approved Knowledge Base folder."""
    articles: List[Article] = []
    for md_path in sorted(kb_dir.glob("*.md")):
        raw_text = md_path.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(raw_text)
        status_raw = meta.get("status", "approved").lower()
        status = ArticleStatus.OUTDATED if status_raw == "outdated" else ArticleStatus.APPROVED

        articles.append(
            Article(
                article_id=meta.get("article_id", md_path.stem),
                title=meta.get("title", md_path.stem),
                url=meta.get("url", f"https://help.novacloud.io/articles/{md_path.stem}"),
                category=meta.get("category", "General"),
                status=status,
                version=meta.get("version", "1.0"),
                last_updated=meta.get("last_updated", ""),
                deprecated_date=meta.get("deprecated_date"),
                superseded_by=meta.get("superseded_by"),
                conflict_group=meta.get("conflict_group"),
                content=body,
            )
        )
    return articles


def split_markdown_sections(markdown_body: str) -> List[Tuple[str, str]]:
    """Split a Markdown document into (section_heading, section_text) pairs."""
    sections: List[Tuple[str, str]] = []
    current_heading = "Overview"
    buffer: List[str] = []

    for line in markdown_body.splitlines():
        heading_match = re.match(r"^(#{1,3})\s+(.*)$", line.strip())
        if heading_match:
            if buffer:
                text = "\n".join(buffer).strip()
                if text:
                    sections.append((current_heading, text))
                buffer = []
            current_heading = heading_match.group(2).strip()
        else:
            buffer.append(line)

    if buffer:
        text = "\n".join(buffer).strip()
        if text:
            sections.append((current_heading, text))
    return sections


def chunk_articles(
    articles: List[Article],
    max_words: int = 120,
    overlap_words: int = 25,
) -> List[Chunk]:
    """Convert KB articles into overlapping section-aware passages for RAG."""
    chunks: List[Chunk] = []
    for article in articles:
        sections = split_markdown_sections(article.content)
        chunk_counter = 0

        for heading, section_text in sections:
            words = section_text.split()
            if not words:
                continue

            if len(words) <= max_words:
                chunk_counter += 1
                chunks.append(
                    Chunk(
                        chunk_id=f"{article.article_id}#C{chunk_counter:02d}",
                        article_id=article.article_id,
                        article_title=article.title,
                        article_url=article.url,
                        article_status=article.status,
                        section_heading=heading,
                        text=f"[{article.title} — {heading}] {section_text}",
                        conflict_group=article.conflict_group,
                        deprecated_date=article.deprecated_date,
                        superseded_by=article.superseded_by,
                    )
                )
            else:
                step = max(1, max_words - overlap_words)
                for start in range(0, len(words), step):
                    window = words[start : start + max_words]
                    if not window:
                        break
                    chunk_counter += 1
                    chunks.append(
                        Chunk(
                            chunk_id=f"{article.article_id}#C{chunk_counter:02d}",
                            article_id=article.article_id,
                            article_title=article.title,
                            article_url=article.url,
                            article_status=article.status,
                            section_heading=heading,
                            text=f"[{article.title} — {heading}] {' '.join(window)}",
                            conflict_group=article.conflict_group,
                            deprecated_date=article.deprecated_date,
                            superseded_by=article.superseded_by,
                        )
                    )
                    if start + max_words >= len(words):
                        break
    return chunks

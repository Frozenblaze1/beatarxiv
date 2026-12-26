#!/usr/bin/env python3
"""Search aiXiv for prior work, including full text and imported preprints."""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

import scout_citations

PAPERS = Path(__file__).resolve().parents[1] / "papers"
ENDPOINT = "https://aixiv.online/api/v1/papers"
NUMBER = re.compile(r"[0-9]{4}\.[0-9]{5}")


@dataclass(frozen=True)
class Candidate:
    title: str
    authors: tuple[str, ...]
    published: str
    aixiv_url: str
    source_url: str | None
    repository_url: str | None
    abstract: str
    cited_by: tuple[str, ...]


@dataclass(frozen=True)
class Page:
    scanned: int
    at_limit: bool
    candidates: tuple[Candidate, ...]


def key(raw: str) -> str | None:
    """Match article URLs across versions without mixing identifier namespaces."""
    url = urlsplit(raw)
    if url.hostname in {"aixiv.online", "hexagonmath.org"}:
        match = re.fullmatch(r"/(?:abs/|pdf/|src/)?([0-9]{4}\.[0-9]{5})(?:v[1-9][0-9]*)?(?:\.pdf)?/?",
                             url.path)
        if match:
            return f"{url.hostname}/{match[1]}"
    if url.hostname == "zenodo.org":
        if match := re.fullmatch(r"/records?/([0-9]+)/?", url.path):
            return "10.5281/zenodo." + match[1]
    if url.hostname in {"arxiv.org", "www.arxiv.org", "export.arxiv.org", "doi.org", "dx.doi.org"}:
        try:
            return scout_citations.identifier(raw)
        except ValueError:
            return None
    return None


def citation_index(papers: Path) -> dict[str, set[str]]:
    index = scout_citations.citation_index(papers)
    for path in papers.glob("*/paper.json"):
        paper = json.loads(path.read_text(encoding="utf-8"))
        for ref in (paper.get("source_attribution", {}), *paper.get("sources", []),
                    *paper.get("literature_records", [])):
            article = key(ref.get("url") or ref.get("source_url") or "")
            if article:
                index.setdefault(article, set()).add(paper["id"])
    return index


def link(record: object) -> str | None:
    if record is None:
        return None
    if isinstance(record, dict) and isinstance(record.get("url"), str):
        url = urlsplit(record["url"])
        if url.scheme in ("http", "https") and url.hostname:
            return record["url"]
    raise ValueError("Expected a web link")


def parse(hit: object, citations: dict[str, set[str]]) -> Candidate | None:
    match hit:
        case {"withdrawn": True} | {"listed": False}:
            return None
        case {"aixiv_id": str(number), "title": str(title), "authors": list(authors),
              "published": str(published), "abstract": str(abstract),
              "withdrawn": False, "listed": True} if (
                  NUMBER.fullmatch(number) and all(isinstance(a, str) for a in authors)):
            url = f"https://aixiv.online/abs/{number}"
            source = link(hit.get("source"))
            cited = set()
            for item in (url, source):
                if item and (article := key(item)):
                    cited.update(citations.get(article, ()))
            return Candidate(title, tuple(authors), published, url, source,
                             link(hit.get("repository")), abstract, tuple(sorted(cited)))
        case _:
            raise ValueError("Incomplete aiXiv record")


def scout(query: str, *, limit: int = 100, papers: Path = PAPERS) -> Page:
    """Return the best matches. Full-text searches can ignore offset and return a null total."""
    if not query.strip() or not 1 <= limit <= 100:
        raise ValueError("Use a query and a limit from 1 to 100")
    params = urlencode({"q": query.strip(), "limit": limit})
    request = Request(ENDPOINT + "?" + params,
                      headers={"User-Agent": "beatarxiv-scout/1.0 (+https://beatarxiv.org)"})
    with urlopen(request, timeout=45) as response:
        data = json.load(response)
    match data:
        case {"count": int(count), "papers": list(hits)} if type(count) is int and count == len(hits) <= limit:
            citations = citation_index(papers)
            found = tuple(c for hit in hits if (c := parse(hit, citations)) is not None)
            # Count before filtering so that hidden hits never conceal truncation.
            return Page(count, count == limit, found)
        case _:
            raise ValueError("Unexpected aiXiv search response")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--limit", type=int, default=25)
    args = parser.parse_args()
    try:
        result = scout(args.query, limit=args.limit)
    except (OSError, ValueError) as exc:
        print(f"aiXiv search failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(asdict(result), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

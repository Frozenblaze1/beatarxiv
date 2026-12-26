#!/usr/bin/env python3
"""Find papers citing a DOI or arXiv article. List a benchmark's seeds with --sources."""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote, unquote, urlencode, urlsplit
from urllib.request import Request, urlopen

import scout_arxiv
import scout_zenodo

PAPERS = Path(__file__).resolve().parents[1] / "papers"
WORKS = "https://api.openalex.org/works"
FIELDS = "id,display_name,publication_year,doi"
PAGE_SIZE = 50


@dataclass(frozen=True)
class Work:
    url: str
    title: str | None
    year: int | None
    doi: str | None
    cited_by: tuple[str, ...]  # Benchmarks referencing the DOI in the checkout.


@dataclass(frozen=True)
class Page:
    requested_doi: str
    source: Work
    total: int
    next_page: int | None
    candidates: tuple[Work, ...]


def identifier(raw: str) -> str:
    """Use the versionless DataCite DOI for an arXiv reference."""
    key = raw.strip()
    url = urlsplit(key)
    if url.hostname in ("doi.org", "dx.doi.org"):
        key = unquote(url.path.lstrip("/"))
    elif url.hostname in ("arxiv.org", "www.arxiv.org", "export.arxiv.org"):
        kind, _, key = url.path.lstrip("/").partition("/")
        if kind not in ("abs", "pdf", "html"):
            raise ValueError("Expected an arXiv article URL")
        key = key.removesuffix(".pdf")
    if match := scout_arxiv.ID.fullmatch(key.casefold().removeprefix("arxiv:")):
        return "10.48550/arxiv." + match[1].casefold()
    if re.fullmatch(r"10\.\d{4,9}/\S+", key):
        return key.casefold()
    raise ValueError("Expected a DOI or arXiv identifier")


def citation_index(papers: Path) -> dict[str, set[str]]:
    index = scout_zenodo.citation_index(papers)
    for key, references in scout_arxiv.citation_index(papers).items():
        index.setdefault(identifier(key), set()).update(references)
    return index


def sources(benchmark: str, *, papers: Path = PAPERS) -> list[str]:
    """Return the unique seed DOIs for one catalog ID, without network access."""
    return sorted(key for key, ids in citation_index(papers).items() if benchmark in ids)


def fetch(path: str, **params: str | int) -> object:
    query = urlencode({"select": FIELDS, **params})
    request = Request(f"{WORKS}{path}?{query}",
                      headers={"User-Agent": "beatarxiv-scout/1.0 (+https://beatarxiv.org)"})
    with urlopen(request, timeout=45) as response:
        return json.load(response)


def work(record: object, index: dict[str, set[str]], *, seed: str = "") -> Work:
    match record:
        case {"id": str(url), "display_name": title, "publication_year": year, "doi": doi}:
            if (not re.fullmatch(r"https://openalex\.org/W[0-9]+", url)
                    or title is not None and not isinstance(title, str)
                    or year is not None and type(year) is not int
                    or doi is not None and not isinstance(doi, str)):
                raise ValueError("Unexpected OpenAlex work")
            normalized = identifier(doi) if doi else None
            # A journal DOI can resolve to the same record as a preprint.
            cited = index.get(seed, set()) | index.get(normalized or "", set())
            return Work(url, " ".join(title.split()) if title else None, year,
                        normalized, tuple(sorted(cited)))
        case _:
            raise ValueError("Incomplete OpenAlex work")


def scout(source: str, *, page: int = 1, papers: Path = PAPERS) -> Page:
    """Resolve one seed and fetch one page of incoming citations, newest first."""
    if page < 1:
        raise ValueError("Page must be positive")
    doi = identifier(source)
    index = citation_index(papers)
    seed = work(fetch("/https://doi.org/" + quote(doi, safe="/")), index, seed=doi)
    key = seed.url.rsplit("/", 1)[-1]
    payload = fetch("", filter=f"cites:{key}", sort="publication_date:desc",
                    page=page, per_page=PAGE_SIZE)
    match payload:
        case {"meta": {"count": int(total)} as meta, "results": list(rows)} if type(total) is int and total >= 0:
            current, size = meta.get("page"), meta.get("per_page")
            if type(current) is not int or current != page or type(size) is not int or size <= 0:
                raise ValueError("Unexpected OpenAlex pagination")
            if len(rows) != min(size, max(0, total - (page - 1) * size)):
                raise ValueError("Incomplete page of OpenAlex results")
            found = tuple(work(row, index) for row in rows)
            return Page(doi, seed, total, page + 1 if page * size < total else None, found)
        case _:
            raise ValueError("Unexpected OpenAlex citation list")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--sources", metavar="ID", help="List seed DOIs in a benchmark, offline")
    mode.add_argument("source", nargs="?", help="DOI or arXiv ID, with or without its URL")
    parser.add_argument("--page", type=int, default=1)
    args = parser.parse_args(argv)
    try:
        if args.sources is not None:
            if args.page != 1:
                parser.error("--page applies to a citation search")
            result = sources(args.sources)
            if not result:
                raise ValueError("Unknown benchmark or no indexed DOI or arXiv sources")
        else:
            result = asdict(scout(args.source, page=args.page))
    except (OSError, ValueError) as exc:
        print(f"Citation search failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

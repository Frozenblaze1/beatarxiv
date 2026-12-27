#!/usr/bin/env python3
"""Look for prior art across three archives. Keep other cases and partial results."""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from enum import Enum
from http.client import HTTPException
import json
from pathlib import Path
import re
import time
from unicodedata import category, normalize
import xml.etree.ElementTree as ET

import scout_aixiv
import scout_arxiv
import scout_zenodo


class Archive(str, Enum):
    ARXIV = "arxiv"
    AIXIV = "aixiv"
    ZENODO = "zenodo"


@dataclass(frozen=True)
class Lead:
    archive: Archive
    title: str
    url: str
    source_url: str | None
    cited_by: tuple[str, ...]


@dataclass(frozen=True)
class Coverage:
    archive: Archive
    topics: tuple[str, ...]
    scanned: int
    total: int | None
    next_start: int | None = None
    next_page: int | None = None
    refine: bool = False
    error: str | None = None


@dataclass(frozen=True)
class Report:
    topics: tuple[str, ...]
    params: tuple[int, ...]
    coverage: tuple[Coverage, ...]
    title_matches: tuple[Lead, ...]
    other_leads: tuple[Lead, ...]


def collect(archive: Archive, topics: tuple[str, ...], pages: int, papers: Path,
            leads: dict[str, Lead]) -> Coverage:
    start, page, scanned, total = 0, 1, 0, None
    try:
        if archive is Archive.AIXIV:
            a = scout_aixiv.scout(topics[0], limit=100, papers=papers)
            for c in a.candidates:
                leads[c.aixiv_url] = Lead(archive, c.title, c.aixiv_url, c.source_url, c.cited_by)
            return Coverage(archive, topics, a.scanned, None, refine=a.at_limit)

        for i in range(pages):
            before = len(leads)
            if archive is Archive.ARXIV:
                if i:
                    time.sleep(3)
                r = scout_arxiv.scout(topic=list(topics), start=start, max_results=100, papers=papers)
                for hit in r.candidates:
                    url = hit["arxiv_url"]
                    leads[url] = Lead(archive, hit["title"], url, None, tuple(hit["cited_by"]))
                scanned += r.scanned
                total = r.total
                if r.next_start is None or len(leads) - before != r.scanned:
                    return Coverage(archive, topics, scanned, total, next_start=r.next_start,
                                    refine=r.truncated or len(leads) - before != r.scanned)
                start = r.next_start
            else:
                z = scout_zenodo.scout(list(topics), page=page, papers=papers)
                for entry in z.candidates:
                    leads[entry.url] = Lead(archive, entry.title, entry.url, None, entry.cited_by)
                scanned += len(z.candidates)
                total = z.total
                if scanned != min(page * scout_zenodo.PAGE_SIZE, total) or len(leads) - before != len(z.candidates):
                    return Coverage(archive, topics, scanned, total, next_page=page, refine=True)
                if z.next_page is None:
                    return Coverage(archive, topics, scanned, total)
                page = z.next_page
    except (OSError, HTTPException, ValueError, ET.ParseError) as error:
        return Coverage(archive, topics, scanned, total, error=str(error) or type(error).__name__)
    if archive is Archive.ARXIV:
        return Coverage(archive, topics, scanned, total, next_start=start)
    return Coverage(archive, topics, scanned, total, next_page=page)


def number_variant(phrase: str) -> str:
    """Switch the last word between singular and plural, e.g. ruler <-> rulers."""
    head, _, word = phrase.rpartition(" ")
    if not word.isalpha() or word[0].isupper():
        return phrase
    lower = word.lower()
    if lower.endswith(("ss", "us", "is")):
        return phrase
    if lower.endswith(("ches", "shes", "xes", "sses")):
        word = word[:-2]
    elif lower.endswith("s"):
        word = word[:-1]
    elif lower.endswith(("ch", "sh", "x")):
        word += "es"
    else:
        word += "s"
    return f"{head} {word}" if head else word


def scout(topic: str, *, params: tuple[int, ...] = (), pages: int = 4,
          papers: Path = scout_arxiv.PAPERS) -> Report:
    topic = " ".join(topic.split())
    if not topic or '"' in topic or '\\' in topic or pages < 1:
        raise ValueError("Use a plain topic phrase and a positive page count")
    leads: dict[str, Lead] = {}
    # For example, Zenodo has returned no hits for "Sidon-Ramsey" while
    # the spaced form found two results with an en dash in the title.
    spaced = " ".join("".join(" " if category(c) == "Pd" else c for c in topic).split())
    # Zenodo titles are not stemmed: "sorting network" and "sorting networks"
    # returned disjoint sets of 8 and 66 records on 2026-12-27.
    topics = tuple(dict.fromkeys(form for term in (topic, spaced) if term
                                 for form in (term, number_variant(term))))
    coverage = (
        collect(Archive.ARXIV, topics, pages, papers, leads),
        collect(Archive.ZENODO, topics, pages, papers, leads),
        *(collect(Archive.AIXIV, (term,), 1, papers, leads) for term in topics),
    )
    # Rank literal tuples, never interpret their order, direction or significance.
    pattern = re.compile(r"\(\s*" + r"\s*,\s*".join(map(str, params)) + r"\s*\)")
    matches, other = [], []
    for lead in leads.values():
        if params and pattern.search(normalize("NFKC", lead.title)):
            matches.append(lead)
        else:
            other.append(lead)
    return Report(topics, params, coverage, tuple(matches), tuple(other))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic")
    parser.add_argument("--params", nargs="+", type=int, help="Show these parenthesized integers first")
    parser.add_argument("--pages", type=int, default=4, help="Maximum pages per paged archive")
    args = parser.parse_args()
    try:
        report = scout(args.topic, params=tuple(args.params or ()), pages=args.pages)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(asdict(report), indent=2, ensure_ascii=False))
    return int(any(result.error for result in report.coverage))


if __name__ == "__main__":
    raise SystemExit(main())

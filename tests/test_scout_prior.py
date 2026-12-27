"""Look for a buried parameter match even when an archive is down."""

from io import BytesIO
import json
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import scout_prior
from scout_prior import Archive


def archives(monkeypatch, *, fail_second=False):
    def respond(request, timeout):
        url = urlsplit(request.full_url)
        args = parse_qs(url.query)
        if url.hostname == "export.arxiv.org":
            raise TimeoutError()
        if url.hostname == "aixiv.online":
            # An import can be found by both spellings. Preserve the source.
            item = dict(title="Ten upper bounds", authors=["A"], published="2026-12-18",
                        abstract="Constructions", listed=True, withdrawn=False,
                        aixiv_id="2612.07819", source={"url": "https://example.org/original"})
            papers = [item]
            if args["q"] == ["two words"]:
                papers.append(dict(item, title="Disjoint rulers", aixiv_id="2612.07820"))
            return BytesIO(json.dumps({"count": len(papers), "papers": papers}).encode())
        if url.hostname != "zenodo.org":
            raise AssertionError(url.hostname)
        if '"two words"' not in args["q"][0]:
            return BytesIO(b'{"hits":{"total":0,"hits":[]}}')
        page = int(args["page"][0])
        size = int(args["size"][0])
        if page == 2 and fail_second:
            raise ConnectionResetError()
        titles = ["m(12, 70)", "m(7,12)", "m(12,7,1)"] + ["Previous table"] * (size-3)
        titles += ["m(12, 7) <= 428", "m(12,7) <= 429"]
        hits = [
            {"id": i+1, "created": "2026-12-21T15:47:31Z",
             "metadata": {"title": title, "publication_date": "2026-12-21"}}
            for i, title in enumerate(titles) if i // size == page-1
        ]
        return BytesIO(json.dumps({"hits": {"hits": hits, "total": len(titles)}}).encode())

    for module in (scout_prior.scout_arxiv, scout_prior.scout_aixiv, scout_prior.scout_zenodo):
        monkeypatch.setattr(module, "urlopen", respond)


def test_tuple_on_later_page_and_distinct_spellings(tmp_path, monkeypatch):
    archives(monkeypatch)
    report = scout_prior.scout("two–words", params=(12, 7), papers=tmp_path)
    assert len(report.title_matches) == 2
    assert len({lead.url for lead in report.title_matches if lead.archive is Archive.ZENODO}) == 2
    imports = [lead for lead in report.other_leads if lead.archive is Archive.AIXIV]
    assert len(imports) == 2 and all(hit.source_url == "https://example.org/original" for hit in imports)
    assert {c.archive for c in report.coverage if c.error} == {Archive.ARXIV}


@pytest.mark.parametrize("failed", [True, False])
def test_partial_results_survive_failure_or_page_limit(tmp_path, monkeypatch, failed):
    archives(monkeypatch, fail_second=failed)
    report = scout_prior.scout("two words", pages=2 if failed else 1, papers=tmp_path)
    zen, = (r for r in report.coverage if r.archive is Archive.ZENODO)
    assert zen.scanned == sum(hit.archive is Archive.ZENODO for hit in report.other_leads) > 0
    assert zen.scanned < zen.total
    assert bool(zen.error) if failed else zen.next_page == 2


@pytest.mark.parametrize("topic, expected", [
    ("sorting network", ("sorting network", "sorting networks")),
    ("Golomb rulers", ("Golomb rulers", "Golomb ruler")),
    ("Sidon-Ramsey", ("Sidon-Ramsey", "Sidon Ramsey")),
    ("analysis", ("analysis",)),
])
def test_unstemmed_archives_get_both_numbers(tmp_path, monkeypatch, topic, expected):
    queries = []

    def respond(request, timeout):
        queries.append(request.full_url)
        if "zenodo.org" in request.full_url:
            return BytesIO(b'{"hits":{"total":0,"hits":[]}}')
        if "aixiv.online" in request.full_url:
            return BytesIO(b'{"count":0,"papers":[]}')
        return BytesIO(b'<feed xmlns="http://www.w3.org/2005/Atom" '
                       b'xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/">'
                       b'<opensearch:totalResults>0</opensearch:totalResults></feed>')

    for module in (scout_prior.scout_arxiv, scout_prior.scout_aixiv, scout_prior.scout_zenodo):
        monkeypatch.setattr(module, "urlopen", respond)
    report = scout_prior.scout(topic, papers=tmp_path)
    zen, = (c for c in report.coverage if c.archive is Archive.ZENODO)
    assert zen.topics == expected
    zenodo_q = next(parse_qs(urlsplit(u).query)["q"][0] for u in queries if "zenodo.org" in u)
    assert all(f'"{form}"' in zenodo_q for form in expected)

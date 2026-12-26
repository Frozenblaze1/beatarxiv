"""Check incoming citations, preprint aliases and incomplete pages at the HTTP boundary."""

from io import BytesIO
import json
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import scout_citations as citations


@pytest.mark.parametrize("page", [1, 2])
def test_citing_works_keep_preprint_and_journal_matches(tmp_path, monkeypatch, page):
    journal = "10.1007/s00013-022-01745-x"
    for name, fields in [
        ("preprint", {"arxiv_id": "2105.10618v4"}),
        ("journal", {"primary_doi": journal.upper()}),
        ("related", {"sources": [{"url": "https://arxiv.org/pdf/2611.23066v1"}]}),
    ]:
        folder = tmp_path / name
        folder.mkdir()
        (folder / "paper.json").write_text(json.dumps({"id": name, **fields}))

    seed = {"id": "https://openalex.org/W3165507086", "display_name": "Polygons",
            "publication_year": 2022, "doi": f"https://doi.org/{journal}"}
    first = {"id": "https://openalex.org/W7236239352", "display_name": "Geometry",
             "publication_year": 2026, "doi": "https://doi.org/10.48550/arXiv.2611.23066"}
    second = {"id": "https://openalex.org/W123", "display_name": "Thesis",
              "publication_year": 2025, "doi": None}

    def respond(request, timeout):
        url = urlsplit(request.full_url)
        if url.path == "/works/https://doi.org/10.48550/arxiv.2105.10618":
            return BytesIO(json.dumps(seed).encode())
        query = parse_qs(url.query)
        assert query["filter"] == ["cites:W3165507086"]
        assert query["page"] == [str(page)]
        data = {"meta": {"count": 2, "page": page, "per_page": 1},
                "results": [[first, second][page - 1]]}
        return BytesIO(json.dumps(data).encode())

    monkeypatch.setattr(citations, "urlopen", respond)
    seeds = citations.sources("preprint", papers=tmp_path)
    assert seeds == ["10.48550/arxiv.2105.10618"]
    result = citations.scout("https://arxiv.org/abs/2105.10618v4", page=page, papers=tmp_path)
    assert result.requested_doi == seeds[0]
    assert result.source.doi == journal
    assert result.source.cited_by == ("journal", "preprint")
    assert result.next_page == (2 if page == 1 else None)
    candidate, = result.candidates
    assert candidate.cited_by == (("related",) if page == 1 else ())
    assert candidate.doi == ("10.48550/arxiv.2611.23066" if page == 1 else None)


@pytest.mark.parametrize("payload", [
    {"error": "rate limit"},
    {"meta": {"count": 3, "page": 1, "per_page": 50}, "results": []},
])
def test_missing_results_never_mean_no_citations(tmp_path, monkeypatch, payload):
    source = {"id": "https://openalex.org/W2052117459", "display_name": "Bounds",
              "publication_year": 1988, "doi": "https://doi.org/10.1109/18.2652"}

    def respond(request, timeout):
        data = source if urlsplit(request.full_url).path != "/works" else payload
        return BytesIO(json.dumps(data).encode())

    monkeypatch.setattr(citations, "urlopen", respond)
    with pytest.raises(ValueError):
        citations.scout("10.1109/18.2652", papers=tmp_path)

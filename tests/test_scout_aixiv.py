"""Public aiXiv search boundary, with a mirror and a native submission."""

from io import BytesIO
import json
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import scout_aixiv as aixiv


def test_native_and_imported_article_numbers_have_distinct_sources(tmp_path, monkeypatch):
    for name, fields in [
        ("threshold", {"sources": [{"url": "https://hexagonmath.org/pdf/2612.05269v2"}]}),
        ("index", {"literature_records": [{"source_url": "https://aixiv.online/abs/2612.08112"}]}),
        ("other", {"arxiv_id": "2612.08112v1"}),
        ("author", {"arxiv_id": "2612.12915v1"}),
        ("table", {"primary_doi": "10.5281/zenodo.25168537"}),
    ]:
        folder = tmp_path / name
        folder.mkdir()
        (folder / "paper.json").write_text(json.dumps({"id": name, **fields}))

    hit = dict(title="Partitions", authors=["A"], published="2026-12-21",
               abstract="Bound", listed=True, withdrawn=False)
    upstream = "https://hexagonmath.org/2612.05269"
    repo = "https://github.com/org/research"
    results = [
        dict(hit, aixiv_id="2612.08112", source={"url": upstream}),
        dict(hit, aixiv_id="2612.07819", source=None, repository={"url": repo}),
        dict(hit, aixiv_id="2612.03210", source={"url": "https://arxiv.org/abs/2612.12915"}),
        dict(hit, aixiv_id="2612.00102", source={"url": "https://zenodo.org/records/25168537"}),
        dict(hit, aixiv_id="2612.00789", listed=False),
        dict(hit, aixiv_id="2612.00987", withdrawn=True),
    ]

    def respond(request, timeout):
        params = parse_qs(urlsplit(request.full_url).query)
        assert params["q"] == ["SR(9) & Sidon"]
        batch = results[:int(params["limit"][0])]
        return BytesIO(json.dumps(dict(total=None, count=len(batch), papers=batch)).encode())

    monkeypatch.setattr(aixiv, "urlopen", respond)
    page = aixiv.scout("SR(9) & Sidon", limit=6, papers=tmp_path)
    mirror, native, arxiv, zenodo = page.candidates
    assert mirror.cited_by == ("index", "threshold")
    assert mirror.source_url == upstream
    assert native.repository_url == repo and native.source_url is None
    assert arxiv.cited_by == ("author",)
    assert zenodo.cited_by == ("table",)
    assert page.scanned == 6 and page.at_limit
    assert not aixiv.scout("SR(9) & Sidon", papers=tmp_path).at_limit


@pytest.mark.parametrize("data", [{"count": 1, "papers": []},
                                  {"count": 1, "papers": [{"aixiv_id": "2612.05269"}]}])
def test_incomplete_data_cannot_report_an_empty_search(tmp_path, monkeypatch, data):
    monkeypatch.setattr(aixiv, "urlopen", lambda *a, **kw: BytesIO(json.dumps(data).encode()))
    with pytest.raises(ValueError):
        aixiv.scout("Sidon", papers=tmp_path)

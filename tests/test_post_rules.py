"""Who may add or edit a post, and when it merges without a maintainer.

The auto-merge script is run whole, as the workflow holds it, against a stand-in for `gh`.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess
import sys
import textwrap

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_pr_guard as guard

WORKFLOW = ROOT / ".github" / "workflows" / "auto-merge.yml"
BASE, HEAD, FIRST = "a" * 40, "b" * 40, "c" * 40
ALICE = 111

FAKE_GH = '''#!{python}
import json, os, pathlib, sys
world = json.loads(pathlib.Path(os.environ["WORLD"]).read_text())
args = sys.argv[1:]
if args[:2] == ["run", "download"]:
    out = pathlib.Path(args[args.index("--dir") + 1]); out.mkdir(parents=True, exist_ok=True)
    (out / "meta.json").write_text(json.dumps(world["meta"])); sys.exit(0)
if args[:2] == ["pr", "merge"]:
    pathlib.Path(os.environ["WORLD"] + ".merged").write_text(" ".join(args)); sys.exit(0)
if args[0] != "api":
    sys.exit(0)
key = args[-1]
if key not in world["api"]:
    print("Not Found", file=sys.stderr); sys.exit(1)
data = world["api"][key]
print(json.dumps([data] if "--paginate" in args else data))
'''


def merged_pull(user_id: int, repo: str = "o/r", merged: str | None = "2026-12-30T00:00:00Z") -> dict:
    return {"merged_at": merged, "user": {"id": user_id}, "base": {"repo": {"full_name": repo}}}


@pytest.fixture
def run(tmp_path: Path):
    source = re.search(r"python3 - <<'PY'\n(.*?)\n +PY\n", WORKFLOW.read_text(encoding="utf-8"), re.S)
    script = tmp_path / "merge.py"
    script.write_text(textwrap.dedent(source.group(1)).replace("/tmp/ci-verified-meta", str(tmp_path / "meta")))
    gh = tmp_path / "bin" / "gh"
    gh.parent.mkdir()
    gh.write_text(FAKE_GH.replace("{python}", sys.executable))
    gh.chmod(0o755)

    def go(files, *, login="alice", user_id=ALICE, earlier=(merged_pull(ALICE),), featured=None, main=BASE, **over):
        entries = [f if isinstance(f, dict) else {"filename": f, "status": "added"} for f in files]
        folder = f"posts/{login.lower()}"
        api = {
            "repos/o/r/pulls/7": {
                "state": "open", "draft": False, "base": {"ref": "main"}, "mergeable": True,
                "head": {"sha": HEAD, "repo": {"full_name": f"{login}/r"}}, "changed_files": len(entries),
                "user": {"login": login, "id": user_id}, "created_at": "2026-12-31T00:00:00Z",
            },
            "repos/o/r/git/ref/heads/main": {"object": {"sha": main}},
            "repos/o/r/pulls/7/files?per_page=100": entries,
            f"repos/o/r/contents/docs/featured-posts.json?ref={BASE}": featured or {"onebetter": []},
            f"repos/o/r/commits?path={folder}&sha={BASE}&per_page=30": [{"sha": FIRST}] if earlier else [],
            f"repos/o/r/commits/{FIRST}/pulls": list(earlier),
        }
        api.update(over.get("api", {}))
        for key in over.get("missing", ()):
            api.pop(key)
        world = tmp_path / "world.json"
        world.write_text(json.dumps({
            "meta": {"pr_number": 7, "base_sha": BASE, "head_sha": HEAD, "merge_base": BASE}, "api": api,
        }))
        merged = Path(f"{world}.merged")
        merged.unlink(missing_ok=True)
        done = subprocess.run(
            [sys.executable, str(script)], capture_output=True, text=True, check=False,
            env={**os.environ, "PATH": f"{gh.parent}:{os.environ['PATH']}", "WORLD": str(world),
                 "REPO": "o/r", "HEAD_SHA": HEAD, "RUN_ID": "1"},
        )
        assert done.returncode == 0, done.stderr
        if merged.exists():
            assert f"--match-head-commit {HEAD}" in merged.read_text()
        return merged.exists(), done.stdout

    return go


def test_a_later_post_merges(run) -> None:
    assert run(["posts/alice/second-post.md"])[0]
    assert run([{"filename": "posts/alice/first-post.md", "status": "modified"}])[0]
    assert run(["posts/alice/second-post.md"], login="Alice")[0]


@pytest.mark.parametrize("earlier", [
    (),
    (merged_pull(222),),                    # A maintainer's edit, or a login that changed hands.
    (merged_pull(ALICE, merged=None),),     # Closed without merging.
    (merged_pull(ALICE, repo="alice/r"),),  # Merged in the author's fork.
])
def test_a_first_post_waits(run, earlier) -> None:
    merged, out = run(["posts/alice/first-post.md"], earlier=earlier)
    assert not merged and "first post" in out


@pytest.mark.parametrize("path", [
    "posts/bob/a-post.md",
    "posts/alice2/a-post.md",
    "posts/alice/../bob/a-post.md",
    "posts/alice/deep/a-post.md",
    "posts/Alice/a-post.md",
    "posts/alice/a-post.html",
    "posts/alice/a-post.md\n",
    "posts/a-post.md",
    "docs/featured-posts.json",
    "scripts/field_notes.py",
    "scripts/post_markdown.py",
    "scripts/check_pr_guard.py",
    ".github/workflows/auto-merge.yml",
    ".github/workflows/ci.yml",
    "tests/test_posts.py",
])
def test_nothing_outside_the_authors_folder_merges(run, path) -> None:
    """Even beside a valid post, and even for an approved author."""
    merged, out = run(["posts/alice/second-post.md", path])
    assert not merged and "non-Tier-1 path" in out


def test_removing_or_renaming_waits(run) -> None:
    assert not run([{"filename": "posts/alice/x-post.md", "status": "removed"}])[0]
    assert not run([{"filename": "posts/alice/x-post.md", "status": "renamed",
                     "previous_filename": "posts/bob/x-post.md"}])[0]


def test_edits_to_a_featured_post_wait(run) -> None:
    edit = [{"filename": "posts/alice/first-post.md", "status": "modified"}]
    merged, out = run(edit, featured={"onebetter": ["first-post"]})
    assert not merged and "featured" in out


def test_moved_or_unreadable_state_waits(run) -> None:
    post = ["posts/alice/second-post.md"]
    assert not run(post, main="d" * 40)[0]
    assert not run(post, user_id=None)[0]
    assert not run(post, missing=[f"repos/o/r/contents/docs/featured-posts.json?ref={BASE}"])[0]
    assert not run(post, missing=[f"repos/o/r/commits/{FIRST}/pulls"])[0]
    assert not run(post, api={"repos/o/r/pulls/7/files?per_page=100": []})[0]


def test_the_ci_guard_keeps_authors_in_their_own_folder(tmp_path: Path) -> None:
    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True, text=True).stdout.strip()

    def commit(changes: dict[str, str | None]) -> str:
        for name, text in changes.items():
            path = tmp_path / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.unlink(missing_ok=True) if text is None else path.write_text(text)
        git("add", "-A")
        git("-c", "user.name=T", "-c", "user.email=t@example.com", "commit", "-qm", "x")
        return git("rev-parse", "HEAD")

    git("init", "-qb", "main")
    base = commit({"posts/bob/his-post.md": "x", "posts/alice/old-post.md": "x", "docs/featured-posts.json": "{}"})

    def errors(author: str, changes: dict[str, str | None]) -> list[str]:
        git("checkout", "-q", base)
        head = commit(changes)
        return guard.check_protected_paths(tmp_path, base, head, pr_author=author)

    assert errors("alice", {"posts/alice/new-post.md": "x", "posts/alice/old-post.md": "y"}) == []
    assert errors("Alice", {"posts/alice/new-post.md": "x"}) == []
    for changes in (
        {"posts/bob/his-post.md": "hijacked"}, {"posts/bob/new-post.md": "x"}, {"posts/alice/old-post.md": None},
        {"posts/alice/page.html": "x"}, {"docs/featured-posts.json": "{\"onebetter\": []}"},
        {"scripts/post_markdown.py": "x"}, {".github/workflows/auto-merge.yml": "x"}, {"tests/test_posts.py": "x"},
    ):
        assert errors("alice", changes), changes
    assert errors("", {"posts/alice/new-post.md": "x"})
    assert errors(".*", {"posts/alice/new-post.md": "x"})

    git("checkout", "-q", base)
    (tmp_path / "posts/alice/link.md").symlink_to("../bob/his-post.md")
    assert guard.check_protected_paths(tmp_path, base, commit({}), pr_author="alice")

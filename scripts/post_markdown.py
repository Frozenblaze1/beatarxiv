"""Convert the small Markdown subset allowed in contributor posts to HTML.

Posts are untrusted text. This writer only ever emits the tags it creates itself, and
every character from the post passes through html.escape first, so raw HTML shows up as
the text the author typed. Supported: ## and ### headings, paragraphs, - and 1. lists,
> quotes, ``` code blocks, `code`, **bold**, *italics* and [label](https://...) links.
Images are left out. Standard library only.
"""

from __future__ import annotations

from html import escape
import re

from validate import is_valid_profile_website

FENCE_RE = re.compile(r"^```[^\n`]*\n(.*?)^```[ \t]*$", re.S | re.M)
LINK_RE = re.compile(r"\[([^\[\]\n]{1,160})\]\(([^\s()]{1,300})\)")
CODE_RE = re.compile(r"(`[^`\n]+`)")
LIST_MARKERS = (("ul", re.compile(r"[-*] +")), ("ol", re.compile(r"[0-9]{1,3}\. +")))
LINK_REL = "ugc nofollow noopener noreferrer"


def _emphasis(text: str) -> str:
    html = escape(text)
    html = re.sub(r"\*\*(?=\S)([^*]+?)(?<=\S)\*\*", r"<strong>\1</strong>", html)
    return re.sub(r"(?<![\w*])\*(?=\S)([^*]+?)(?<=\S)\*(?![\w*])", r"<em>\1</em>", html)


def _links(text: str) -> str:
    out, pos = [], 0
    for match in LINK_RE.finditer(text):
        out.append(_emphasis(text[pos:match.start()]))
        label, url = match.groups()
        if is_valid_profile_website(url):
            out.append(f'<a href="{escape(url, quote=True)}" rel="{LINK_REL}">{_emphasis(label)}</a>')
        else:
            out.append(escape(match.group(0)))
        pos = match.end()
    return "".join(out) + _emphasis(text[pos:])


def inline(text: str) -> str:
    """Render one run of text. Code spans win over links and emphasis."""
    parts = CODE_RE.split(text)
    return "".join(
        f"<code>{escape(part[1:-1])}</code>" if i % 2 else _links(part) for i, part in enumerate(parts)
    )


def _block(block: str) -> str:
    if heading := re.fullmatch(r"(#{2,3}) +(\S[^\n]*)", block):
        level = len(heading.group(1))
        return f"<h{level}>{inline(heading.group(2))}</h{level}>"
    lines = block.split("\n")
    if all(line.startswith(">") for line in lines):
        return f"<blockquote><p>{inline(' '.join(line[1:].strip() for line in lines))}</p></blockquote>"
    for tag, marker in LIST_MARKERS:
        if marker.match(lines[0]):
            items: list[str] = []
            for line in lines:
                if found := marker.match(line):
                    items.append(line[found.end():])
                else:
                    items[-1] += " " + line.strip()
            return f"<{tag}>" + "".join(f"<li>{inline(item)}</li>" for item in items) + f"</{tag}>"
    return f"<p>{inline(' '.join(line.strip() for line in lines))}</p>"


def render(source: str) -> str:
    out: list[str] = []
    for i, chunk in enumerate(FENCE_RE.split(source)):
        if i % 2:
            out.append(f"<pre><code>{escape(chunk)}</code></pre>")
        else:
            out.extend(_block(b.strip()) for b in re.split(r"\n[ \t]*\n", chunk) if b.strip())
    return "\n".join(out)


def _prose(source: str) -> str:
    return CODE_RE.sub("", "".join(FENCE_RE.split(source)[::2]))


def link_targets(source: str) -> list[str]:
    """Every [label](target) outside code, including the ones render() refuses to link."""
    return re.findall(r"\]\(\s*([^)\n]*)\)", _prose(source))


def excerpt(source: str, limit: int = 200) -> str:
    """Plain text of the first paragraph, for cards and page descriptions."""
    for block in re.split(r"\n[ \t]*\n", "".join(FENCE_RE.split(source)[::2])):
        block = block.strip()
        if block and not block.startswith(("#", ">", "- ", "* ")):
            text = " ".join(LINK_RE.sub(r"\1", block).replace("**", "").replace("`", "").split())
            return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"
    return ""

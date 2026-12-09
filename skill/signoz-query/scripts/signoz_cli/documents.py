"""官方文档 URL 归一化与 Markdown 章节结构。"""

import posixpath
import re
from urllib.parse import urlsplit, unquote

from .errors import CliError


def canonical_url(raw):
    if raw.startswith("/docs/"):
        raw = "https://signoz.io" + raw
    url = urlsplit(raw)
    path = posixpath.normpath(unquote(url.path))
    if url.scheme != "https" or url.netloc.lower() != "signoz.io" or not path.startswith("/docs/"):
        raise CliError("INVALID_ARGUMENT", "文档 URL 需要 https://signoz.io/docs/ 地址或 /docs/ 路径")
    path = path.removesuffix(".md").rstrip("/")
    return "https://signoz.io" + path + "/"


def slug(text):
    text = re.sub(r"[^\w\s/-]", "", text.lower(), flags=re.UNICODE)
    return re.sub(r"[\s_/-]+", "-", text).strip("-")


def headings(markdown):
    found, counts = [], {}
    fenced = None
    for number, line in enumerate(markdown.splitlines(keepends=True)):
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            if fenced is None:
                fenced = marker[1][0]
            elif marker[1][0] == fenced:
                fenced = None
            continue
        if fenced:
            continue
        match = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if not match:
            continue
        text = match[2]
        heading_id = slug(text)
        counts[heading_id] = counts.get(heading_id, 0) + 1
        if counts[heading_id] > 1:
            heading_id += "-" + str(counts[heading_id])
        found.append({"id": heading_id, "text": text, "level": len(match[1]), "line": number})
    return found

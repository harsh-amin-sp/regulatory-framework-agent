#!/usr/bin/env python3
"""First weekly source pass. Opens official URLs and rewrites local draft bodies.

Article rows are copied only from text returned by the opened page.
"""

from __future__ import annotations

import json
import re
import ssl
from concurrent.futures import ThreadPoolExecutor, as_completed
from html import escape, unescape
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
TODAY = "2026-12-03"
BODIES = ROOT / "build" / "bodies"
SOURCES = ROOT / "build" / "sources"
FORBIDDEN = {
    "5798232291",
    "5794005412",
    "5794070765",
    "5793644811",
    "5793906866",
    "5794136555",
    "5794431288",
}
KEYWORDS = re.compile(
    r"access|authenticat|identit|account|privilege|authoris|authoriz|credential|password|"
    r"personal data|security|personnel|log\b|logging|customer due diligence|cryptograph",
    re.I,
)
PRIMITIVES = [
    ("authentication and secrets", re.compile(r"authenticat|credential|password|cryptograph|secret", re.I)),
    ("least privilege", re.compile(r"least privilege|need-to-know|minim", re.I)),
    ("lifecycle", re.compile(r"terminat|revok|delet|retention|joiner", re.I)),
    ("audit events", re.compile(r"\blogs?\b|logging|record of|traceab", re.I)),
    ("certification", re.compile(r"review|recertif|reassess", re.I)),
    ("ownership", re.compile(r"\bowner\b|accountable|responsible person", re.I)),
    ("inventory", re.compile(r"inventory|register of", re.I)),
    ("segregation of duties", re.compile(r"segregation|separation of duties", re.I)),
]
AUTHORITY_PHRASES = [
    "European Parliament and of the Council",
    "European Commission",
    "United States Congress",
    "Federal Trade Commission",
    "Securities and Exchange Commission",
    "Department of Health and Human Services",
    "National Institute of Standards and Technology",
    "the Monetary Authority of Singapore",
    "Reserve Bank of India",
    "European Union Aviation Safety Agency",
]


def plain(html: str) -> str:
    text = re.sub(r"(?is)<script.*?>.*?</script>", " ", html)
    text = re.sub(r"(?is)<style.*?>.*?</style>", " ", text)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    text = unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def substantive(raw: str, text: str) -> bool:
    lowered_raw = raw.lower()
    if "awswafcookiedomainlist" in lowered_raw or "gokuprops" in lowered_raw:
        return False
    if len(text) < 2500:
        return False
    lowered = text.lower()
    if "request access" in lowered and "federal register" in lowered:
        return False
    return True


def fetch(url: str) -> dict:
    if not url:
        return {"opened": False, "status": 0, "text": "", "error": "no url"}
    request = Request(url, headers={"User-Agent": "SailPointRegulatoryDraft/1.0"})
    context = ssl.create_default_context()
    try:
        with urlopen(request, timeout=25, context=context) as response:
            status = getattr(response, "status", 200)
            raw = response.read(350_000)
            charset = response.headers.get_content_charset() or "utf-8"
            text = raw.decode(charset, errors="replace")
    except HTTPError as error:
        return {"opened": False, "status": error.code, "text": "", "error": str(error)}
    except (URLError, TimeoutError, OSError) as error:
        return {"opened": False, "status": 0, "text": "", "error": str(error)}
    lowered = text.lower()
    blocked = "cisco umbrella" in lowered or "access denied" in lowered[:1500] or "gokuprops" in lowered
    cleaned = plain(text)
    opened = status == 200 and not blocked and substantive(text, cleaned)
    return {
        "opened": opened,
        "status": status,
        "text": cleaned[:120_000] if opened else "",
        "error": "blocked" if blocked else "",
    }


def authority_from(text: str) -> str:
    for phrase in AUTHORITY_PHRASES:
        if phrase.lower() in text.lower():
            if phrase == "European Parliament and of the Council":
                return "European Parliament and the Council"
            return phrase
    return "[INFO GAP]"


def primitive_for(excerpt: str) -> str:
    for name, pattern in PRIMITIVES:
        if pattern.search(excerpt):
            return name
    return "[INFO GAP]"


def lens(excerpt: str, human: bool) -> str:
    words = excerpt.lower()
    mentions_people = any(token in words for token in ("person", "staff", "employee", "user", "personnel"))
    mentions_systems = any(token in words for token in ("system", "service", "automated", "machine", "application"))
    quote = excerpt[:220].strip()
    if human and mentions_people:
        return quote
    if not human and mentions_systems and not mentions_people:
        return quote
    if human and not mentions_systems:
        return quote
    return "[INFO GAP] The opened text does not separate this lens."


def extract_rows(text: str) -> list[dict]:
    rows = []
    seen = set()
    patterns = [
        ("Article", re.compile(r"\bArticle\s+(\d+[A-Za-z]?(?:\(\d+\))?)")),
        ("Section", re.compile(r"\bSection\s+(\d+[A-Za-z0-9().-]*)")),
        ("§", re.compile(r"§\s*(\d+\.\d+)")),
    ]
    for label, pattern in patterns:
        for match in pattern.finditer(text):
            number = match.group(1)
            key = f"{label} {number}"
            if key in seen:
                continue
            excerpt = text[match.end(): match.end() + 500].strip(" .;-")
            if not KEYWORDS.search(excerpt):
                continue
            seen.add(key)
            rows.append({
                "citation": key,
                "obligation": excerpt[:280].strip(),
                "human": lens(excerpt, True),
                "nonhuman": lens(excerpt, False),
                "primitive": primitive_for(excerpt),
                "gap": "[INFO GAP]" if primitive_for(excerpt) == "[INFO GAP]" else "",
            })
            if len(rows) == 4:
                return rows
    return rows


def html_rows(rows: list[dict]) -> str:
    if not rows:
        return (
            "<tr><td><p>[INFO GAP]</p></td><td><p>The official text was not opened, or the opened text did not yield an identity or access obligation in this run. This row is not a control mapping.</p></td>"
            "<td><p>[INFO GAP]</p></td><td><p>[INFO GAP]</p></td><td><p>[INFO GAP]</p></td><td><p>[INFO GAP]</p></td></tr>"
        )
    parts = []
    for row in rows:
        gap = escape(row["gap"] or "None recorded from the opened text.")
        parts.append(
            "<tr>"
            f"<td><p>{escape(row['citation'])}</p></td>"
            f"<td><p>{escape(row['obligation'])}</p></td>"
            f"<td><p>{escape(row['human'])}</p></td>"
            f"<td><p>{escape(row['nonhuman'])}</p></td>"
            f"<td><p>{escape(row['primitive'])}</p></td>"
            f"<td><p>{gap}</p></td>"
            "</tr>"
        )
    return "".join(parts)


def patch_html(path: Path, item: dict, opened: bool, rows: list[dict], authority: str) -> None:
    html = path.read_text(encoding="utf-8")
    if "<th><p>Authority</p></th>" not in html:
        html = html.replace(
            "<tr><th><p>Kind</p></th>",
            f"<tr><th><p>Authority</p></th><td><p>{escape(authority)}</p></td></tr><tr><th><p>Kind</p></th>",
            1,
        )
    date = TODAY if opened else "Not opened on 2026-12-03"
    html = re.sub(
        r"(<th><p>Date checked</p></th><td><p>).*?(</p></td>)",
        rf"\g<1>{date}\2",
        html,
        count=1,
    )
    color = "green" if opened else "yellow"
    label = "Source checked" if opened else "Verification pending"
    html = re.sub(
        r'<span data-type="status" data-color="[^"]+">[^<]+</span>',
        f'<span data-type="status" data-color="{color}">{label}</span>',
        html,
        count=1,
    )
    html = re.sub(
        r"(<h2>Article or control mapping</h2>.*?<tbody>).*?(</tbody>)",
        rf"\1{html_rows(rows)}\2",
        html,
        count=1,
        flags=re.S,
    )
    if opened and rows:
        log = (
            f"Page status: Source checked. Official URL opened on {TODAY}. "
            f"Mapping rows are excerpts from that text. Authority: {authority}."
        )
    elif opened:
        log = (
            f"Page status: Source checked. Official URL opened on {TODAY}. "
            "No identity or access article excerpt was extracted, so the mapping row stays [INFO GAP]. "
            f"Authority: {authority}."
        )
    else:
        log = (
            "Page status: Verification pending. The official URL did not open on 2026-12-03. "
            "The mapping row stays [INFO GAP]."
        )
    html = re.sub(
        r"(<h2>Source log</h2>\s*<p>).*?(</p>)",
        rf"\1{escape(log)}\2",
        html,
        count=1,
        flags=re.S,
    )
    path.write_text(html, encoding="utf-8")


def carried_articles(markdown: str) -> set[str]:
    return set(re.findall(r"\bArt(?:icle)?\.?\s+(\d+)", markdown))


def patch_markdown(path: Path, opened: bool, text: str, authority: str) -> bool:
    markdown = path.read_text(encoding="utf-8")
    if "| Authority |" not in markdown:
        markdown = markdown.replace(
            "| Legal status |",
            f"| Authority | {authority} |\n| Legal status |",
            1,
        )
    date = TODAY if opened else "Not opened on 2026-12-03"
    markdown = re.sub(r"\| Date checked \| .* \|", f"| Date checked | {date} |", markdown, count=1)
    found = carried_articles(markdown)
    confirmed = {number for number in found if re.search(rf"\bArticle\s+{number}\b", text)}
    verified = opened and len(confirmed) >= 3
    status = "Source checked" if opened else "Verification pending"
    markdown = re.sub(r"\| Page status \| .* \|", f"| Page status | {status} |", markdown, count=1)
    note = (
        f"First weekly run on {TODAY}. The carried article table was not replaced. "
        + (
            f"The official URL opened. Article numbers present both in the carried table and the opened text: {', '.join(sorted(confirmed, key=int)[:12])}."
            if verified
            else "The official URL did not confirm at least three carried article numbers, so this mapping stays verification pending."
            if opened
            else "The official URL did not open, so this mapping stays verification pending."
        )
    )
    markdown = re.sub(
        r"(## Source log\s*\n\n).*",
        rf"\1{note}\n",
        markdown,
        count=1,
        flags=re.S,
    )
    path.write_text(markdown, encoding="utf-8")
    return verified


def link_catalogs(manifest: dict) -> None:
    by_name = {item["name"]: item["confluenceContentId"] for item in manifest["frameworks"]}
    for path in BODIES.glob("catalog-*.html"):
        html = path.read_text(encoding="utf-8")
        for name, content_id in by_name.items():
            if content_id in FORBIDDEN:
                raise SystemExit(content_id)
            needle = f"<td><p>{escape(name)}</p></td>"
            url = f"https://sailpoint.atlassian.net/wiki/spaces/~62b3542533a882e2be4a2911/pages/{content_id}"
            linked = f'<td><p><a href="{url}">{escape(name)}</a></p></td>'
            html = html.replace(needle, linked)
        path.write_text(html, encoding="utf-8")


def main() -> None:
    manifest = json.loads((ROOT / "catalog" / "manifest.json").read_text(encoding="utf-8"))
    SOURCES.mkdir(parents=True, exist_ok=True)
    results = {}
    with ThreadPoolExecutor(max_workers=12) as pool:
        futures = {pool.submit(fetch, item["officialUrl"]): item["id"] for item in manifest["frameworks"]}
        for future in as_completed(futures):
            framework_id = futures[future]
            results[framework_id] = future.result()
            print(framework_id, results[framework_id]["opened"], results[framework_id]["status"], flush=True)

    opened_count = 0
    extracted_count = 0
    for item in manifest["frameworks"]:
        content_id = str(item.get("confluenceContentId") or "")
        if content_id in FORBIDDEN:
            raise SystemExit(f"refusing draft id {content_id}")
        result = results[item["id"]]
        text = result["text"]
        opened = bool(result["opened"])
        authority = authority_from(text) if opened else "[INFO GAP]"
        item["authority"] = authority
        item["lastRunOn"] = TODAY
        item["identityChecked"] = opened or bool(item.get("identityChecked"))
        if item.get("copyFromContentId"):
            verified = patch_markdown(BODIES / f"{item['id']}-revision.md", opened, text, authority)
            item["mappingExtracted"] = verified
            item["pageStatus"] = "checked" if opened else "verification-pending"
            item["checkedOn"] = TODAY if opened else ""
        else:
            rows = extract_rows(text) if opened else []
            patch_html(BODIES / f"{item['id']}.html", item, opened, rows, authority)
            item["mappingExtracted"] = bool(rows)
            if opened:
                item["pageStatus"] = "checked"
                item["checkedOn"] = TODAY
            else:
                item["pageStatus"] = "verification-pending"
                item["checkedOn"] = ""
        if opened:
            opened_count += 1
        if item["mappingExtracted"]:
            extracted_count += 1
        (SOURCES / f"{item['id']}.json").write_text(
            json.dumps({"opened": opened, "status": result["status"], "error": result["error"], "authority": authority}, indent=2) + "\n",
            encoding="utf-8",
        )

    link_catalogs(manifest)
    log = BODIES / "run-log.html"
    existing = log.read_text(encoding="utf-8")
    existing = re.sub(r"<p>First weekly run on 2026-12-03\..*</p>\n?", "", existing, flags=re.S)
    log.write_text(
        existing
        + f"<p>First weekly run on {TODAY}. Opened {opened_count} official URLs. "
        + f"Extracted or confirmed mapping rows for {extracted_count} frameworks. "
        + "Pages whose URL did not open stay verification pending with an [INFO GAP] mapping row. "
        + "RST pages were not edited.</p>\n",
        encoding="utf-8",
    )
    (ROOT / "catalog" / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    queue = []
    uploaded = json.loads((ROOT / "build" / "uploaded-all.json").read_text(encoding="utf-8"))
    for item in manifest["frameworks"]:
        key = f"{item['id']}-revision" if item.get("copyFromContentId") else item["id"]
        ext = "md" if item.get("copyFromContentId") else "html"
        queue.append({
            "key": key,
            "contentId": item["confluenceContentId"],
            "format": "markdown" if ext == "md" else "html",
            "bodyFile": str(BODIES / f"{key}.{ext}"),
        })
    for key, content_id in uploaded.items():
        if key.startswith("catalog-") or key == "run-log":
            queue.append({
                "key": key,
                "contentId": content_id,
                "format": "html",
                "bodyFile": str(BODIES / f"{key}.html"),
            })
    for row in queue:
        if str(row["contentId"]) in FORBIDDEN:
            raise SystemExit(row)
    (ROOT / "build" / "update-queue.json").write_text(json.dumps(queue, indent=2) + "\n", encoding="utf-8")
    print("opened", opened_count, "extracted", extracted_count, "updates", len(queue))


if __name__ == "__main__":
    main()

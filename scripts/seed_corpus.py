#!/usr/bin/env python3
"""Build catalog/manifest.json and build/pages/*.json from scripts/frameworks.json."""

from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "scripts" / "frameworks.json"
SOURCES = ROOT / "scripts" / "rst-sources.json"
MANIFEST = ROOT / "catalog" / "manifest.json"
PAGES = ROOT / "build" / "pages"
TODAY = "2026-12-03"

INDUSTRIES = [
    ("horizontal", "Horizontal privacy, cybersecurity, identity, and trust"),
    ("product", "Product, industrial, and operational technology"),
    ("data", "Data, cloud, and digital platforms"),
    ("infrastructure", "Critical infrastructure, utilities, and transport"),
    ("financial", "Financial services, payments, insurance, and markets"),
    ("health", "Health and life sciences"),
    ("ai", "Artificial intelligence"),
    ("workforce", "Public sector and workforce identity"),
]

REGIONS = [
    ("eu-eea", "European Union and EEA", "European Union and EEA"),
    ("uk", "United Kingdom", "United Kingdom"),
    ("ch-europe", "Switzerland and other non-EU Europe", "Switzerland and other non-EU Europe"),
    ("us", "United States", "United States"),
    ("ca", "Canada", "Canada"),
    ("latam", "Latin America and the Caribbean", "Latin America and the Caribbean"),
    ("au-nz", "Australia, New Zealand, and other Oceania", "Australia, New Zealand, and other Oceania"),
    ("jp-kr", "Japan and South Korea", "Japan and South Korea"),
    ("cn-hk", "China, Hong Kong, Macau, and Taiwan", "China, Hong Kong, Macau, and Taiwan"),
    ("in", "India", "India"),
    ("sea", "Southeast Asia", "Southeast Asia"),
    ("me", "Middle East and Türkiye", "Middle East and Türkiye"),
    ("af", "Africa", "Africa"),
    ("eurasia", "Eurasia and Central Asia", "Eurasia and Central Asia"),
    ("international", "International standards and cross-border duties", "International standards"),
]


def status_color(page_status: str) -> str:
    if page_status == "checked":
        return "green"
    if page_status == "catalog-only":
        return "blue"
    return "yellow"


def legal_label(value: str) -> str:
    return {
        "in-force": "In force",
        "adopted-not-applicable": "Adopted, not yet applicable",
        "proposal": "Proposal",
        "supervisory-guidance": "Supervisory guidance",
        "superseded": "Superseded",
        "gap-note": "No standalone instrument",
        "standard": "Standard, not a statute",
    }.get(value, value)


def page_label(value: str) -> str:
    return {
        "checked": "Identity checked",
        "verification-pending": "Verification pending",
        "catalog-only": "Catalog only",
    }.get(value, value)


def lozenge(color: str, label: str) -> str:
    return f'<span data-type="status" data-color="{color}">{escape(label)}</span>'


def p(text: str) -> str:
    return f"<p>{text}</p>"


def h(level: int, text: str) -> str:
    return f"<h{level}>{escape(text)}</h{level}>"


def cell(text: str) -> str:
    return f"<td><p>{text}</p></td>"


def head(text: str) -> str:
    return f"<th><p>{escape(text)}</p></th>"


def linkify(url: str) -> str:
    if not url:
        return "[INFO GAP] Official URL not recorded."
    safe = escape(url, quote=True)
    return f'<a href="{safe}">{safe}</a>'


def framework_record(raw: dict) -> dict:
    identity = bool(raw.get("identityChecked"))
    record = {
        "id": raw["id"],
        "regionId": raw["regionId"],
        "industryId": raw["industryId"],
        "name": raw["name"],
        "citation": raw["citation"],
        "legalStatus": raw["legalStatus"],
        "kind": raw["kind"],
        "scope": raw["scope"],
        "summary": raw["summary"],
        "humanFocus": raw["humanFocus"],
        "nonHumanFocus": raw["nonHumanFocus"],
        "interregion": raw["interregion"],
        "officialUrl": raw.get("officialUrl", ""),
        "identityChecked": identity,
        "checkedOn": TODAY if identity else "",
        "pageStatus": "checked" if identity else "verification-pending",
        "confluenceContentId": "",
        "batch": raw["batch"],
        "copyFromContentId": raw.get("copyFromContentId", ""),
    }
    if record["copyFromContentId"]:
        record["pageStatus"] = "verification-pending"
        record["identityChecked"] = False
        record["checkedOn"] = ""
    return record


def framework_html(item: dict) -> str:
    checked = item["pageStatus"] == "checked"
    date = item["checkedOn"] or "Not checked"
    mapping = (
        "<tr>"
        + cell("[INFO GAP]")
        + cell("Instrument identity was confirmed from the official source. Article-level obligations are not extracted in this draft.")
        + cell("[INFO GAP]")
        + cell("[INFO GAP]")
        + cell("[INFO GAP]")
        + cell("[INFO GAP] Do not treat this row as a control mapping.")
        + "</tr>"
        if checked
        else "<tr>"
        + cell("[INFO GAP]")
        + cell("The official text was not checked in this run. This row is not a control mapping.")
        + cell("[INFO GAP]")
        + cell("[INFO GAP]")
        + cell("[INFO GAP]")
        + cell("[INFO GAP]")
        + "</tr>"
    )
    catalog_note = (
        "This paragraph is a catalog summary. It is not a verified reading of the official text."
        if not checked
        else "The identity row was checked against the official source on the date in the table. The summary below is still a catalog description, not an article extraction."
    )
    parts = [
        p(lozenge(status_color(item["pageStatus"]), page_label(item["pageStatus"]))),
        h(1, item["name"]),
        p(catalog_note),
        h(2, "Instrument identity"),
        "<table><thead><tr>"
        + head("Field")
        + head("Value")
        + "</tr></thead><tbody>"
        + "<tr>" + head("Citation") + cell(escape(item["citation"])) + "</tr>"
        + "<tr>" + head("Legal status") + cell(escape(legal_label(item["legalStatus"]))) + "</tr>"
        + "<tr>" + head("Kind") + cell(escape(item["kind"])) + "</tr>"
        + "<tr>" + head("Official URL") + cell(linkify(item["officialUrl"])) + "</tr>"
        + "<tr>" + head("Date checked") + cell(escape(date)) + "</tr>"
        + "</tbody></table>",
        h(2, "Background, context, and objectives"),
        p(escape(item["summary"])),
        h(2, "Who is in scope, and which industry"),
        p(escape(item["scope"])),
        h(2, "Human identities and non-human accounts"),
        p("<strong>Human identities.</strong> " + escape(item["humanFocus"])),
        p("<strong>Non-human accounts.</strong> " + escape(item["nonHumanFocus"])),
        h(2, "Requirements and the ISC support continuum"),
        p("Map a requirement only after the official text is read. Use only these Identity Security Cloud primitives: inventory, ownership, lifecycle, least privilege, segregation of duties, certification, authentication and secrets, and audit events."),
        p("Where a primitive cannot evidence the requirement, mark [PROCESS GAP], [INFO GAP], or [PLATFORM GAP]. Do not estimate coverage."),
        h(2, "Article or control mapping"),
        p("Columns are citation, obligation, human identities, non-human accounts, ISC primitive, and gap."),
        "<table><thead><tr>"
        + "".join(head(name) for name in ["Citation", "Obligation", "Human identities", "Non-human accounts", "ISC primitive", "Gap"])
        + "</tr></thead><tbody>"
        + mapping
        + "</tbody></table>",
        h(2, "Human vs non-human comparison"),
        "<table><thead><tr>"
        + head("Lens")
        + head("Catalog focus, pending extraction")
        + "</tr></thead><tbody>"
        + "<tr>" + cell("Human identities") + cell(escape(item["humanFocus"])) + "</tr>"
        + "<tr>" + cell("Non-human accounts") + cell(escape(item["nonHumanFocus"])) + "</tr>"
        + "</tbody></table>",
        h(2, "Inter-region duties"),
        p(escape(item["interregion"])),
        h(2, "Audit quick reference"),
        "<ul><li>" + escape(f"Confirm the instrument at {item['officialUrl'] or 'the official gazette'} before you rely on this page.") + "</li>"
        + "<li>Separate evidence for human identities and for non-human accounts.</li>"
        + "<li>Record the legal version and the check date on the evidence pack.</li></ul>",
        h(2, "Source log"),
        p(escape(
            f"Page status: {page_label(item['pageStatus'])}. "
            + (f"Identity checked on {item['checkedOn']}. " if item["checkedOn"] else "Official text not checked in this run. ")
            + "Article obligations are not copied into this draft."
        )),
    ]
    return "\n".join(parts)


def catalog_html(region: dict, items: list[dict], industry_names: dict[str, str]) -> str:
    by_industry: dict[str, list[dict]] = {key: [] for key, _ in INDUSTRIES}
    for item in items:
        by_industry.setdefault(item["industryId"], []).append(item)
    parts = [
        h(1, f"{region['name']} regulatory catalog"),
        p("Use this catalog to choose a framework, then open its draft blueprint. A row is not an audit mapping. Article pages state whether the official text has been checked."),
    ]
    for key, label in INDUSTRIES:
        parts.append(h(2, label))
        group = by_industry.get(key, [])
        if not group:
            horizontal = [item["name"] for item in by_industry.get("horizontal", [])]
            fallback = ", ".join(horizontal) if horizontal else "the horizontal instruments listed for this region"
            parts.append(p(escape(
                f"No standalone instrument is listed for this category. Where an identity duty still arises, start with {fallback}."
            )))
            continue
        rows = []
        for item in group:
            rows.append(
                "<tr>"
                + cell(escape(item["name"]))
                + cell(escape(item["citation"]))
                + cell(escape(legal_label(item["legalStatus"])))
                + cell(escape(item["scope"]))
                + cell(escape(item["summary"]))
                + "</tr>"
            )
        parts.append(
            "<table><thead><tr>"
            + "".join(head(name) for name in ["Instrument", "Citation", "Legal status", "Scope", "Description"])
            + "</tr></thead><tbody>"
            + "".join(rows)
            + "</tbody></table>"
        )
    parts.append(h(2, "Human vs non-human matrix"))
    matrix = []
    for item in items:
        matrix.append(
            "<tr>"
            + cell(escape(item["name"]))
            + cell(escape(item["humanFocus"]))
            + cell(escape(item["nonHumanFocus"]))
            + "</tr>"
        )
    if matrix:
        parts.append(
            "<table><thead><tr>"
            + head("Instrument")
            + head("Human identities")
            + head("Non-human accounts")
            + "</tr></thead><tbody>"
            + "".join(matrix)
            + "</tbody></table>"
        )
    else:
        parts.append(p("No instruments are listed for this region yet."))
    parts.append(p("Industry labels in this catalog: " + escape(", ".join(industry_names.values())) + "."))
    return "\n".join(parts)


def index_html(regions: list[dict]) -> str:
    items = "".join(f"<li>{escape(region['name'])}</li>" for region in regions)
    return "\n".join([
        h(1, "Regulatory compliance blueprint index"),
        p("These drafts map identity and access duties onto SailPoint Identity Security Cloud. They live in the IMA Framework Document Drafts folder. Pages in the RST space are unchanged."),
        p("Start with a region catalog. Open a framework page only after you read its source log. A verification-pending page has no article mapping."),
        h(2, "Regions"),
        f"<ul>{items}</ul>",
        h(2, "How a weekly run updates a page"),
        "<ol><li>Open the official source named on the page.</li><li>Extract only the obligations the source states.</li><li>Map each obligation to human identities and to non-human accounts.</li><li>Record the URL and the check date.</li><li>Leave a gap label where the source or the product does not answer.</li></ol>",
    ])


def industry_html(items: list[dict], industry_names: dict[str, str], region_names: dict[str, str]) -> str:
    parts = [
        h(1, "Industry coverage across regions"),
        p("Each region catalog uses the same industry categories. This page shows where a category has a listed instrument and where it does not."),
    ]
    for key, label in INDUSTRIES:
        parts.append(h(2, label))
        group = [item for item in items if item["industryId"] == key]
        if not group:
            parts.append(p("No instrument is listed in this category."))
            continue
        rows = []
        for item in group:
            rows.append(
                "<tr>"
                + cell(escape(region_names.get(item["regionId"], item["regionId"])))
                + cell(escape(item["name"]))
                + cell(escape(item["citation"]))
                + cell(escape(legal_label(item["legalStatus"])))
                + "</tr>"
            )
        parts.append(
            "<table><thead><tr>"
            + "".join(head(name) for name in ["Region", "Instrument", "Citation", "Legal status"])
            + "</tr></thead><tbody>"
            + "".join(rows)
            + "</tbody></table>"
        )
    parts.append(p("Category names: " + escape("; ".join(industry_names.values())) + "."))
    return "\n".join(parts)


def interregion_html() -> str:
    rows = [
        ("GDPR and adequacy", "A group policy does not replace a local-entity duty. Transfer tools and local employment rules can both apply to the same identity record."),
        ("PIPL and data localization", "Access from outside the People's Republic of China to personal information stored there can require a separate lawful mechanism. Do not treat a GDPR control as a substitute."),
        ("DORA and the UK critical-third-party regime", "DORA applies to in-scope EU financial entities and ICT providers. The UK regime is a separate statute and supervisory regime. A vendor can face both."),
        ("US state privacy and federal sector laws", "A state consumer law and HIPAA, GLBA, or a sector rule can apply to different data in the same tenant. Map each duty on its own page."),
        ("Extraterritorial scope", "Several privacy and cyber statutes apply to entities outside the legislating territory when they offer services there or process protected data. Confirm the trigger in the official text before you scope a tenant."),
        ("Group entities and ICT third parties", "Record which legal entity owns the identity, which entity owns the system, and which third party operates a non-human account. Those can be three different parties."),
    ]
    body = "".join(
        "<tr>" + cell(escape(title)) + cell(escape(text)) + "</tr>" for title, text in rows
    )
    return "\n".join([
        h(1, "Inter-region compliance obligations"),
        p("Use this page when one tenant, vendor, or identity crosses borders. It does not replace the framework page for each statute."),
        "<table><thead><tr>" + head("Topic") + head("What to check") + "</tr></thead><tbody>" + body + "</tbody></table>",
        h(2, "Standards that are not statutes"),
        p("ISO/IEC 27001, NIST Cybersecurity Framework, NIST SP 800-53, PCI DSS, the SWIFT Customer Security Controls Framework, and the Basel operational-resilience principles are listed under International standards. Label them as standards or supervisory guidance, not as statutes."),
        h(2, "Evidence for a cross-border control"),
        "<ul><li>Name each instrument and its legal status.</li><li>Name the entity in scope.</li><li>Separate human identities from non-human accounts.</li><li>Keep the official version and the check date on the evidence.</li></ul>",
    ])


def heading_key(line: str) -> str | None:
    match = re.match(r"^(#{2,6})\s+(.*)$", line)
    if not match or len(match.group(1)) != 2:
        return None
    text = re.sub(r"^\d+(?:\.\d+)*\.?\s*", "", match.group(2)).strip().lower()
    return text


def drop_duplicate_h2(markdown: str) -> str:
    lines = markdown.splitlines()
    headings: list[tuple[int, str]] = []
    for index, line in enumerate(lines):
        key = heading_key(line)
        if key:
            headings.append((index, key))
    drop: set[int] = set()
    grouped: dict[str, list[int]] = {}
    for index, key in headings:
        grouped.setdefault(key, []).append(index)
    for indexes in grouped.values():
        if len(indexes) < 2:
            continue
        spans = []
        for position, start in enumerate(indexes):
            end = len(lines)
            for later, _key in headings:
                if later > start:
                    end = later
                    break
            spans.append((start, end, end - start))
        keep = max(range(len(spans)), key=lambda item: spans[item][2])
        for position, (start, end, _length) in enumerate(spans):
            if position == keep:
                continue
            for line_no in range(start, end):
                drop.add(line_no)
    kept = [line for index, line in enumerate(lines) if index not in drop]
    return "\n".join(kept).strip() + "\n"


def renumber_duplicate_h2_numbers(markdown: str) -> str:
    lines = markdown.splitlines()
    seen: dict[str, int] = {}
    next_number = 1
    for index, line in enumerate(lines):
        match = re.match(r"^##\s+(\d+)\.\s+(.*)$", line)
        if not match:
            continue
        number = match.group(1)
        title = match.group(2)
        if number in seen:
            line = f"## {next_number}. {title}"
            lines[index] = line
            number = str(next_number)
        seen[number] = index
        next_number = max(next_number, int(number) + 1)
    return "\n".join(lines)


def ensure_parent_heading(markdown: str) -> str:
    lines = markdown.splitlines()
    for index, line in enumerate(lines):
        if line.startswith("## "):
            return markdown
        if line.startswith("### "):
            lines.insert(index, "## 1. Background, context, and objectives")
            lines.insert(index + 1, "")
            return "\n".join(lines)
    return markdown


def revise_markdown(original: str, item: dict) -> str:
    body = ensure_parent_heading(drop_duplicate_h2(original.strip()))
    body = renumber_duplicate_h2_numbers(body)
    url = item["officialUrl"] or "Not recorded"
    prefix = "\n".join([
        "## Instrument identity",
        "",
        "| Field | Value |",
        "| --- | --- |",
        f"| Citation | {item['citation']} |",
        f"| Legal status | {legal_label(item['legalStatus'])} |",
        f"| Official URL | {url} |",
        "| Date checked | Not re-checked against the official journal in this draft. |",
        "| Page status | Verification pending |",
        "",
        "This draft copies the RST page into the IMA folder and then revises only the copy. The article table is carried forward from that RST page. It is not marked checked against the official journal. Duplicate sections were removed, a missing parent heading was added where the outline skipped a level, and the sections below were added.",
        "",
    ])
    suffix = "\n".join([
        "",
        "## Inter-region duties",
        "",
        item["interregion"],
        "",
        "Confirm extraterritorial scope, transfer tools, and local-entity duties in the official text before you apply this page outside its home jurisdiction.",
        "",
        "## Source log",
        "",
        f"Source page copied from RST content id {item['copyFromContentId']} on {TODAY}. The RST page was not edited. The export used Markdown, and Confluence reported that some macros did not convert. Article rows remain verification pending until they are read against {url}.",
        "",
    ])
    return prefix + body + suffix


def write_page(payload: dict) -> None:
    PAGES.mkdir(parents=True, exist_ok=True)
    ext = "md" if payload["format"] == "markdown" else "html"
    body_path = ROOT / "build" / "bodies" / f"{payload['key']}.{ext}"
    body_path.parent.mkdir(parents=True, exist_ok=True)
    body_path.write_text(payload["body"], encoding="utf-8")
    stored = dict(payload)
    stored["bodyFile"] = str(body_path)
    del stored["body"]
    target = PAGES / f"{payload['key']}.json"
    target.write_text(json.dumps(stored, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    raw_items = json.loads(DATA.read_text(encoding="utf-8"))
    items = [framework_record(raw) for raw in raw_items]
    ids = [item["id"] for item in items]
    if len(ids) != len(set(ids)):
        raise SystemExit("duplicate framework id")
    industry_ids = {key for key, _name in INDUSTRIES}
    region_ids = {key for key, _name, _folder in REGIONS}
    for item in items:
        if item["industryId"] not in industry_ids:
            raise SystemExit(f"unknown industry {item['industryId']} on {item['id']}")
        if item["regionId"] not in region_ids:
            raise SystemExit(f"unknown region {item['regionId']} on {item['id']}")

    manifest = {
        "version": 1,
        "draftFolderId": "5856100765",
        "allowedSpaceId": "1676806005",
        "generatedOn": TODAY,
        "industries": [{"id": key, "name": name} for key, name in INDUSTRIES],
        "regions": [{"id": key, "name": name, "folderTitle": folder} for key, name, folder in REGIONS],
        "frameworks": items,
    }
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    industry_names = dict(INDUSTRIES)
    region_names = {key: name for key, name, _folder in REGIONS}
    if PAGES.exists():
        for old in PAGES.glob("*.json"):
            old.unlink()

    for item in items:
        write_page({
            "key": item["id"],
            "title": item["name"][:240],
            "parentKey": item["regionId"],
            "format": "html",
            "phase": "create",
            "frameworkId": item["id"],
            "body": framework_html(item),
        })

    for key, name, _folder in REGIONS:
        region_items = [item for item in items if item["regionId"] == key]
        write_page({
            "key": f"catalog-{key}",
            "title": f"{name} regulatory catalog"[:240],
            "parentKey": key,
            "format": "html",
            "phase": "create",
            "frameworkId": "",
            "body": catalog_html({"id": key, "name": name}, region_items, industry_names),
        })

    write_page({
        "key": "index",
        "title": "Regulatory compliance blueprint index",
        "parentKey": "root",
        "format": "html",
        "phase": "create",
        "frameworkId": "",
        "body": index_html([{"id": key, "name": name} for key, name, _folder in REGIONS]),
    })
    write_page({
        "key": "industry",
        "title": "Industry coverage across regions",
        "parentKey": "root",
        "format": "html",
        "phase": "create",
        "frameworkId": "",
        "body": industry_html(items, industry_names, region_names),
    })
    write_page({
        "key": "interregion",
        "title": "Inter-region compliance obligations",
        "parentKey": "root",
        "format": "html",
        "phase": "create",
        "frameworkId": "",
        "body": interregion_html(),
    })
    write_page({
        "key": "run-log",
        "title": "Regulatory agent run log",
        "parentKey": "root",
        "format": "html",
        "phase": "create",
        "frameworkId": "",
        "body": "\n".join([
            h(1, "Regulatory agent run log"),
            p(f"Seed run on {TODAY}. Framework pages were created as drafts. A page marked verification pending does not contain an article mapping."),
            p("Later weekly runs append a dated entry here after they check official sources and update only pages in this folder."),
        ]),
    })

    if SOURCES.exists():
        sources = json.loads(SOURCES.read_text(encoding="utf-8"))
        by_id = {item["id"]: item for item in items}
        for source in sources:
            payload = json.loads(Path(source["file"]).read_text(encoding="utf-8"))
            original = payload["data"]["body"]["value"]
            title = payload["data"]["title"]
            item = by_id[source["frameworkId"]]
            write_page({
                "key": f"{source['frameworkId']}-copy",
                "title": title[:240],
                "parentKey": item["regionId"],
                "format": "markdown",
                "phase": "copy",
                "frameworkId": source["frameworkId"],
                "body": original,
            })
            write_page({
                "key": f"{source['frameworkId']}-revision",
                "title": title[:240],
                "parentKey": item["regionId"],
                "format": "markdown",
                "phase": "revision",
                "frameworkId": source["frameworkId"],
                "body": revise_markdown(original, item),
            })

    print(f"frameworks {len(items)}")
    print(f"pages {len(list(PAGES.glob('*.json')))}")


if __name__ == "__main__":
    main()

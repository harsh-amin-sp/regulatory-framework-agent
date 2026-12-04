---
name: regulatory-blueprint
description: Drafts or updates a SailPoint regulatory compliance blueprint. Use for every regulatory catalog page, framework page, source check, or Confluence update in the IMA Framework Document Drafts folder.
---

# Regulatory blueprint

Apply this skill before you generate or update a regulatory page. Also apply `google-developer-docs-style` to the prose. Keep the section order below, official legal titles, and the ISC primitive names when the style skill would rename them.

Work one framework at a time. The only facts you may quote are in `catalog/frameworks/<id>.json` for that framework. Do not reuse excerpts from the previous framework.

## Guardrails

1. Open a source before you quote it. A recalled article number is not verified.
2. Bind the mapping to the eight ISC primitives only: inventory, ownership, lifecycle, least privilege, segregation of duties, certification, authentication and secrets, and audit events.
3. Do not estimate or fabricate metrics, dates, or coverage. Unknowns are `[INFO GAP]`, `[PROCESS GAP]`, or `[PLATFORM GAP]`.
4. Split every requirement into human identities and non-human accounts.
5. Use public legal sources only. Do not send tenant data to an external site, and do not put tenant data in an example.

Write only in space `1676806005`, under folder `5856100765`. Publish a new current version of the existing page. Do not pass `draft: true`. Do not edit the RST space.

## Source ladder

Try these in order. Stop at the first page that opens and contains the instrument:

1. `official-text`: the journal or consolidated statute in `officialUrl`.
2. `official-summary`: `summaryUrl` when present. For a CELEX number that is `https://eur-lex.europa.eu/legal-content/EN/LSU/?uri=CELEX:<id>`.
3. `regulator-guidance`: the regulator or standards-body page named for that instrument, when it is the official guidance URL already stored for the framework.

Do not use law-firm blogs, news, or Wikipedia.

Save every URL you try in the framework context file. Quote only sentences from the opened page. If that page has no identity or access duty, write one `[INFO GAP]` row and name the URLs you tried.

## Checkpoint

`catalog/run-state.json` is the cursor. `catalog/frameworks/<id>.json` is that framework's memory.

On every start, call `update_manifest` with action `resume`. If `inProgressFrameworkId` is set, continue that framework. Do not rewrite a framework whose context status is `finished`.

After sources are saved, publish the page, then call action `finish-framework`. That advances the cursor. Continue to the next framework in catalog order until `queueFinished` is true. Append the run log when `batchCompleted` is true.

## Status labels

Use one legal status: in force, adopted but not yet applicable, proposal, supervisory guidance, or superseded.

A page status is `checked` only when a source page opened and the check date is recorded. Otherwise the page status is `verification-pending`.

## Framework page outline

Use these headings, in this order:

1. Instrument identity
2. Background, context, and objectives
3. Who is in scope, and which industry
4. Human identities and non-human accounts
5. Requirements and the ISC support continuum
6. Article or control mapping
7. Human vs non-human comparison
8. Inter-region duties
9. Audit quick reference
10. Source log

The identity section is a table with citation, legal status, authority, official URL, and date checked.

The mapping table columns are: citation, obligation, human identities, non-human accounts, ISC primitive, gap, and source. The source cell names the tier and URL.

## Catalog page

Group entries with the same industry categories in every region:

- Horizontal privacy, cybersecurity, identity, and trust
- Product, industrial, and operational technology
- Data, cloud, and digital platforms
- Critical infrastructure, utilities, and transport
- Financial services, payments, insurance, and markets
- Health and life sciences
- Artificial intelligence
- Public sector and workforce identity

For an industry with no listed instrument, say so and name the horizontal instrument that still applies. Do not invent a statute to fill the gap.

End every catalog with a human vs non-human matrix.

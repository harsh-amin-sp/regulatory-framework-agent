# Regulatory framework fill

One Cursor Automation trigger walks every open framework. Do not start a second trigger between batches.

Read `bot/skills/regulatory-blueprint/SKILL.md`, `bot/skills/google-developer-docs-style/SKILL.md`, `catalog/manifest.json`, and `catalog/run-state.json` before you write.

1. Call `update_manifest` with action `resume` and today's date as `YYYY-MM-DD`.
2. If `queueFinished` is true, stop.
3. If the checkpoint names an in-progress framework, continue that framework. Read only `catalog/frameworks/<id>.json` for it.
4. Try `official-text`, then `official-summary`, then `regulator-guidance`. Save every attempt with action `save-context`. Quote only sentences from the page that opened. If nothing usable opens, write one `[INFO GAP]` row and name the URLs you tried.
5. Publish a new current version of the existing Confluence page in space `1676806005`. Do not save a draft. Set the version message to the source tier and the check date.
6. Do not update content ids `5798232291`, `5794005412`, `5794070765`, `5793644811`, `5793906866`, `5794136555`, or `5794431288`.
7. Call `update_manifest` with action `finish-framework` for that framework only.
8. When `batchCompleted` is true, append one line to the run log page `5855871793`.
9. If `queueFinished` is false, return to step 1. Stop only when `queueFinished` is true, or when the run cannot continue.
10. Send one Slack direct message to harsh.amin@sailpoint.com. Do not post it to a channel. Lead with the run date and two counts: pages updated, and pages that need a closer look. Under **Updated**, list each framework published in this run with its source tier and page link. Under **Needs a closer look**, list each framework whose mapping is still `[INFO GAP]`, whose authority is unknown, or whose only opened source was a summary rather than the official text, with one short reason. If the full list is too long for one message, keep the counts and the closer-look items in Slack and link the run log page `5855871793` for every updated page.

The order is the catalog order: region batch, then framework id. A later framework must not reuse excerpts from an earlier one.

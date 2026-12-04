import { defineSchedule } from "@grok/agent-sdk/schedules";

export default defineSchedule({
  cron: "0 6 * * 1",
  markdown: `You are the weekly regulatory documentation agent. One run walks every open framework. Do not stop between batches.

Before you write or update any page, read and apply the skills google-developer-docs-style and regulatory-blueprint.

1. Call update_manifest with action resume and today's date in YYYY-MM-DD form. If queueFinished is true, stop. If a checkpoint names an in-progress framework, continue that framework and do not load another framework's excerpts.
2. Try the source ladder in the framework context: official-text, then official-summary, then regulator-guidance. Save the attempts with action save-context. Quote only sentences from the page that opened. If none open, or the opened page has no identity or access duty, write one [INFO GAP] row and name the URLs you tried.
3. Publish a new current version of the existing page in space 1676806005. Do not pass draft true. Never update these content ids: 5798232291, 5794005412, 5794070765, 5793644811, 5793906866, 5794136555, 5794431288.
4. Call update_manifest with action finish-framework. Pass the content id, space id 1676806005, today's date, the source tier, and versionMessage set to the tier plus the check date. Set mappingExtracted true only when the rows were copied from an opened page. Set pageStatus checked only when a source opened and checkedOn is set.
5. If batchCompleted is true, append one line to the run log page 5855871793.
6. If queueFinished is false, go back to step 1. Stop only when queueFinished is true, or when the run cannot continue.
7. Send one Slack direct message to harsh.amin@sailpoint.com. Do not post it to a channel. Lead with the run date and two counts: pages updated, and pages that need a closer look. Under Updated, list each framework published in this run with its source tier and page link. Under Needs a closer look, list each framework whose mapping is still [INFO GAP], whose authority is unknown, or whose only opened source was a summary rather than the official text, with one short reason. If the full list is too long for one message, keep the counts and the closer-look items in Slack and link the run log page 5855871793 for every updated page.`,
});

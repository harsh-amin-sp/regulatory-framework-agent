import assert from "node:assert/strict";
import { celexFrom, chooseResumeId, emptyRunState, summaryUrlFor } from "../bot/lib/checkpoint.ts";
import type { Manifest } from "../bot/lib/manifest.ts";

assert.equal(celexFrom("https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32016R0679"), "32016R0679");
assert.equal(celexFrom("https://eur-lex.europa.eu/eli/dir/2024/1640/oj/eng"), "32024L1640");
assert.equal(
  summaryUrlFor("https://eur-lex.europa.eu/eli/reg/2024/886/oj/eng"),
  "https://eur-lex.europa.eu/legal-content/EN/LSU/?uri=CELEX:32024R0886",
);

const manifest = {
  version: 1,
  draftFolderId: "5856100765",
  allowedSpaceId: "1676806005",
  generatedOn: "2026-12-04",
  industries: [],
  regions: [],
  frameworks: [
    {
      id: "eu-gdpr",
      regionId: "eu-eea",
      industryId: "horizontal",
      name: "GDPR",
      citation: "Regulation (EU) 2016/679",
      legalStatus: "in-force",
      kind: "statute",
      scope: "",
      summary: "",
      humanFocus: "",
      nonHumanFocus: "",
      interregion: "",
      officialUrl: "https://example.test/gdpr",
      identityChecked: false,
      checkedOn: "",
      pageStatus: "verification-pending" as const,
      confluenceContentId: "1",
      batch: 3,
      copyFromContentId: "",
      mappingExtracted: false,
      lastRunOn: "",
    },
    {
      id: "uk-dpa",
      regionId: "uk",
      industryId: "horizontal",
      name: "UK DPA",
      citation: "DPA 2018",
      legalStatus: "in-force",
      kind: "statute",
      scope: "",
      summary: "",
      humanFocus: "",
      nonHumanFocus: "",
      interregion: "",
      officialUrl: "https://example.test/dpa",
      identityChecked: false,
      checkedOn: "",
      pageStatus: "verification-pending" as const,
      confluenceContentId: "2",
      batch: 4,
      copyFromContentId: "",
      mappingExtracted: false,
      lastRunOn: "",
    },
  ],
} satisfies Manifest;

const resumed = chooseResumeId(
  { ...emptyRunState("2026-12-04"), status: "in-progress", inProgressFrameworkId: "uk-dpa" },
  manifest,
  "2026-12-04",
);
assert.equal(resumed, "uk-dpa");

const fresh = chooseResumeId(emptyRunState("2026-12-04"), manifest, "2026-12-04");
assert.equal(fresh, "eu-gdpr");

console.log("checkpoint checks passed");

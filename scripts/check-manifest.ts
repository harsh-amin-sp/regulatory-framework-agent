import assert from "node:assert/strict";
import { applyManifestAction } from "../bot/tools/update_manifest.ts";

const blocked = await applyManifestAction({
  action: "record",
  frameworkId: "eu-gdpr",
  confluenceContentId: "5793906866",
  confluenceSpaceId: "5338104285",
});
assert.equal(blocked.ok, false);
assert.match(blocked.error ?? "", /read-only/);

const wrongSpace = await applyManifestAction({
  action: "record",
  frameworkId: "eu-gdpr",
  confluenceContentId: "1",
  confluenceSpaceId: "999",
});
assert.equal(wrongSpace.ok, false);

const batch = await applyManifestAction({
  action: "next-batch",
  today: "2099-01-01",
  limit: 2,
});
assert.equal(batch.ok, true);
assert.equal(batch.frameworks?.length, 2);

console.log("manifest tool checks passed");

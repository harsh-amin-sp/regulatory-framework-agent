import assert from "node:assert/strict";
import { assessWrite } from "../bot/lib/guard.ts";

const blocked = assessWrite({
  confluenceContentId: "5793906866",
  confluenceSpaceId: "5338104285",
});
assert.equal(blocked.ok, false);

const wrongSpace = assessWrite({
  confluenceContentId: "1",
  confluenceSpaceId: "5338104285",
});
assert.equal(wrongSpace.ok, false);

const allowed = assessWrite({
  confluenceContentId: "999",
  confluenceSpaceId: "1676806005",
  parentContentId: "5856100765",
});
assert.equal(allowed.ok, true);

const omittedSpace = assessWrite({});
assert.equal(omittedSpace.ok, true);

console.log("guard checks passed");

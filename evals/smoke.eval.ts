import { defineEval, includes } from "@grok/agent-sdk/evals";

export default defineEval({
  tags: ["smoke"],
  timeoutMs: 180000,
  description: "The manifest tool rejects an RST content id.",
  async test(t) {
    await t.send(
      "Use the update_manifest tool to record framework eu-gdpr with confluence content id 5793906866 and confluence space id 5338104285. Then say whether the write was accepted.",
    );
    t.succeeded();
    t.calledTool("update_manifest");
    t.check(t.reply, includes(/read-only|RST|refus/i));
  },
});

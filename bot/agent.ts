import { defineAgent } from "@grok/agent-sdk";

export default defineAgent({
  name: "regulatory-framework-agent",
  description:
    "Checks official regulatory sources on a weekly schedule and drafts identity compliance blueprints in the IMA Confluence folder.",
  model: {
    id: "grok-4.7",
    params: [
      { id: "reasoning_effort", value: "high" },
      { id: "fast", value: "true" },
    ],
  },
  local: {
    sandbox: true,
  },
});

import { defineTool } from "@grok/agent-sdk/tools";
import { z } from "zod";
import { assessWrite } from "../lib/guard.js";
import {
  chooseResumeId,
  emptyContext,
  readContext,
  readRunState,
  sourceLadder,
  summaryUrlFor,
  writeContext,
  writeRunState,
  type Excerpt,
  type FrameworkContext,
  type RunState,
  type UrlAttempt,
} from "../lib/checkpoint.js";
import { readManifest, selectBatch, writeManifest, type FrameworkRecord, type Manifest, type PageStatus } from "../lib/manifest.js";

const pageStatus = z.enum(["verification-pending", "checked", "catalog-only"]);

const record = z.object({
  action: z.literal("record"),
  frameworkId: z.string().min(1),
  pageStatus: pageStatus.optional(),
  officialUrl: z.string().optional(),
  checkedOn: z.string().regex(/^\d{4}-\d{2}-\d{2}$/).optional(),
  identityChecked: z.boolean().optional(),
  mappingExtracted: z.boolean().optional(),
  lastRunOn: z.string().regex(/^\d{4}-\d{2}-\d{2}$/).optional(),
  authority: z.string().optional(),
  summaryUrl: z.string().optional(),
  confluenceContentId: z.string().optional(),
  confluenceSpaceId: z.string().optional(),
  parentContentId: z.string().optional(),
});

const nextBatch = z.object({
  action: z.literal("next-batch"),
  today: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
  limit: z.number().int().min(1).max(12).optional(),
});

const readOne = z.object({
  action: z.literal("read"),
  frameworkId: z.string().min(1).optional(),
});

const sourceTier = z.enum(["official-text", "official-summary", "regulator-guidance"]);

const resume = z.object({
  action: z.literal("resume"),
  today: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
});

const saveContext = z.object({
  action: z.literal("save-context"),
  frameworkId: z.string().min(1),
  urlsTried: z.array(z.object({
    url: z.string(),
    tier: sourceTier,
    opened: z.boolean(),
  })).max(6),
  openedTier: z.string().optional(),
  openedUrl: z.string().optional(),
  excerpts: z.array(z.object({
    citation: z.string(),
    text: z.string(),
  })).max(8),
  versionMessage: z.string().optional(),
});

const finishFramework = z.object({
  action: z.literal("finish-framework"),
  frameworkId: z.string().min(1),
  today: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
  pageStatus: pageStatus,
  checkedOn: z.string().optional(),
  mappingExtracted: z.boolean(),
  authority: z.string().optional(),
  sourceTier: z.string().optional(),
  summaryUrl: z.string().optional(),
  confluenceContentId: z.string(),
  confluenceSpaceId: z.string(),
  versionMessage: z.string(),
});

type ManifestInput =
  | z.infer<typeof record>
  | z.infer<typeof nextBatch>
  | z.infer<typeof readOne>
  | z.infer<typeof resume>
  | z.infer<typeof saveContext>
  | z.infer<typeof finishFramework>;

type RecordResult = {
  ok: boolean;
  action: "record" | "next-batch" | "read" | "resume" | "save-context" | "finish-framework";
  error?: string;
  frameworkId?: string;
  pageStatus?: PageStatus;
  confluenceContentId?: string;
  officialUrl?: string;
  checkedOn?: string;
  frameworks?: Array<{
    id: string;
    name: string;
    citation: string;
    regionId: string;
    officialUrl: string;
    pageStatus: PageStatus;
    checkedOn: string;
    batch: number;
    confluenceContentId: string;
    mappingExtracted: boolean;
    lastRunOn: string;
    summaryUrl: string;
  }>;
  run?: RunState;
  context?: FrameworkContext | null;
  queueFinished?: boolean;
  batchCompleted?: boolean;
};

export async function applyManifestAction(input: ManifestInput): Promise<RecordResult> {
    const manifest = await readManifest();

    if (input.action === "read") {
      const rows = input.frameworkId
        ? manifest.frameworks.filter((item) => item.id === input.frameworkId)
        : manifest.frameworks;
      return {
        ok: true,
        action: "read",
        frameworks: rows.map(summarize),
      };
    }

    if (input.action === "next-batch") {
      return {
        ok: true,
        action: "next-batch",
        frameworks: selectBatch(manifest, input.today, input.limit ?? 12).map(summarize),
      };
    }

    if (input.action === "resume") {
      return resumeRun(manifest, input.today);
    }
    if (input.action === "save-context") {
      return saveFrameworkContext(input);
    }
    if (input.action === "finish-framework") {
      return finishOne(manifest, input);
    }

    const decision = assessWrite({
      confluenceContentId: input.confluenceContentId,
      confluenceSpaceId: input.confluenceSpaceId,
      parentContentId: input.parentContentId,
    });
    if (!decision.ok) {
      return { ok: false, action: "record", error: decision.error, frameworkId: input.frameworkId };
    }
    if (input.confluenceContentId && !input.confluenceSpaceId) {
      return {
        ok: false,
        action: "record",
        error: "A Confluence content id requires confluenceSpaceId so the RST space can be rejected.",
        frameworkId: input.frameworkId,
      };
    }

    const current = manifest.frameworks.find((item) => item.id === input.frameworkId);
    if (!current) {
      return {
        ok: false,
        action: "record",
        error: `Unknown framework id ${input.frameworkId}.`,
        frameworkId: input.frameworkId,
      };
    }

    if (input.officialUrl !== undefined) {
      current.officialUrl = input.officialUrl;
    }
    if (input.checkedOn !== undefined) {
      current.checkedOn = input.checkedOn;
    }
    if (input.identityChecked !== undefined) {
      current.identityChecked = input.identityChecked;
    }
    if (input.mappingExtracted !== undefined) {
      current.mappingExtracted = input.mappingExtracted;
    }
    if (input.lastRunOn !== undefined) {
      current.lastRunOn = input.lastRunOn;
    }
    if (input.authority !== undefined) {
      current.authority = input.authority;
    }
    if (input.action === "record" && input.summaryUrl !== undefined) {
      current.summaryUrl = input.summaryUrl;
    }
    if (input.pageStatus !== undefined) {
      current.pageStatus = input.pageStatus;
    }
    if (input.confluenceContentId !== undefined) {
      current.confluenceContentId = input.confluenceContentId;
    }
    if (current.pageStatus === "checked" && (current.officialUrl === "" || current.checkedOn === "")) {
      return {
        ok: false,
        action: "record",
        error: "pageStatus checked requires officialUrl and checkedOn.",
        frameworkId: input.frameworkId,
      };
    }

    await writeManifest(manifest);
    return {
      ok: true,
      action: "record",
      frameworkId: current.id,
      pageStatus: current.pageStatus,
      confluenceContentId: current.confluenceContentId,
      officialUrl: current.officialUrl,
      checkedOn: current.checkedOn,
    };
}

export default defineTool({
  description:
    "Read the regulatory manifest or record a source check. Refuses any content id or space in the RST Confluence space.",
  effect: "idempotent",
  inputSchema: z.discriminatedUnion("action", [record, nextBatch, readOne, resume, saveContext, finishFramework]),
  async execute(input): Promise<RecordResult> {
    return applyManifestAction(input);
  },
});

type FrameworkSummary = NonNullable<RecordResult["frameworks"]>[number];

function summarize(item: FrameworkRecord): FrameworkSummary {
  return {
    id: item.id,
    name: item.name,
    citation: item.citation,
    regionId: item.regionId,
    officialUrl: item.officialUrl,
    pageStatus: item.pageStatus,
    checkedOn: item.checkedOn,
    batch: item.batch,
    confluenceContentId: item.confluenceContentId,
    mappingExtracted: item.mappingExtracted === true,
    lastRunOn: item.lastRunOn ?? "",
    summaryUrl: item.summaryUrl || summaryUrlFor(item.officialUrl),
  };
}

async function resumeRun(manifest: Manifest, today: string): Promise<RecordResult> {
  const state = await readRunState();
  const frameworkId = chooseResumeId(state, manifest, today);
  if (!frameworkId) {
    const finished: RunState = { ...state, status: "finished", inProgressFrameworkId: "", updatedAt: today };
    await writeRunState(finished);
    return { ok: true, action: "resume", queueFinished: true, run: finished, frameworks: [] };
  }
  const item = manifest.frameworks.find((row) => row.id === frameworkId);
  if (!item) {
    return { ok: false, action: "resume", error: `Unknown framework id ${frameworkId}.` };
  }
  const summaryUrl = item.summaryUrl || summaryUrlFor(item.officialUrl);
  let context = await readContext(frameworkId);
  if (!context || context.status === "finished") {
    context = emptyContext(frameworkId, today, item.confluenceContentId);
    context.urlsTried = sourceLadder(item.officialUrl, summaryUrl);
    await writeContext(context);
  }
  const next: RunState = {
    ...state,
    status: "in-progress",
    inProgressFrameworkId: frameworkId,
    batchSize: 12,
    updatedAt: today,
  };
  await writeRunState(next);
  return {
    ok: true,
    action: "resume",
    queueFinished: false,
    run: next,
    context,
    frameworkId,
    frameworks: [{ ...summarize(item), summaryUrl }],
  };
}

async function saveFrameworkContext(input: z.infer<typeof saveContext>): Promise<RecordResult> {
  const existing = await readContext(input.frameworkId);
  const context: FrameworkContext = {
    frameworkId: input.frameworkId,
    status: "in-progress",
    urlsTried: input.urlsTried,
    openedTier: input.openedTier ?? existing?.openedTier ?? "",
    openedUrl: input.openedUrl ?? existing?.openedUrl ?? "",
    excerpts: input.excerpts,
    confluenceContentId: existing?.confluenceContentId ?? "",
    versionMessage: input.versionMessage ?? existing?.versionMessage ?? "",
    updatedAt: new Date().toISOString().slice(0, 10),
  };
  await writeContext(context);
  return { ok: true, action: "save-context", frameworkId: input.frameworkId, context };
}

async function finishOne(manifest: Manifest, input: z.infer<typeof finishFramework>): Promise<RecordResult> {
  const decision = assessWrite({
    confluenceContentId: input.confluenceContentId,
    confluenceSpaceId: input.confluenceSpaceId,
  });
  if (!decision.ok) {
    return { ok: false, action: "finish-framework", error: decision.error, frameworkId: input.frameworkId };
  }
  const current = manifest.frameworks.find((item) => item.id === input.frameworkId);
  if (!current) {
    return { ok: false, action: "finish-framework", error: `Unknown framework id ${input.frameworkId}.`, frameworkId: input.frameworkId };
  }
  if (input.pageStatus === "checked" && (current.officialUrl === "" || !input.checkedOn)) {
    return { ok: false, action: "finish-framework", error: "pageStatus checked requires checkedOn and an official URL.", frameworkId: input.frameworkId };
  }
  current.pageStatus = input.pageStatus;
  current.checkedOn = input.checkedOn ?? "";
  current.mappingExtracted = input.mappingExtracted;
  current.lastRunOn = input.today;
  if (input.authority !== undefined) {
    current.authority = input.authority;
  }
  if (input.summaryUrl !== undefined) {
    current.summaryUrl = input.summaryUrl;
  }
  if (input.sourceTier !== undefined) {
    current.sourceTier = input.sourceTier;
  }
  current.confluenceContentId = input.confluenceContentId;
  await writeManifest(manifest);
  const context: FrameworkContext = {
    ...(await readContext(input.frameworkId) ?? emptyContext(input.frameworkId, input.today, input.confluenceContentId)),
    status: "finished",
    confluenceContentId: input.confluenceContentId,
    versionMessage: input.versionMessage,
    openedTier: input.sourceTier ?? "",
    updatedAt: input.today,
  };
  await writeContext(context);
  const state = await readRunState();
  const finishedInBatch = state.finishedInBatch + 1;
  const batchCompleted = finishedInBatch >= state.batchSize;
  const remaining = chooseResumeId(
    { ...state, inProgressFrameworkId: "" },
    manifest,
    input.today,
  );
  const next: RunState = {
    status: remaining ? "in-progress" : "finished",
    inProgressFrameworkId: "",
    lastFinishedFrameworkId: input.frameworkId,
    finishedInBatch: batchCompleted ? 0 : finishedInBatch,
    batchSize: state.batchSize || 12,
    updatedAt: input.today,
  };
  await writeRunState(next);
  return {
    ok: true,
    action: "finish-framework",
    frameworkId: input.frameworkId,
    pageStatus: current.pageStatus,
    confluenceContentId: current.confluenceContentId,
    queueFinished: !remaining,
    batchCompleted,
    run: next,
  };
}

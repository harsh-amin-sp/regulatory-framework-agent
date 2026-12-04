import { mkdir, readFile, rename, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { selectBatch, type Manifest } from "./manifest.js";

export type SourceTier = "official-text" | "official-summary" | "regulator-guidance";

export type UrlAttempt = {
  url: string;
  tier: SourceTier;
  opened: boolean;
};

export type Excerpt = {
  citation: string;
  text: string;
};

export type FrameworkContext = {
  frameworkId: string;
  status: "in-progress" | "finished";
  urlsTried: UrlAttempt[];
  openedTier: string;
  openedUrl: string;
  excerpts: Excerpt[];
  confluenceContentId: string;
  versionMessage: string;
  updatedAt: string;
};

export type RunState = {
  status: "idle" | "in-progress" | "finished";
  inProgressFrameworkId: string;
  lastFinishedFrameworkId: string;
  finishedInBatch: number;
  batchSize: number;
  updatedAt: string;
};

export const runStatePath = fileURLToPath(new URL("../../catalog/run-state.json", import.meta.url));

export const frameworksDir = fileURLToPath(new URL("../../catalog/frameworks/", import.meta.url));

export function emptyRunState(now: string): RunState {
  return {
    status: "idle",
    inProgressFrameworkId: "",
    lastFinishedFrameworkId: "",
    finishedInBatch: 0,
    batchSize: 12,
    updatedAt: now,
  };
}

export function contextPath(frameworkId: string): string {
  return `${frameworksDir}${frameworkId}.json`;
}

export function emptyContext(frameworkId: string, now: string, contentId: string): FrameworkContext {
  return {
    frameworkId,
    status: "in-progress",
    urlsTried: [],
    openedTier: "",
    openedUrl: "",
    excerpts: [],
    confluenceContentId: contentId,
    versionMessage: "",
    updatedAt: now,
  };
}

export function orderedOpenIds(manifest: Manifest, today: string): string[] {
  return selectBatch(manifest, today, manifest.frameworks.length).map((item) => item.id);
}

export function chooseResumeId(state: RunState, manifest: Manifest, today: string): string {
  const inProgress = state.inProgressFrameworkId;
  if (inProgress) {
    const current = manifest.frameworks.find((item) => item.id === inProgress);
    if (current && current.mappingExtracted !== true) {
      return inProgress;
    }
  }
  const open = orderedOpenIds(manifest, today);
  return open[0] ?? "";
}

export async function readRunState(): Promise<RunState> {
  try {
    const raw = await readFile(runStatePath, "utf8");
    return JSON.parse(raw) as RunState;
  } catch {
    return emptyRunState("");
  }
}

export async function writeRunState(state: RunState): Promise<void> {
  const next = `${runStatePath}.tmp`;
  await writeFile(next, `${JSON.stringify(state, null, 2)}\n`, "utf8");
  await rename(next, runStatePath);
}

export async function readContext(frameworkId: string): Promise<FrameworkContext | null> {
  try {
    const raw = await readFile(contextPath(frameworkId), "utf8");
    return JSON.parse(raw) as FrameworkContext;
  } catch {
    return null;
  }
}

export async function writeContext(context: FrameworkContext): Promise<void> {
  await mkdir(frameworksDir, { recursive: true });
  const path = contextPath(context.frameworkId);
  const next = `${path}.tmp`;
  await writeFile(next, `${JSON.stringify(context, null, 2)}\n`, "utf8");
  await rename(next, path);
}

export function summaryUrlFor(officialUrl: string): string {
  const celex = celexFrom(officialUrl);
  if (!celex) {
    return "";
  }
  return `https://eur-lex.europa.eu/legal-content/EN/LSU/?uri=CELEX:${celex}`;
}

export function celexFrom(officialUrl: string): string {
  const direct = officialUrl.match(/CELEX:([0-9]{5}[A-Z][0-9]{4})/);
  if (direct) {
    return direct[1];
  }
  const eli = officialUrl.match(/\/eli\/(reg|dir)\/(\d{4})\/(\d+)\//);
  if (!eli) {
    return "";
  }
  const letter = eli[1] === "reg" ? "R" : "L";
  return `3${eli[2]}${letter}${eli[3].padStart(4, "0")}`;
}

export function sourceLadder(officialUrl: string, summaryUrl: string): UrlAttempt[] {
  const ladder: UrlAttempt[] = [];
  if (officialUrl) {
    ladder.push({ url: officialUrl, tier: "official-text", opened: false });
  }
  if (summaryUrl && summaryUrl !== officialUrl) {
    ladder.push({ url: summaryUrl, tier: "official-summary", opened: false });
  }
  return ladder;
}

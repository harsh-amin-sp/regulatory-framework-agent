import { readFile, rename, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";

export type PageStatus = "verification-pending" | "checked" | "catalog-only";

export type FrameworkRecord = {
  id: string;
  regionId: string;
  industryId: string;
  name: string;
  citation: string;
  legalStatus: string;
  kind: string;
  scope: string;
  summary: string;
  humanFocus: string;
  nonHumanFocus: string;
  interregion: string;
  officialUrl: string;
  identityChecked: boolean;
  checkedOn: string;
  pageStatus: PageStatus;
  confluenceContentId: string;
  batch: number;
  copyFromContentId: string;
  /** True only after article rows are taken from an opened official text. */
  mappingExtracted?: boolean;
  /** YYYY-MM-DD of the last source attempt. Same-day attempts leave the open queue. */
  lastRunOn?: string;
  authority?: string;
  /** Publisher summary, used when the journal URL does not open. */
  summaryUrl?: string;
  sourceTier?: string;
};

export type Manifest = {
  version: number;
  draftFolderId: string;
  allowedSpaceId: string;
  generatedOn: string;
  industries: Array<{ id: string; name: string }>;
  regions: Array<{ id: string; name: string; folderTitle: string }>;
  frameworks: FrameworkRecord[];
};

export const manifestPath = fileURLToPath(
  new URL("../../catalog/manifest.json", import.meta.url),
);

export async function readManifest(): Promise<Manifest> {
  const raw = await readFile(manifestPath, "utf8");
  return JSON.parse(raw) as Manifest;
}

export async function writeManifest(manifest: Manifest): Promise<void> {
  const next = `${manifestPath}.tmp`;
  await writeFile(next, `${JSON.stringify(manifest, null, 2)}\n`, "utf8");
  await rename(next, manifestPath);
}

const STALE_DAYS = 28;

function ageDays(checkedOn: string, today: string): number | undefined {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(checkedOn) || !/^\d{4}-\d{2}-\d{2}$/.test(today)) {
    return undefined;
  }
  const start = Date.parse(`${checkedOn}T00:00:00Z`);
  const end = Date.parse(`${today}T00:00:00Z`);
  if (Number.isNaN(start) || Number.isNaN(end)) {
    return undefined;
  }
  return Math.floor((end - start) / 86_400_000);
}

export function selectBatch(manifest: Manifest, today: string, limit = 12): FrameworkRecord[] {
  const open = manifest.frameworks.filter((item) => {
    if (item.mappingExtracted === true) {
      const age = ageDays(item.checkedOn, today);
      return age === undefined || age >= STALE_DAYS;
    }
    if (item.lastRunOn === today) {
      return false;
    }
    return true;
  });
  open.sort((left, right) => left.batch - right.batch || left.id.localeCompare(right.id));
  return open.slice(0, limit);
}

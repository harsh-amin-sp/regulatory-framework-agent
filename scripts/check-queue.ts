import { readManifest, selectBatch } from "../bot/lib/manifest.ts";

const manifest = await readManifest();
const today = selectBatch(manifest, "2026-12-03", 12);
const later = selectBatch(manifest, "2099-01-01", 12);
if (today.length !== 0) {
  throw new Error(`expected an empty queue for 2026-12-03, got ${today.length}`);
}
if (later.length !== 12) {
  throw new Error(`expected the next week to retry unextracted frameworks, got ${later.length}`);
}
console.log("queue drained for 2026-12-03; next week still retries unextracted mappings");

export const FORBIDDEN_CONTENT_IDS = [
  "5798232291",
  "5794005412",
  "5794070765",
  "5793644811",
  "5793906866",
  "5794136555",
  "5794431288",
] as const;

export const FORBIDDEN_SPACE_IDS = ["5338104285"] as const;

export const ALLOWED_SPACE_ID = "1676806005";

export const DRAFT_FOLDER_ID = "5856100765";

const forbiddenContent = new Set<string>(FORBIDDEN_CONTENT_IDS);
const forbiddenSpaces = new Set<string>(FORBIDDEN_SPACE_IDS);

export type WriteTarget = {
  confluenceContentId?: string;
  confluenceSpaceId?: string;
  parentContentId?: string;
};

export type WriteDecision = { ok: true } | { ok: false; error: string };

function clean(value: string | undefined): string {
  return value?.trim() ?? "";
}

export function assessWrite(target: WriteTarget): WriteDecision {
  const contentId = clean(target.confluenceContentId);
  const spaceId = clean(target.confluenceSpaceId);
  const parentId = clean(target.parentContentId);

  if (contentId && forbiddenContent.has(contentId)) {
    return {
      ok: false,
      error: `Content ${contentId} is in the RST space and is read-only.`,
    };
  }
  if (parentId && forbiddenContent.has(parentId)) {
    return {
      ok: false,
      error: `Parent ${parentId} is in the RST space and is read-only.`,
    };
  }
  if (spaceId && forbiddenSpaces.has(spaceId)) {
    return {
      ok: false,
      error: `Space ${spaceId} is the RST space. Drafts are allowed only in space ${ALLOWED_SPACE_ID}.`,
    };
  }
  if (spaceId && spaceId !== ALLOWED_SPACE_ID) {
    return {
      ok: false,
      error: `Space ${spaceId} is not the IMA draft space ${ALLOWED_SPACE_ID}.`,
    };
  }
  return { ok: true };
}

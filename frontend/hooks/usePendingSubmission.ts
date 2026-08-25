"use client";

const STORAGE_KEY = "pending_submission";

export type PendingSubmission = {
  sourceType: "url";
  sourceUrl: string;
};

/** Preserves what the user typed on the landing page through signup/login, so
 * they land back on /new with their URL already filled in instead of having
 * to re-enter it. Upload-based submissions aren't preserved this way since the
 * file itself can't survive a redirect — only the URL tab uses this. */
export function savePendingSubmission(data: PendingSubmission) {
  if (typeof window !== "undefined") {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
  }
}

export function readPendingSubmission(): PendingSubmission | null {
  if (typeof window === "undefined") return null;
  const raw = window.localStorage.getItem(STORAGE_KEY);
  if (!raw) return null;
  try {
    return JSON.parse(raw) as PendingSubmission;
  } catch {
    return null;
  }
}

export function clearPendingSubmission() {
  if (typeof window !== "undefined") {
    window.localStorage.removeItem(STORAGE_KEY);
  }
}

// Decides who may upload what. The only place that hands out upload permission.
import { createHash } from "node:crypto";
import { userIdFromCookieHeader } from "./session.js";

export class UploadDenied extends Error {}

export const MAX_UPLOAD_BYTES = 25 * 1024 * 1024; // the same 25 MB the Flask form allows
const BATCH = "[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}";
const FILE = "[A-Za-z0-9._-]+\\.(?:pdf|png|jpe?g)";

/**
 * @param {{cookieHeader: string | undefined, secret: string, pathname: string, nowSeconds?: number}} input
 * @throws {UploadDenied} unless the caller is signed in and the path is inside their own temporary folder
 */
export function authorizeUpload(input) {
  const userId = userIdFromCookieHeader(input.cookieHeader, input.secret, input.nowSeconds);
  if (userId === null) throw new UploadDenied("Not signed in");
  // Each browser upload goes to tmp/u<user id>/<batch id>/<file>; Flask moves it and deletes it afterwards
  const allowed = new RegExp(`^tmp/u${userId}/${BATCH}/${FILE}$`, "i");
  if (!allowed.test(input.pathname) || input.pathname.includes("..")) throw new UploadDenied("That path is not allowed");
  return {
    allowedContentTypes: ["application/pdf", "image/png", "image/jpeg"],
    maximumSizeInBytes: MAX_UPLOAD_BYTES,
    addRandomSuffix: false,
    allowOverwrite: false,
    ttlDays: 1, // a safety net: leftovers expire by themselves if Flask never gets to delete them
  };
}

const PHONE_FILE = "[A-Za-z0-9._-]+\\.(?:png|jpe?g)";

/**
 * A phone has no login: its one-time pairing token (from the QR code) is the credential. It may upload photos only
 * while the pairing is still waiting and unexpired, and only into a folder named from a hash of that token.
 * @param {{token: string | null, pathname: string, lookup: (tokenHash: string) => Promise<{status: string, expires_at: number} | null>, nowSeconds?: number}} input
 * @throws {UploadDenied}
 */
export async function authorizePhoneUpload(input) {
  if (!input.token) throw new UploadDenied("No pairing token");
  const tokenHash = createHash("sha256").update(input.token).digest("hex");
  const allowed = new RegExp(`^tmp/m/${tokenHash.slice(0, 16)}/${BATCH}/${PHONE_FILE}$`, "i");
  if (!allowed.test(input.pathname) || input.pathname.includes("..")) throw new UploadDenied("That path is not allowed");
  const now = input.nowSeconds ?? Math.floor(Date.now() / 1000);
  const row = await input.lookup(tokenHash);
  if (!row || row.status !== "waiting" || !(row.expires_at > now)) throw new UploadDenied("This link has expired");
  return {
    allowedContentTypes: ["image/png", "image/jpeg"],
    maximumSizeInBytes: MAX_UPLOAD_BYTES,
    addRandomSuffix: false,
    allowOverwrite: false,
    ttlDays: 1,
  };
}

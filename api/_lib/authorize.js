// Decides who may upload what. The only place that hands out upload permission.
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

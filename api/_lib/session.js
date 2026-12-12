// Reads the user id out of Flask's signed session cookie, so this function can tell who is uploading
// without a database call. It mirrors Flask's default session format (itsdangerous, salt "cookie-session",
// HMAC-SHA1 key derivation) and only ever reads: Flask is the only thing that creates sessions.
import { createHmac, timingSafeEqual } from "node:crypto";
import { inflateSync } from "node:zlib";

const SALT = "cookie-session";
export const MAX_AGE_SECONDS = 24 * 60 * 60; // PERMANENT_SESSION_LIFETIME in app.py

function fromBase64Url(text) {
  return Buffer.from(text.replace(/-/g, "+").replace(/_/g, "/"), "base64");
}

function cookieValue(header, name) {
  for (const part of (header ?? "").split(";")) {
    const index = part.indexOf("=");
    if (index > 0 && part.slice(0, index).trim() === name) return part.slice(index + 1).trim();
  }
  return null;
}

/**
 * @param {string | undefined} header the request's Cookie header
 * @param {string} secret Flask's SECRET_KEY
 * @param {number} [nowSeconds]
 * @returns {number | null} the signed-in user's id, or null for anything that is not a valid, fresh session
 */
export function userIdFromCookieHeader(header, secret, nowSeconds = Math.floor(Date.now() / 1000)) {
  try {
    const value = cookieValue(header, "session");
    if (!value || !secret) return null;
    const pieces = value.split(".");
    // payload.timestamp.signature; a compressed payload has a leading dot, so it splits into four
    const compressed = value.startsWith(".");
    const [payload, timestamp, signature] = compressed ? pieces.slice(1) : pieces;
    if (!payload || !timestamp || !signature || pieces.length !== (compressed ? 4 : 3)) return null;

    const key = createHmac("sha1", secret).update(SALT).digest();
    const signed = `${compressed ? "." : ""}${payload}.${timestamp}`;
    const expected = createHmac("sha1", key).update(signed).digest();
    const given = fromBase64Url(signature);
    if (given.length !== expected.length || !timingSafeEqual(given, expected)) return null;

    const issuedAt = fromBase64Url(timestamp).reduce((total, byte) => total * 256 + byte, 0);
    if (nowSeconds - issuedAt > MAX_AGE_SECONDS) return null;

    let json = fromBase64Url(payload);
    if (compressed) json = inflateSync(json);
    const userId = JSON.parse(json.toString("utf8")).user_id;
    return Number.isInteger(userId) && userId > 0 ? userId : null;
  } catch {
    return null;
  }
}

// Run by tests/test_blob_token.py, which signs real Flask cookies and passes them in FIXTURES (a JSON file path).
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { userIdFromCookieHeader } from "./session.js";

const f = JSON.parse(readFileSync(process.env.FIXTURES!, "utf8"));
const now = f.now;

test("accepts a cookie Flask signed and returns its user id", () => {
  assert.equal(userIdFromCookieHeader(`session=${f.valid}`, f.secret, now), 7);
});

test("finds the session cookie among other cookies", () => {
  assert.equal(userIdFromCookieHeader(`a=1; session=${f.valid}; b=2`, f.secret, now), 7);
});

test("accepts a compressed cookie", () => {
  assert.equal(userIdFromCookieHeader(`session=${f.compressed}`, f.secret, now), 7);
});

test("rejects a tampered cookie", () => {
  assert.equal(userIdFromCookieHeader(`session=${f.tampered}`, f.secret, now), null);
});

test("rejects a cookie signed with another key", () => {
  assert.equal(userIdFromCookieHeader(`session=${f.valid}`, "some-other-secret", now), null);
});

test("rejects a cookie older than a day", () => {
  assert.equal(userIdFromCookieHeader(`session=${f.old}`, f.secret, now), null);
});

test("rejects a logged-out session (no user_id)", () => {
  assert.equal(userIdFromCookieHeader(`session=${f.anonymous}`, f.secret, now), null);
});

test("rejects missing, empty and garbage input", () => {
  assert.equal(userIdFromCookieHeader(undefined, f.secret, now), null);
  assert.equal(userIdFromCookieHeader("", f.secret, now), null);
  assert.equal(userIdFromCookieHeader("session=garbage", f.secret, now), null);
  assert.equal(userIdFromCookieHeader(`session=${f.valid}`, "", now), null);
});

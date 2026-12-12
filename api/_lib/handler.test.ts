import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { POST } from "../blob-token.ts";

const f = JSON.parse(readFileSync(process.env.FIXTURES!, "utf8"));
process.env.SECRET_KEY = f.secret;
process.env.BLOB_READ_WRITE_TOKEN = "vercel_blob_rw_teststore_notarealsecret"; // the SDK wants one present; no request is made
const batch = "3f2b8c1e-5d4a-4b7e-9c0d-1a2b3c4d5e6f";

const tokenRequest = (pathname: string, cookie?: string) =>
  new Request("https://example.test/api/blob-token", {
    method: "POST",
    headers: { "content-type": "application/json", ...(cookie ? { cookie } : {}) },
    body: JSON.stringify({ type: "blob.generate-client-token", payload: { pathname, multipart: false, clientPayload: null } }),
  });

test("no session cookie gets a 403 and no token", async () => {
  const response = await POST(tokenRequest(`tmp/u7/${batch}/a.pdf`));
  assert.equal(response.status, 403);
  assert.deepEqual(await response.json(), { error: "Not allowed" });
});

test("a tampered cookie gets a 403", async () => {
  const response = await POST(tokenRequest(`tmp/u7/${batch}/a.pdf`, `session=${f.tampered}`));
  assert.equal(response.status, 403);
});

test("a valid cookie asking for another user's folder gets a 403", async () => {
  const response = await POST(tokenRequest(`tmp/u8/${batch}/a.pdf`, `session=${f.valid}`));
  assert.equal(response.status, 403);
});

test("a body that is not JSON gets a 400, not a crash", async () => {
  const request = new Request("https://example.test/api/blob-token", { method: "POST", body: "nope" });
  assert.equal((await POST(request)).status, 400);
});

test("a valid cookie and an allowed path gets a client token limited to that path", async () => {
  const response = await POST(tokenRequest(`tmp/u7/${batch}/a.pdf`, `session=${f.valid}`));
  assert.equal(response.status, 200);
  const body = await response.json();
  assert.equal(body.type, "blob.generate-client-token");
  assert.equal(typeof body.clientToken, "string");
  const { getPayloadFromClientToken } = await import("@vercel/blob/client");
  const payload = getPayloadFromClientToken(body.clientToken);
  assert.equal(payload.pathname, `tmp/u7/${batch}/a.pdf`);
  assert.equal(payload.maximumSizeInBytes, 25 * 1024 * 1024);
});

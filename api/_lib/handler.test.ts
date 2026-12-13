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

// ---- phone tokens through the handler (the pairing lookup is replaced by a fake) ----
import { createHash } from "node:crypto";
import { createHandler } from "../blob-token.ts";

const phoneToken = "a-one-time-pairing-token-from-the-qr-code";
const folder = createHash("sha256").update(phoneToken).digest("hex").slice(0, 16);
const phoneRequest = (pathname: string, token: string | null) =>
  new Request("https://example.test/api/blob-token", {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ type: "blob.generate-client-token", payload: { pathname, multipart: false, clientPayload: token } }),
  });
const inFiveMinutes = async () => ({ status: "waiting", expires_at: Math.floor(Date.now() / 1000) + 300 });

test("a phone with a waiting pairing gets a token, with no cookie at all", async () => {
  const response = await createHandler(inFiveMinutes)(phoneRequest(`tmp/m/${folder}/${batch}/photo_001.jpg`, phoneToken));
  assert.equal(response.status, 200);
  assert.equal((await response.json()).type, "blob.generate-client-token");
});

test("an expired or spent pairing gets a 403", async () => {
  for (const row of [null, { status: "claimed", expires_at: 9e9 }, { status: "waiting", expires_at: 1 }]) {
    const response = await createHandler(async () => row)(phoneRequest(`tmp/m/${folder}/${batch}/photo_001.jpg`, phoneToken));
    assert.equal(response.status, 403);
  }
});

test("a phone token cannot be used to write outside its own folder, or to upload a PDF", async () => {
  for (const p of [`tmp/m/${"1".repeat(16)}/${batch}/a.jpg`, `tmp/u7/${batch}/a.jpg`, `tmp/m/${folder}/${batch}/a.pdf`]) {
    const response = await createHandler(inFiveMinutes)(phoneRequest(p, phoneToken));
    assert.equal(response.status, 403, p);
  }
});

test("a database failure during the lookup is a 400, not a token", async () => {
  const broken = async () => { throw new Error("database down"); };
  const response = await createHandler(broken)(phoneRequest(`tmp/m/${folder}/${batch}/photo_001.jpg`, phoneToken));
  assert.equal(response.status, 400);
});

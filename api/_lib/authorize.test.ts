import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { authorizeUpload, UploadDenied } from "./authorize.js";

const f = JSON.parse(readFileSync(process.env.FIXTURES!, "utf8"));
const cookie = `session=${f.valid}`; // user 7
const batch = "3f2b8c1e-5d4a-4b7e-9c0d-1a2b3c4d5e6f";
const ok = `tmp/u7/${batch}/letter.pdf`;
const askWith = (header: string | undefined, pathname: string) =>
  authorizeUpload({ cookieHeader: header, secret: f.secret, pathname, nowSeconds: f.now });
const ask = (pathname: string) => askWith(cookie, pathname);

test("a signed-in user gets limits for their own temporary folder", () => {
  const options = ask(ok);
  assert.deepEqual(options.allowedContentTypes, ["application/pdf", "image/png", "image/jpeg"]);
  assert.equal(options.maximumSizeInBytes, 25 * 1024 * 1024);
  assert.equal(options.allowOverwrite, false);
  assert.equal(options.addRandomSuffix, false);
  assert.equal(options.ttlDays, 1);
});

test("images are allowed too", () => {
  ask(`tmp/u7/${batch}/page_1.PNG`);
  ask(`tmp/u7/${batch}/photo.jpeg`);
});

test("no cookie, bad cookie and tampered cookie are denied", () => {
  for (const header of [undefined, "", "session=garbage", `session=${f.tampered}`, `session=${f.anonymous}`]) {
    assert.throws(() => askWith(header, ok), UploadDenied);
  }
});

test("another user's folder is denied", () => {
  assert.throws(() => ask(`tmp/u8/${batch}/letter.pdf`), UploadDenied);
});

test("paths outside the temporary prefix are denied", () => {
  for (const p of ["scans/abc/page_1.pdf", `tmp/u7/letter.pdf`, `tmp/u7/${batch}/../x.pdf`, `/tmp/u7/${batch}/a.pdf`,
                   `tmp/u7/${batch}/sub/a.pdf`, `tmp/u07/${batch}/a.pdf`, "", `tmp/u7/not-a-batch/a.pdf`]) {
    assert.throws(() => ask(p), UploadDenied, p);
  }
});

test("other file types are denied", () => {
  for (const name of ["a.exe", "a.html", "a.svg", "a", "a.pdf.html"]) {
    assert.throws(() => ask(`tmp/u7/${batch}/${name}`), UploadDenied, name);
  }
});

// ---- phone uploads: the pairing token is the credential ----
import { createHash } from "node:crypto";
import { authorizePhoneUpload } from "./authorize.js";

const phoneToken = "a-one-time-pairing-token-from-the-qr-code";
const folder = createHash("sha256").update(phoneToken).digest("hex").slice(0, 16);
const waiting = async () => ({ status: "waiting", expires_at: f.now + 300 });
const phone = (pathname: string, lookup: any = waiting, token: string | null = phoneToken) =>
  authorizePhoneUpload({ token, pathname, lookup, nowSeconds: f.now });

test("a phone with a waiting pairing gets image-only limits for its own folder", async () => {
  const options = await phone(`tmp/m/${folder}/${batch}/photo_001.jpg`);
  assert.deepEqual(options.allowedContentTypes, ["image/png", "image/jpeg"]);
  assert.equal(options.maximumSizeInBytes, 25 * 1024 * 1024);
  assert.equal(options.allowOverwrite, false);
  assert.equal(options.ttlDays, 1);
});

test("the lookup is by the token's hash, never the raw token", async () => {
  let asked = "";
  await phone(`tmp/m/${folder}/${batch}/photo_001.jpg`, async (hash: string) => { asked = hash; return { status: "waiting", expires_at: f.now + 5 }; });
  assert.equal(asked, createHash("sha256").update(phoneToken).digest("hex"));
});

test("unknown, claimed, done and expired pairings are denied", async () => {
  const path = `tmp/m/${folder}/${batch}/photo_001.jpg`;
  for (const row of [null, { status: "claimed", expires_at: f.now + 300 }, { status: "done", expires_at: f.now + 300 },
                     { status: "waiting", expires_at: f.now - 1 }, { status: "waiting", expires_at: f.now }]) {
    await assert.rejects(phone(path, async () => row), UploadDenied, JSON.stringify(row));
  }
});

test("a missing token is denied without asking the database", async () => {
  let asked = false;
  await assert.rejects(phone(`tmp/m/${folder}/${batch}/a.jpg`, async () => { asked = true; return null; }, null), UploadDenied);
  await assert.rejects(phone(`tmp/m/${folder}/${batch}/a.jpg`, async () => { asked = true; return null; }, ""), UploadDenied);
  assert.equal(asked, false);
});

test("a phone can only write inside the folder made from its own token", async () => {
  for (const p of [`tmp/m/${"0".repeat(16)}/${batch}/a.jpg`, `tmp/u7/${batch}/a.jpg`, `scans/${batch}/a.jpg`,
                   `tmp/m/${folder}/${batch}/../a.jpg`, `tmp/m/${folder}/a.jpg`, `tmp/m/${folder}/${batch}/sub/a.jpg`]) {
    await assert.rejects(phone(p), UploadDenied, p);
  }
});

test("phones cannot upload PDFs or other types", async () => {
  for (const name of ["a.pdf", "a.exe", "a.html", "a.svg", "a"]) {
    await assert.rejects(phone(`tmp/m/${folder}/${batch}/${name}`), UploadDenied, name);
  }
});

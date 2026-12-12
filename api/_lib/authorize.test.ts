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

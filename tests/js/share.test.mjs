import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

// Loaded like the other browser scripts: a fake `module`, because a parent package.json may say "type": "module".
const sandbox = { module: { exports: {} } };
vm.runInNewContext(readFileSync(new URL("../../static/share.js", import.meta.url), "utf8"), sandbox);
const { copyLink, canShare, shareLink } = sandbox.module.exports;

function field(value) {
  return { value, selected: 0, select() { this.selected += 1; } };
}

test("copyLink copies through the clipboard and says copied", async () => {
  const written = [];
  const nav = { clipboard: { writeText: async (text) => { written.push(text); } } };
  const f = field("https://x/s/abc");
  assert.equal(await copyLink(f, nav), "copied");
  assert.deepEqual(written, ["https://x/s/abc"]);
});

test("copyLink falls back to selecting the field when the clipboard call fails", async () => {
  const nav = { clipboard: { writeText: async () => { throw new Error("denied"); } } };
  const f = field("https://x/s/abc");
  assert.equal(await copyLink(f, nav), "failed");
  assert.equal(f.selected, 1);
});

test("copyLink falls back to selecting the field when there is no clipboard at all", async () => {
  const f = field("https://x/s/abc");
  assert.equal(await copyLink(f, {}), "failed");
  assert.equal(f.selected, 1);
});

test("the Share button is only offered where the device can share", () => {
  assert.equal(canShare({ share: () => {} }), true);
  assert.equal(canShare({}), false);
  assert.equal(canShare(undefined), false);
});

test("shareLink hands the title and link to the share sheet", async () => {
  const calls = [];
  const nav = { share: async (data) => { calls.push(data); } };
  assert.equal(await shareLink("A letter shared with you", "https://x/s/abc", nav), "shared");
  assert.equal(JSON.stringify(calls), JSON.stringify([{ title: "A letter shared with you", url: "https://x/s/abc" }]));   // copied across: objects made in the vm have another prototype
});

test("closing the share sheet is not an error, and a real failure is reported", async () => {
  const cancel = { share: async () => { const e = new Error("closed"); e.name = "AbortError"; throw e; } };
  assert.equal(await shareLink("t", "u", cancel), "cancelled");
  const broken = { share: async () => { throw new Error("nope"); } };
  assert.equal(await shareLink("t", "u", broken), "failed");
});

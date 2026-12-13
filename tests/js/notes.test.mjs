import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

// Loaded like the other browser scripts: a fake `module`, because a parent package.json may say "type": "module".
const sandbox = { module: { exports: {} } };
vm.runInNewContext(readFileSync(new URL("../../static/notes.js", import.meta.url), "utf8"), sandbox);
const { focusTarget } = sandbox.module.exports;

test("arriving at #notes focuses the notes heading", () => {
  assert.equal(focusTarget("#notes"), "notes-heading");
});

test("any other address leaves focus alone", () => {
  assert.equal(focusTarget(""), null);
  assert.equal(focusTarget("#page-label-3"), null);
  assert.equal(focusTarget("#notes-extra"), null);
  assert.equal(focusTarget(undefined), null);
});

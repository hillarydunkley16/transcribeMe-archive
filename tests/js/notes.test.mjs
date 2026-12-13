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

// ---------- T4: name memory, the counter and the keys ----------

const { STORAGE_KEY, loadName, saveName, clearName, charCount, counterText, nameKeyAction, canRemember } = sandbox.module.exports;

function fakeStorage(initial = {}) {
  const data = { ...initial };
  return {
    data,
    getItem: (key) => (key in data ? data[key] : null),
    setItem: (key, value) => { data[key] = String(value); },
    removeItem: (key) => { delete data[key]; }
  };
}

const throwing = {
  getItem() { throw new Error("blocked"); },
  setItem() { throw new Error("blocked"); },
  removeItem() { throw new Error("blocked"); }
};

test("the name is kept under one key", () => {
  assert.equal(typeof STORAGE_KEY, "string");
  const storage = fakeStorage();
  assert.equal(saveName(storage, "Aunt Martha"), true);
  assert.deepEqual(Object.keys(storage.data), [STORAGE_KEY]);
});

test("a saved name comes back trimmed, and no name gives an empty string", () => {
  assert.equal(loadName(fakeStorage()), "");
  assert.equal(loadName(fakeStorage({ [STORAGE_KEY]: "  Aunt Martha  " })), "Aunt Martha");
  assert.equal(loadName(fakeStorage({ [STORAGE_KEY]: "   " })), "");
});

test("saving a blank name saves nothing and removes any old one", () => {
  const storage = fakeStorage({ [STORAGE_KEY]: "Old Name" });
  assert.equal(saveName(storage, "   "), false);
  assert.equal(loadName(storage), "");
});

test("Not you? clears the remembered name", () => {
  const storage = fakeStorage({ [STORAGE_KEY]: "Aunt Martha" });
  assert.equal(clearName(storage), true);
  assert.equal(loadName(storage), "");
});

test("storage that throws (private mode, blocked) falls back to no remembered name and never throws", () => {
  assert.equal(loadName(throwing), "");
  assert.equal(saveName(throwing, "Aunt Martha"), false);
  assert.equal(clearName(throwing), false);
  assert.equal(loadName(undefined), "");
  assert.equal(saveName(null, "Aunt Martha"), false);
});

test("a stored value that is not a string is ignored", () => {
  assert.equal(loadName({ getItem: () => ({ evil: true }) }), "");
});

test("characters are counted as the server counts them: trimmed, plain line breaks, emoji as one", () => {
  assert.equal(charCount("  hello  "), 5);
  assert.equal(charCount("a\r\nb"), 3);
  assert.equal(charCount("😀😀"), 2);
  assert.equal(charCount("é".repeat(10)), 10);
  assert.equal(charCount(""), 0);
  assert.equal(charCount(undefined), 0);
});

test("the counter stays quiet until 900 and then reads n of 1,000", () => {
  assert.equal(counterText(0), "");
  assert.equal(counterText(899), "");
  assert.equal(counterText(900), "900 of 1,000");
  assert.equal(counterText(1000), "1,000 of 1,000");
});

test("over the limit the counter gives the same sentence the server gives", () => {
  assert.equal(counterText(1001), "This note is 1,001 characters. The limit is 1,000, so 1 need to go.");
  assert.equal(counterText(1500), "This note is 1,500 characters. The limit is 1,000, so 500 need to go.");
});

test("Enter in the name field moves to the note box and never submits; other keys do nothing", () => {
  assert.equal(nameKeyAction("Enter"), "focus-note");
  assert.equal(nameKeyAction("a"), null);
  assert.equal(nameKeyAction("Tab"), null);
});

test("the page only promises to remember the name when storage really works", () => {
  assert.equal(canRemember(fakeStorage()), true);
  assert.equal(canRemember(throwing), false);
  assert.equal(canRemember(null), false);
  const full = { getItem: () => null, setItem() { throw new Error("quota"); }, removeItem() {} };
  assert.equal(canRemember(full), false);
});

test("checking whether storage works leaves nothing behind", () => {
  const storage = fakeStorage();
  canRemember(storage);
  assert.deepEqual(storage.data, {});
});

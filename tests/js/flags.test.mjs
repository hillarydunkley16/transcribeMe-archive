import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

// Same loading trick as confirm.test.mjs: a fake `module`, because a parent package.json may say "type": "module".
const sandbox = { module: { exports: {} } };
vm.runInNewContext(readFileSync(new URL("../../static/flags.js", import.meta.url), "utf8"), sandbox);
const { findFlags: rawFind, countFlags, markChecked, nextFlag, listModel, countText, checkedMessage } = sandbox.module.exports;
// Arrays made inside the vm have another Array prototype, which strict deepEqual rejects; copy them across.
const findFlags = (text) => Array.from(rawFind(text));

const cases = JSON.parse(readFileSync(new URL("../fixtures/flag_cases.json", import.meta.url), "utf8"));

for (const c of cases) {
  test(`shared case: ${c.name}`, () => {
    const found = findFlags(c.text).map((f) => ({ text: f.text, word: f.word, kind: f.kind }));
    assert.deepEqual(found, c.flags);
    assert.equal(countFlags(c.text), c.flags.length);
  });
}

test("findFlags reports where each flag sits", () => {
  const text = "Dear [Martha?], the [illegible] farm";
  const spans = findFlags(text).map((f) => text.slice(f.start, f.end));
  assert.deepEqual(spans, ["[Martha?]", "[illegible]"]);
});

test("markChecked removes only that marker and keeps the word and everything else", () => {
  const text = "Dear [Martha?], [Bo?] and [illegible]!";
  const flags = findFlags(text);
  assert.equal(markChecked(text, flags[0]), "Dear Martha, [Bo?] and [illegible]!");
  assert.equal(markChecked(text, flags[1]), "Dear [Martha?], Bo and [illegible]!");
});

test("markChecked keeps a multi-word guess and its line breaks", () => {
  const text = "a\n[dear Martha?]\nb";
  assert.equal(markChecked(text, findFlags(text)[0]), "a\ndear Martha\nb");
});

test("markChecked refuses an [illegible] flag", () => {
  const text = "The [illegible] farm";
  assert.equal(markChecked(text, findFlags(text)[0]), null);
});

test("markChecked refuses a flag whose place no longer holds that marker", () => {
  const flag = findFlags("Dear [Martha?]")[0];
  assert.equal(markChecked("Dear Martha, typed over", flag), null);
});

test("nextFlag moves on within a page, then across pages, then wraps to the first", () => {
  const pages = ["a [x?] b [y?]", "no flags here", "[z?]"];
  let at = nextFlag(pages, null);
  assert.deepEqual([at.page, at.flag.word], [0, "x"]);
  at = nextFlag(pages, { page: at.page, start: at.flag.start });
  assert.deepEqual([at.page, at.flag.word], [0, "y"]);
  at = nextFlag(pages, { page: at.page, start: at.flag.start });
  assert.deepEqual([at.page, at.flag.word], [2, "z"]);
  at = nextFlag(pages, { page: at.page, start: at.flag.start });
  assert.deepEqual([at.page, at.flag.word], [0, "x"]);
});

test("nextFlag from a cursor in the middle of text finds the next marker after it", () => {
  const pages = ["[a?] mid [b?]"];
  assert.equal(nextFlag(pages, { page: 0, start: 6 }).flag.word, "b");
});

test("nextFlag with one flag returns it again, and with none returns null", () => {
  assert.equal(nextFlag(["[a?]"], { page: 0, start: 0 }).flag.word, "a");
  assert.equal(nextFlag(["nothing", ""], null), null);
  assert.equal(nextFlag([], null), null);
  assert.equal(nextFlag([null, undefined], null), null);
});

test("listModel returns the first 10 flags and the total, with Show all only above 10", () => {
  const twelve = [Array.from({ length: 7 }, (_, i) => `[a${i}?]`).join(" "), Array.from({ length: 5 }, (_, i) => `[b${i}?]`).join(" ")];
  const model = listModel(twelve);
  assert.equal(model.items.length, 10);
  assert.equal(model.total, 12);
  assert.equal(model.showAll, true);
  assert.deepEqual([model.items[7].page, model.items[7].flag.word], [1, "b0"]);
  assert.equal(listModel(twelve, Infinity).items.length, 12);
});

test("listModel with exactly 10 or none has no Show all", () => {
  const ten = [Array.from({ length: 10 }, (_, i) => `[a${i}?]`).join(" ")];
  assert.equal(listModel(ten).showAll, false);
  assert.equal(listModel(ten).items.length, 10);
  const none = listModel(["plain"]);
  assert.deepEqual([none.items.length, none.total, none.showAll], [0, 0, false]);
});

test("the count drops after a word is marked checked", () => {
  const text = "[a?] [b?]";
  assert.equal(countFlags(markChecked(text, findFlags(text)[0])), 1);
});

test("countText says how many uncertain words, in the singular for one, and nothing for none", () => {
  assert.equal(countText(0), "");
  assert.equal(countText(1), "1 uncertain word.");
  assert.equal(countText(12), "12 uncertain words.");
});

test("checkedMessage says a word was checked and how many are left", () => {
  assert.equal(checkedMessage(3), "Word checked. 3 uncertain words left.");
  assert.equal(checkedMessage(1), "Word checked. 1 uncertain word left.");
  assert.equal(checkedMessage(0), "Word checked. No uncertain words left.");
});

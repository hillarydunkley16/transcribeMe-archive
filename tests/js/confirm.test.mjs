import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";

const { confirmModel, keyAction } = createRequire(import.meta.url)("../../static/confirm.js");

test("builds the question, Yes and Keep labels from the form data", () => {
  const m = confirmModel({ question: "Delete this letter?", verb: "delete", working: "Deleting" });
  assert.equal(m.question, "Delete this letter?");
  assert.equal(m.yesLabel, "Yes, delete");
  assert.equal(m.keepLabel, "Keep");
  assert.equal(m.workingLabel, "Deleting");
});

test("works for the other two verbs", () => {
  assert.equal(confirmModel({ question: "q", verb: "remove" }).yesLabel, "Yes, remove");
  assert.equal(confirmModel({ question: "q", verb: "turn off" }).yesLabel, "Yes, turn off");
});

test("falls back to a plain working word when none is given", () => {
  assert.equal(confirmModel({ question: "q", verb: "remove" }).workingLabel, "Working");
});

test("returns null without a question or verb, so the plain form posts", () => {
  assert.equal(confirmModel({ verb: "delete" }), null);
  assert.equal(confirmModel({ question: "q" }), null);
  assert.equal(confirmModel({ question: "q", verb: "  " }), null);
});

test("Escape means Keep; other keys do nothing", () => {
  assert.equal(keyAction("Escape"), "keep");
  assert.equal(keyAction("Enter"), null);
  assert.equal(keyAction("Tab"), null);
});

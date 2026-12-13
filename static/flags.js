// Uncertain words: the same flag rule as flags.py (see SPEC-uncertain-words.md).
// A flag is "[word?]" (a guess) or the exact text "[illegible]". Both parsers read
// tests/fixtures/flag_cases.json, so they cannot drift apart. These are pure functions;
// the code that touches the page comes later and calls them.
(function () {
  "use strict";

  const LIST_LIMIT = 10;   // the Words to check list shows this many, then "Show all N"

  function flagPattern() {
    return /\[([^\[\]\n]+)\?\]|\[(illegible)\]/g;   // a new one each time, because a /g regex remembers its place
  }

  // Every flag in the text, in order: { start, end, text, word, kind }.
  // word is what a reader sees: the bare word for a guess, or "[illegible]" (there is no word to show).
  function findFlags(text) {
    const found = [];
    const pattern = flagPattern();
    let match;
    while ((match = pattern.exec(text || "")) !== null) {
      const guess = match[1] !== undefined;
      found.push({
        start: match.index,
        end: match.index + match[0].length,
        text: match[0],
        word: guess ? match[1] : match[0],
        kind: guess ? "guess" : "illegible",
      });
    }
    return found;
  }

  function countFlags(text) {
    return findFlags(text).length;
  }

  // The text with that one marker removed: "[Martha?]" becomes "Martha". Nothing else changes.
  // Returns null when there is nothing to do: an [illegible] flag (removing its brackets would leave the word
  // "illegible" in the letter) or a flag that is no longer where it was (the owner typed over it).
  function markChecked(text, flag) {
    if (!flag || flag.kind !== "guess") return null;
    if ((text || "").slice(flag.start, flag.end) !== flag.text) return null;
    return text.slice(0, flag.start) + flag.word + text.slice(flag.end);
  }

  // The flag after `current` ({ page, start }) across all pages, wrapping from the last flag to the first.
  // With no current place, the first flag. Returns { page, flag }, or null when no page has a flag.
  function nextFlag(pages, current) {
    const all = [];
    (pages || []).forEach((text, page) => findFlags(text).forEach((flag) => all.push({ page, flag })));
    if (all.length === 0) return null;
    if (!current) return all[0];
    const after = all.find((item) => item.page > current.page || (item.page === current.page && item.flag.start > current.start));
    return after || all[0];
  }

  // What the Words to check list draws: the first `limit` flags (10 unless told otherwise), the total,
  // and whether "Show all N" is needed.
  function listModel(pages, limit) {
    const all = [];
    (pages || []).forEach((text, page) => findFlags(text).forEach((flag) => all.push({ page, flag })));
    const shown = limit === undefined ? LIST_LIMIT : limit;
    return { items: all.slice(0, shown), total: all.length, showAll: all.length > shown };
  }

  const api = { findFlags, countFlags, markChecked, nextFlag, listModel };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else window.UncertainWords = api;
})();

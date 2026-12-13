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

  // The count as the orientation line words it ("" when there are none), and the line said after Mark checked.
  function countText(n) {
    if (n === 0) return "";
    return n + (n === 1 ? " uncertain word." : " uncertain words.");
  }

  function checkedMessage(n) {
    if (n === 0) return "Word checked. No uncertain words left.";
    return "Word checked. " + n + (n === 1 ? " uncertain word left." : " uncertain words left.");
  }

  const api = { findFlags, countFlags, markChecked, nextFlag, listModel, countText, checkedMessage };
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
    return;
  }
  window.UncertainWords = api;

  // ---- The page: the Words to check list, Mark checked and Next uncertain word (details page only) ----

  let mount = document.getElementById("words-to-check");   // the page leaves it out when there are no flags
  const form = document.querySelector(".details-form");
  if (!form) return;

  const areas = Array.from(form.querySelectorAll("textarea"));
  const countSpan = document.getElementById("uncertain-count");
  const actions = document.getElementById("orientation-actions");
  let showAll = false;

  const texts = () => areas.map((area) => area.value);

  // Bring a range of the textarea into view and select it. A textarea has no "scroll to this text", so measure
  // how tall the text before the range is (swap the value for a moment) and scroll to that.
  function reveal(area, start, end) {
    const full = area.value;
    area.value = full.slice(0, end);
    const top = area.scrollHeight;
    area.value = full;
    area.focus({ preventScroll: true });
    area.setSelectionRange(start, end);
    area.scrollTop = Math.max(0, top - area.clientHeight / 2);
    area.scrollIntoView({ block: "nearest" });
  }

  function select(page, flag) {
    reveal(areas[page], flag.start, flag.end);
  }

  function markChecked_(page, flag) {
    const area = areas[page];
    const changed = markChecked(area.value, flag);
    if (changed === null) return;
    area.value = changed;
    area.dispatchEvent(new Event("input", { bubbles: true }));   // the existing autosave saves it
    render(checkedMessage(countFlags(changed) + otherPagesCount(page)), flag.start);
  }

  function otherPagesCount(page) {
    return areas.reduce((sum, area, i) => sum + (i === page ? 0 : countFlags(area.value)), 0);
  }

  // Where the owner is now: the textarea with focus and its caret, or nothing.
  function here() {
    const page = areas.indexOf(document.activeElement);
    if (page < 0) return null;
    const area = areas[page];
    const collapsed = area.selectionStart === area.selectionEnd;
    return { page, start: collapsed ? area.selectionStart - 1 : area.selectionStart };
  }

  function goNext() {
    const target = nextFlag(texts(), here());
    if (target) select(target.page, target.flag);
  }

  function button(label, className, onClick, extra) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = className;
    b.textContent = label;
    b.addEventListener("click", onClick);
    if (extra) Object.keys(extra).forEach((k) => b.setAttribute(k, extra[k]));
    return b;
  }

  let message = "";

  // Draw everything that depends on the count: the orientation line, the Next button and the list.
  // `refocusAt` (a text offset) puts focus back on the list after Mark checked removed the row that had it.
  function render(statusText, refocusAt) {
    const pages = texts();
    const model = listModel(pages, showAll ? Infinity : undefined);
    if (statusText !== undefined) message = statusText;

    countSpan.textContent = model.total ? " " + countText(model.total) : "";

    if (!mount) {
      if (!model.total) return;   // nothing to show and nothing shown before
      mount = document.createElement("div");   // the owner typed a first flag into a letter that had none
      mount.id = "words-to-check";
      actions.after(mount);
    }

    let next = document.getElementById("next-uncertain");
    if (model.total && !next) {
      next = button("Next uncertain word", "btn", goNext, { id: "next-uncertain" });
      actions.appendChild(next);
    } else if (!model.total && next) {
      next.remove();
    }

    mount.textContent = "";
    if (model.total) {
      const heading = document.createElement("h2");
      heading.textContent = "Words to check";
      heading.id = "words-heading";
      const list = document.createElement("ul");
      list.className = "words-list";
      list.setAttribute("aria-labelledby", "words-heading");
      model.items.forEach((item) => {
        const row = document.createElement("li");
        const word = button(item.flag.word, "flag flag--owner words-list__word", () => select(item.page, item.flag), {
          "aria-label": (item.flag.kind === "illegible" ? "Illegible word" : item.flag.word) + ", page " + (item.page + 1) + ". Select in the text.",
        });
        row.appendChild(word);
        if (pages.length > 1) {
          const where = document.createElement("span");
          where.className = "status";
          where.textContent = "Page " + (item.page + 1);
          row.appendChild(where);
        }
        if (item.flag.kind === "guess") {
          row.appendChild(button("Mark checked", "btn", () => markChecked_(item.page, item.flag),
            { "aria-label": "Mark " + item.flag.word + " checked", "data-mark": "" }));
        }
        list.appendChild(row);
      });
      mount.append(heading, list);
      if (model.showAll) {
        mount.appendChild(button("Show all " + model.total, "btn btn--text", () => { showAll = true; render(); },
          { id: "show-all-words" }));
      }
    }
    const status = document.createElement("p");
    status.className = "status";
    status.id = "words-status";
    status.setAttribute("role", "status");
    status.setAttribute("aria-live", "polite");
    status.textContent = message;
    mount.appendChild(status);

    if (refocusAt !== undefined) {
      const target = mount.querySelector(".words-list [data-mark]") || document.getElementById("next-uncertain") || status;
      if (target === status) status.tabIndex = -1;
      target.focus();
    }
  }

  // Typing changes the count, and any "Word checked" line is then out of date
  areas.forEach((area) => area.addEventListener("input", () => render("")));
  const serverNext = document.getElementById("next-uncertain");   // drawn by the server when the page loads with flags
  if (serverNext) serverNext.addEventListener("click", goNext);
  render();
})();

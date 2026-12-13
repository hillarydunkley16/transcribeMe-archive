// Notes section: after a note is added or removed the page returns to #notes, and focus goes to its heading so a
// screen reader starts at the section and keyboard users are not left at the top of the page.
(function () {
  "use strict";

  // The id to focus for a page address, or null when the visit is not to the notes section.
  function focusTarget(hash) {
    return hash === "#notes" ? "notes-heading" : null;
  }

  const api = { focusTarget };
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
    return;
  }

  // The browser moves focus itself when it scrolls to the address's #notes (the section is not focusable, so focus
  // goes back to the page). Focusing the heading a moment after that makes it stick, on arrival and when "Jump to
  // notes" is used on the same page.
  function focusHeading() {
    const id = focusTarget(window.location.hash);
    const heading = id && document.getElementById(id);
    if (heading) setTimeout(function () { heading.focus(); }, 0);
  }
  window.addEventListener("load", focusHeading);
  window.addEventListener("hashchange", focusHeading);
})();

// Notes section, in the browser.
//  - Focus: after a note is added or removed the page returns to #notes; focus goes to its heading.
//  - Name memory (relatives): the name they type is kept in this browser only (localStorage, never a cookie, never the
//    server). "Posting as {name}. Not you?" replaces the name field. Without JavaScript, or if storage is blocked,
//    the name field simply shows every time.
//  - A character counter from 900, an "Adding" state, and Enter in the name field moving to the note box.
// The pure functions are tested with `node --test tests/js/`.
(function () {
  "use strict";

  var STORAGE_KEY = "letterNotesName";
  var NOTE_LIMIT = 1000;
  var COUNTER_FROM = 900;

  // The id to focus for a page address, or null when the visit is not to the notes section.
  function focusTarget(hash) {
    return hash === "#notes" ? "notes-heading" : null;
  }

  // Every storage call can throw (private mode, blocked cookies), so each one falls back quietly.
  function loadName(storage) {
    try {
      var value = storage && storage.getItem(STORAGE_KEY);
      return typeof value === "string" ? value.trim() : "";
    } catch (error) {
      return "";
    }
  }

  function saveName(storage, name) {
    var clean = typeof name === "string" ? name.trim() : "";
    if (!clean) {
      clearName(storage);
      return false;
    }
    try {
      storage.setItem(STORAGE_KEY, clean);
      return true;
    } catch (error) {
      return false;
    }
  }

  function clearName(storage) {
    try {
      storage.removeItem(STORAGE_KEY);
      return true;
    } catch (error) {
      return false;
    }
  }

  // True when a name can really be kept here. Leaves nothing behind.
  function canRemember(storage) {
    try {
      storage.setItem(STORAGE_KEY + "-check", "1");
      storage.removeItem(STORAGE_KEY + "-check");
      return true;
    } catch (error) {
      return false;
    }
  }

  // Characters as the server counts them: trimmed, plain line breaks, an emoji as one.
  function charCount(text) {
    return Array.from(String(text == null ? "" : text).replace(/\r\n/g, "\n").trim()).length;
  }

  function grouped(n) {
    return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  }

  // Quiet until 900, then "n of 1,000", then the same sentence the server gives once over the limit.
  function counterText(length) {
    if (length > NOTE_LIMIT) {
      return "This note is " + grouped(length) + " characters. The limit is " + grouped(NOTE_LIMIT) + ", so " +
        grouped(length - NOTE_LIMIT) + " need to go.";
    }
    return length >= COUNTER_FROM ? grouped(length) + " of " + grouped(NOTE_LIMIT) : "";
  }

  // Enter in the name field goes to the note box. It never submits the form.
  function nameKeyAction(key) {
    return key === "Enter" ? "focus-note" : null;
  }

  var api = {
    STORAGE_KEY: STORAGE_KEY, focusTarget: focusTarget, loadName: loadName, saveName: saveName,
    clearName: clearName, canRemember: canRemember, charCount: charCount, counterText: counterText, nameKeyAction: nameKeyAction
  };
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
    return;
  }

  function getStorage() {
    try { return window.localStorage; } catch (error) { return null; }
  }

  // The browser moves focus itself when it scrolls to the address's #notes (the section is not focusable, so focus
  // goes back to the page). Focusing the heading a moment after that makes it stick, on arrival and when "Jump to
  // notes" is used on the same page.
  function focusHeading() {
    var id = focusTarget(window.location.hash);
    var heading = id && document.getElementById(id);
    if (heading) setTimeout(function () { heading.focus(); }, 0);
  }

  function wireCounter(box) {
    var counter = document.createElement("p");
    counter.className = "field__hint";
    counter.id = "note-counter";
    counter.hidden = true;
    box.parentNode.insertBefore(counter, box.nextSibling);
    box.setAttribute("aria-describedby", ((box.getAttribute("aria-describedby") || "") + " note-counter").trim());
    function update() {
      var text = counterText(charCount(box.value));
      counter.textContent = text;
      counter.hidden = !text;
    }
    box.addEventListener("input", update);
    update();
  }

  function wireName(form, box, storage, status) {
    var input = form.querySelector("#note-name");
    var field = form.querySelector("#note-name-field");
    if (!input || !field) return;
    var hint = form.querySelector("#note-name-hint");
    if (hint && canRemember(storage)) hint.textContent += " This browser will remember it, so you only type it once.";

    input.addEventListener("keydown", function (event) {
      if (nameKeyAction(event.key) === "focus-note") {
        event.preventDefault();
        box.focus();
      }
    });

    // A name the server sent back with a message beside it stays in the field for fixing.
    var name = form.querySelector("#note-name-error") ? "" : (input.value.trim() || loadName(storage));
    if (!name) return;
    input.value = name;
    field.hidden = true;
    var line = document.createElement("p");
    line.className = "status";
    line.id = "posting-as";
    line.appendChild(document.createTextNode("Posting as " + name + ". "));
    var notYou = document.createElement("button");
    notYou.type = "button";
    notYou.className = "btn btn--text";
    notYou.textContent = "Not you?";
    line.appendChild(notYou);
    field.parentNode.insertBefore(line, field);
    notYou.addEventListener("click", function () {
      clearName(storage);
      input.value = "";
      line.remove();
      field.hidden = false;
      if (status) status.textContent = "Name cleared.";
      input.focus();
    });
  }

  function wireForm(form, storage) {
    var box = form.querySelector("#note-text");
    var button = form.querySelector("button[type=submit]");
    var status = document.getElementById("note-status");
    var input = form.querySelector("#note-name");
    if (box) wireCounter(box);
    if (box) wireName(form, box, storage, status);
    var idle = button.textContent;
    var sending = false;
    form.addEventListener("submit", function (event) {
      if (sending) { event.preventDefault(); return; }
      sending = true;
      if (input) saveName(storage, input.value);
      button.textContent = button.dataset.working || "Adding";
      button.setAttribute("aria-disabled", "true");
      if (status) status.textContent = button.textContent;
    });
    // Coming back with the Back button restores the page as it was, so put the button right again
    window.addEventListener("pageshow", function (event) {
      if (!event.persisted) return;
      sending = false;
      button.textContent = idle;
      button.removeAttribute("aria-disabled");
      if (status) status.textContent = "";
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    var form = document.querySelector(".notes__form");
    if (form) wireForm(form, getStorage());
    // The address carries ?added=1 only to say "Note added." once. Take it off so a copied address is clean.
    if (new URLSearchParams(window.location.search).get("added") === "1" && window.history && history.replaceState) {
      history.replaceState(null, "", window.location.pathname + window.location.hash);
    }
  });
  window.addEventListener("load", focusHeading);
  window.addEventListener("hashchange", focusHeading);
})();

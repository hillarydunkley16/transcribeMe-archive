/* Inline confirm: replaces a trigger button with a question, "Yes, <verb>" and "Keep".
   Progressive enhancement: without JavaScript the plain form posts as before.
   Markup: <form data-confirm-question="Delete this letter?" data-confirm-verb="delete" data-confirm-working="Deleting">
             <button type="submit" data-confirm-trigger class="btn btn--text">Delete</button></form>
   The pure functions below are tested with `node --test tests/js/`. */
(function (root) {
  "use strict";

  /** What the confirm shows, from the data-confirm-* values on the form. */
  function confirmModel(data) {
    var verb = (data.verb || "").trim();
    if (!data.question || !verb) return null;
    return {
      question: data.question,
      yesLabel: "Yes, " + verb,
      keepLabel: "Keep",
      workingLabel: data.working || "Working"
    };
  }

  /** What a key press does while the confirm is open. */
  function keyAction(key) {
    return key === "Escape" ? "keep" : null;
  }

  function el(doc, tag, className, text) {
    var node = doc.createElement(tag);
    if (className) node.className = className;
    if (text) node.textContent = text;
    return node;
  }

  /** Open the confirm for one form. Returns a function that closes it (used by tests and Keep). */
  function open(form, trigger) {
    var doc = form.ownerDocument;
    var model = confirmModel({
      question: form.getAttribute("data-confirm-question"),
      verb: form.getAttribute("data-confirm-verb"),
      working: form.getAttribute("data-confirm-working")
    });
    if (!model) return null;

    var group = el(doc, "div", "confirm");
    group.setAttribute("role", "group");
    group.setAttribute("aria-label", trigger.textContent.trim());
    group.appendChild(el(doc, "p", "confirm__q", model.question));
    var actions = el(doc, "div", "confirm__actions");
    var yes = el(doc, "button", "btn", model.yesLabel);
    yes.type = "submit";
    var keep = el(doc, "button", "btn btn--primary", model.keepLabel);
    keep.type = "button";
    actions.appendChild(yes);
    actions.appendChild(keep);
    group.appendChild(actions);

    trigger.hidden = true;
    trigger.parentNode.insertBefore(group, trigger.nextSibling);
    keep.focus();

    function close() {
      group.remove();
      trigger.hidden = false;
      trigger.focus();
      doc.removeEventListener("keydown", onKey);
    }
    function onKey(event) {
      if (keyAction(event.key) === "keep") close();
    }
    keep.addEventListener("click", close);
    doc.addEventListener("keydown", onKey);
    form.addEventListener("submit", function () {
      yes.disabled = true;
      yes.setAttribute("aria-disabled", "true");
      yes.setAttribute("aria-busy", "true");
      yes.textContent = model.workingLabel;
      keep.disabled = true;
      keep.setAttribute("aria-disabled", "true");
    }, { once: true });
    return close;
  }

  function init(doc) {
    doc.addEventListener("click", function (event) {
      var trigger = event.target.closest && event.target.closest("[data-confirm-trigger]");
      if (!trigger) return;
      var form = trigger.closest("form");
      if (!form) return;
      event.preventDefault();
      open(form, trigger);
    });
  }

  var api = { confirmModel: confirmModel, keyAction: keyAction, open: open, init: init };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else { root.LetterConfirm = api; init(root.document); }
})(typeof window !== "undefined" ? window : this);

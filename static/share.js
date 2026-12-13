// The owner's share page: Copy link, Share, and a working state on Create link.
// Without JavaScript the link is still in a read-only field you can select by hand.
(function () {
  "use strict";

  // Copy the field's text. When the clipboard can't be used, select the field so the owner can copy by hand.
  async function copyLink(field, nav) {
    try {
      await nav.clipboard.writeText(field.value);
      return "copied";
    } catch (error) {
      field.select();
      return "failed";
    }
  }

  function canShare(nav) {
    return !!nav && typeof nav.share === "function";
  }

  // Open the phone's share sheet. Closing it again is not an error.
  async function shareLink(title, url, nav) {
    try {
      await nav.share({ title: title, url: url });
      return "shared";
    } catch (error) {
      return error && error.name === "AbortError" ? "cancelled" : "failed";
    }
  }

  const api = { copyLink, canShare, shareLink };
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
    return;
  }

  document.addEventListener("DOMContentLoaded", function () {
    const field = document.getElementById("share-link");
    if (field) {
      const status = document.getElementById("share-status");
      const copy = document.getElementById("copy-link");
      const share = document.getElementById("share-button");
      const title = field.closest(".share").dataset.shareTitle;
      let timer = null;
      field.addEventListener("focus", function () { field.select(); });
      copy.hidden = false;
      copy.addEventListener("click", async function () {
        const result = await copyLink(field, navigator);
        clearTimeout(timer);
        if (result === "copied") {
          copy.textContent = "Copied";
          status.textContent = "Link copied.";
          timer = setTimeout(function () { copy.textContent = "Copy link"; }, 4000);
        } else {
          copy.textContent = "Copy link";
          status.textContent = "Couldn't copy automatically. The link is selected, so you can copy it by hand.";
        }
      });
      if (canShare(navigator)) {
        share.hidden = false;
        share.addEventListener("click", async function () {
          if ((await shareLink(title, field.value, navigator)) === "failed") {
            status.textContent = "Couldn't open sharing. Use Copy link instead.";
          }
        });
      }
    }

    const create = document.getElementById("create-form");
    if (create) {
      const button = create.querySelector("button[type=submit]");
      const status = document.getElementById("create-status");
      let sending = false;
      create.addEventListener("submit", function (event) {
        if (sending) { event.preventDefault(); return; }
        sending = true;
        button.textContent = button.dataset.working;
        button.setAttribute("aria-disabled", "true");
        status.textContent = "";
      });
    }
  });
})();

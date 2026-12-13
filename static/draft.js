// Generate draft: ask the server for a first-draft transcription of one page (see SPEC-claude-drafts.md).
// The server saves the draft and enforces every rule. This script only shows the result.
document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".draft-tools").forEach(function (tools) {
        const pageId = tools.dataset.page;
        const button = tools.querySelector("[data-draft-button]");
        const message = tools.querySelector("[data-draft-message]");
        const note = tools.querySelector("[data-draft-note]");
        const textarea = document.querySelector('textarea[name="' + pageId + '"]');
        if (!button || !textarea) return;

        // The note is not remembered after a reload. It goes away the first time the text is edited.
        textarea.addEventListener("input", function () { note.hidden = true; });

        button.addEventListener("click", async function () {
            if (textarea.value.trim() !== "") {
                message.textContent = "This page already has text. Clear the box first if you want a new draft.";
                return;
            }
            button.disabled = true;
            textarea.readOnly = true;
            note.hidden = true;
            message.textContent = "Drafting...";
            try {
                const response = await fetch("/draft", {
                    method: "POST",
                    headers: { "Content-Type": "application/json", "Accept": "application/json", "X-CSRFToken": document.querySelector('meta[name="csrf-token"]').content },
                    body: JSON.stringify({ page: pageId })
                });
                const result = await response.json().catch(function () { return {}; });
                if (!response.ok) {
                    message.textContent = result.error || "Drafting failed. Try again, or type this page by hand.";
                } else {
                    textarea.value = result.transcription;
                    note.hidden = false;
                    message.textContent = "";
                }
            } catch (error) {
                message.textContent = "Couldn't reach the server. Try again.";
            } finally {
                textarea.readOnly = false;
                // The letter may have been marked reviewed while Claude was working
                const status = document.querySelector('[name="status"]');
                button.disabled = !!status && status.value === "reviewed";
            }
        });
    });
});

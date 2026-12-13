// Autosave for the transcription boxes: sends the text to /autosave a moment after typing stops
// and says what happened in the status line right after the box.
function debounce(func, delay = 500) {
    let timerId;
    return function (...args) {
        // Cancel the previous timer if the function is called again
        clearTimeout(timerId);
        // Schedule a new execution after the delay
        timerId = setTimeout(() => {
            func.apply(this, args);
        }, delay);
    };
}

const SAVE_FAILED = "Not saved. Your text is still here. Keep typing, or press Update details to try again.";

function showStatus(line, text, role) {
    // A failure is announced at once (alert); the other states are polite (status)
    line.setAttribute("role", role);
    line.classList.remove("is-quiet");
    line.textContent = text;
    clearTimeout(line.quietTimer);
    if (text === "Saved") {
        // After about 4 seconds the word steps to a softer tone and stays
        line.quietTimer = setTimeout(() => line.classList.add("is-quiet"), 4000);
    }
}

async function autoSave(inputevent) {
    const line = inputevent.target.nextElementSibling;
    if (!line) return;
    showStatus(line, "Saving", "status");
    try {
        const response = await fetch('/autosave', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json',
                'X-CSRFToken': document.querySelector('meta[name="csrf-token"]').content
            },
            body: JSON.stringify({ page: inputevent.target.name, transcription: inputevent.target.value })
        });
        if (!response.ok) {
            throw new Error(`Response status: ${response.status}`);
        }
        await response.json();
        showStatus(line, "Saved", "status");
    } catch (error) {
        console.error(error.message);
        showStatus(line, SAVE_FAILED, "alert");
    }
}

// A reviewed letter cannot get new drafts. After the status is saved, make every Generate draft
// button match: disabled with the reason when reviewed, enabled again when back to draft.
// (The server enforces this too; this only keeps the page in step without a reload.)
function syncDraftButtons(status, reviewedMessage) {
    document.querySelectorAll(".draft-tools").forEach(function (tools) {
        const button = tools.querySelector("[data-draft-button]");
        const message = tools.querySelector("[data-draft-message]");
        if (!button) return;
        if (status === "reviewed") {
            button.disabled = true;
            button.title = reviewedMessage;
            if (message) message.textContent = reviewedMessage;
        } else {
            button.disabled = false;
            button.removeAttribute("title");
            // Clear only the reviewed reason, not a message about a failed draft
            if (message && message.textContent === reviewedMessage) message.textContent = "";
        }
    });
}

// Changing the Status box saves it at once, like the transcription boxes.
async function autoSaveStatus(inputevent) {
    const letterId = document.querySelector('[name = "id"]');
    try {
        const response = await fetch('/autosave-status', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json',
                'X-CSRFToken': document.querySelector('meta[name="csrf-token"]').content
            },
            body: JSON.stringify({ letter: letterId.value, status: inputevent.target.value })
        });
        if (!response.ok) {
            throw new Error(`Response status: ${response.status}`);
        }
        const result = await response.json();
        syncDraftButtons(result.status, inputevent.target.dataset.reviewedMessage);
    } catch (error) {
        console.error(error.message);
    }
}

document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll(".details-form textarea").forEach((textarea) => textarea.addEventListener('input', debounce(autoSave)));
    const status = document.querySelector('[name = "status"]');
    if (status) status.addEventListener('change', autoSaveStatus);
});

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

document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll("textarea").forEach((textarea) => textarea.addEventListener('input', debounce(autoSave)));
});

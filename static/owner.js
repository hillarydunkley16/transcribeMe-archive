// Small owner-page behaviours. Everything here is optional: without JavaScript the pages still work.
document.addEventListener("DOMContentLoaded", function () {
    // Update details is a normal form post, so the only thing to show is that it has started
    const form = document.querySelector(".details-form");
    const status = document.getElementById("details-status");
    if (form && status) {
        form.addEventListener("submit", function () { status.textContent = "Saving"; });
    }

    // Upload: ask for a file before sending, and show that a long upload is working
    const upload = document.getElementById("uploadForm");
    if (upload) {
        const button = document.getElementById("upload-button");
        const uploadStatus = document.getElementById("uploadStatus");
        const wait = document.getElementById("upload-wait");
        const picker = document.getElementById("file");
        // With direct upload on, upload.js sends the files itself, shows its own progress and disables the button
        // while it works. Here we only ask for a file first and show the keep-open line.
        const direct = upload.dataset.directUpload === "1";
        let sending = false;
        if (direct) {
            new MutationObserver(function () { if (!button.disabled) wait.hidden = true; })
                .observe(button, { attributes: true, attributeFilter: ["disabled"] });
        }
        upload.addEventListener("submit", function (event) {
            if (sending) { event.preventDefault(); return; }   // a second click while sending
            if (!picker.files.length) {
                event.preventDefault();
                event.stopImmediatePropagation();   // upload.js would add its own message
                uploadStatus.setAttribute("role", "alert");
                uploadStatus.textContent = "Choose at least one file";
                picker.focus();
                return;
            }
            uploadStatus.setAttribute("role", "status");
            uploadStatus.textContent = "";
            wait.hidden = false;
            wait.setAttribute("role", "status");
            if (direct) return;
            sending = true;
            button.textContent = button.dataset.working;
            button.setAttribute("aria-disabled", "true");
        });
    }
});

// Small owner-page behaviours. Everything here is optional: without JavaScript the pages still work.
document.addEventListener("DOMContentLoaded", function () {
    // Update details is a normal form post, so the only thing to show is that it has started
    const form = document.querySelector(".details-form");
    const status = document.getElementById("details-status");
    if (form && status) {
        form.addEventListener("submit", function () { status.textContent = "Saving"; });
    }

    // Upload: ask for a file before sending, and show that a long upload is working
    const upload = document.getElementById("upload-form");
    if (upload) {
        const button = document.getElementById("upload-button");
        const uploadStatus = document.getElementById("upload-status");
        const wait = document.getElementById("upload-wait");
        const picker = document.getElementById("file");
        let sending = false;
        upload.addEventListener("submit", function (event) {
            if (sending) { event.preventDefault(); return; }   // a second click while sending
            if (!picker.files.length) {
                event.preventDefault();
                uploadStatus.setAttribute("role", "alert");
                uploadStatus.textContent = "Choose at least one file";
                picker.focus();
                return;
            }
            sending = true;
            button.textContent = button.dataset.working;
            button.setAttribute("aria-disabled", "true");
            uploadStatus.setAttribute("role", "status");
            uploadStatus.textContent = "";
            wait.hidden = false;
            wait.setAttribute("role", "status");
        });
    }
});

// Small owner-page behaviours. Everything here is optional: without JavaScript the pages still work.
document.addEventListener("DOMContentLoaded", function () {
    // Update details is a normal form post, so the only thing to show is that it has started
    const form = document.querySelector(".details-form");
    const status = document.getElementById("details-status");
    if (form && status) {
        form.addEventListener("submit", function () { status.textContent = "Saving"; });
    }
});

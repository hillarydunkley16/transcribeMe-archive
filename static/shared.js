// If a scan can't load (usually because the link was turned off), say what to do next. Without
// JavaScript the page still reads: the transcription sits beside the picture.
document.addEventListener("DOMContentLoaded", function () {
    function unavailable(image) {
        image.alt = image.dataset.unavailable;
        const note = image.closest(".scan-wrap").querySelector(".scan-note");
        if (note) note.hidden = false;
    }
    document.querySelectorAll(".scan img").forEach(function (image) {
        image.addEventListener("error", function () { unavailable(image); });
        if (image.complete && image.naturalWidth === 0 && image.currentSrc) unavailable(image);   // failed before this ran
    });
});

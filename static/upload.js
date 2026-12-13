// Uploads straight to Vercel Blob when the server says so (data-direct-upload), then tells Flask which files to file.
// Without that attribute the form submits normally and nothing here runs.
(function () {
  const form = document.getElementById("uploadForm");
  if (!form || form.dataset.directUpload !== "1") return;

  const status = document.getElementById("uploadStatus");
  const button = form.querySelector("button[type=submit]");
  const TYPES = { pdf: "application/pdf", png: "image/png", jpg: "image/jpeg", jpeg: "image/jpeg" };

  function say(message) {
    status.textContent = message;
  }

  // A name the token function accepts: letters, digits, dot, dash and underscore only, and never repeated
  function safeNames(files) {
    const used = new Set();
    return files.map((file) => {
      let name = file.name.replace(/[^A-Za-z0-9._-]/g, "_");
      let n = 1;
      while (used.has(name.toLowerCase())) name = `${++n}_${file.name.replace(/[^A-Za-z0-9._-]/g, "_")}`;
      used.add(name.toLowerCase());
      return name;
    });
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const files = Array.from(form.querySelector("input[type=file]").files);
    if (files.length === 0) return say("Please choose a file.");
    const names = safeNames(files);
    for (const name of names) {
      if (!TYPES[name.split(".").pop().toLowerCase()]) return say("Only PDF, PNG and JPG files are allowed.");
    }

    button.disabled = true;
    const folder = `tmp/u${form.dataset.userId}/${crypto.randomUUID()}`;
    try {
      const pathnames = [];
      for (let i = 0; i < files.length; i++) {
        say(`Uploading ${i + 1} of ${files.length}…`);
        const pathname = `${folder}/${names[i]}`;
        await window.blobUpload(pathname, files[i], {
          access: "private",
          handleUploadUrl: "/api/blob-token",
          contentType: TYPES[names[i].split(".").pop().toLowerCase()],
        });
        pathnames.push(pathname);
      }
      say("Saving your letter…");
      const response = await fetch("/upload/direct", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": document.querySelector('meta[name="csrf-token"]').content,
        },
        body: JSON.stringify({
          pathnames,
          sender: form.elements.sender.value,
          recipient: form.elements.recipient.value,
          date: form.elements.date.value,
        }),
      });
      const result = await response.json().catch(() => ({}));
      if (response.ok && result.redirect) {
        window.location.href = result.redirect;
        return;
      }
      say(result.error || "Your file could not be saved. Please try again.");
    } catch (error) {
      console.error(error);
      say("The upload did not finish. Check your connection and try again.");
    }
    button.disabled = false;
  });
})();

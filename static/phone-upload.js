// The phone sends its photos straight to Vercel Blob, then tells Flask which ones to file.
// Runs only when the server switches it on (data-direct-upload); otherwise the form posts normally.
(function () {
  const form = document.getElementById("form");
  if (!form || form.dataset.directUpload !== "1") return;

  const status = document.getElementById("uploadStatus");
  const send = document.getElementById("send");
  const token = form.dataset.token;
  const say = (message) => { status.textContent = message; };

  // Phones often name every photo "image.jpg", so name them by position: the order they were taken is the page order
  const extensionOf = (file) => (file.type === "image/png" || /\.png$/i.test(file.name) ? "png" : "jpg");

  // Runs before the page's own submit handler, which would otherwise post the photos as a normal form
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    event.stopImmediatePropagation();
    const files = Array.from(window.letterShots.files);
    if (files.length === 0) return;

    send.disabled = true;
    const batch = crypto.randomUUID();
    const hashBytes = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(token));
    const folder = Array.from(new Uint8Array(hashBytes)).map((b) => b.toString(16).padStart(2, "0")).join("").slice(0, 16);
    try {
      const pathnames = [];
      for (let i = 0; i < files.length; i++) {
        say(`Sending photo ${i + 1} of ${files.length}…`);
        const ext = extensionOf(files[i]);
        const pathname = `tmp/m/${folder}/${batch}/photo_${String(i + 1).padStart(3, "0")}.${ext}`;
        await window.blobUpload(pathname, files[i], {
          access: "private",
          handleUploadUrl: "/api/blob-token",
          clientPayload: token,
          contentType: ext === "png" ? "image/png" : "image/jpeg",
        });
        pathnames.push(pathname);
      }
      say("Saving your letter…");
      const response = await fetch(`/m/${encodeURIComponent(token)}/direct`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ pathnames }),
      });
      const result = await response.json().catch(() => ({}));
      if (response.ok) {
        (document.getElementById("main") || document.body).innerHTML = "<h1>Sent</h1><p>Your photos are on their way. Check your computer.</p>";
        return;
      }
      say(result.error || "Your photos could not be saved. Please try again.");
    } catch (error) {
      console.error(error);
      say("Sending did not finish. Check your connection and tap Send again.");
    }
    send.disabled = false;
  }, true);
})();

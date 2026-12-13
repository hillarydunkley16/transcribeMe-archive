// "Upload from phone": ask the server for a pairing, show its QR code, then wait for the phone's photos.
document.addEventListener("DOMContentLoaded", () => {
    const button = document.getElementById("phoneBtn");
    if (!button) return;
    const panel = document.getElementById("phonePanel");
    const qr = document.getElementById("phoneQr");
    const link = document.getElementById("phoneUrl");
    const note = document.getElementById("phoneLocalhost");
    const status = document.getElementById("phoneStatus");
    let timer = null;
    let failures = 0;

    function stop() {
        clearInterval(timer);
        timer = null;
    }

    function expired() {
        stop();
        qr.innerHTML = "";
        status.textContent = "This code has expired.";
        button.textContent = "Make a new code";
        button.disabled = false;
    }

    async function poll(statusUrl) {
        try {
            const response = await fetch(statusUrl, { headers: { Accept: "application/json" } });
            if (!response.ok) throw new Error(`Status ${response.status}`);
            const result = await response.json();
            failures = 0;
            if (result.status === "done") {
                stop();
                status.textContent = "Photos received. Opening your letter...";
                window.location.href = `/details?id=${encodeURIComponent(result.letter_id)}`;
            } else if (result.status === "expired") {
                expired();
            }
        } catch (error) {
            // A failed poll is not fatal: try again on the next tick, and say so if it keeps failing
            console.error(error.message);
            failures += 1;
            if (failures >= 5) {
                stop();
                qr.innerHTML = "";
                status.textContent = "Can't check for photos. Make a new code.";
                button.textContent = "Make a new code";
                button.disabled = false;
            }
        }
    }

    button.addEventListener("click", async () => {
        stop();
        failures = 0;
        button.disabled = true;
        status.textContent = "Making a code...";
        panel.hidden = false;
        try {
            const response = await fetch("/pair", { method: "POST", headers: { Accept: "application/json", "X-CSRFToken": document.querySelector('meta[name="csrf-token"]').content } });
            if (!response.ok || !(response.headers.get("Content-Type") || "").includes("json")) {
                throw new Error("Could not start phone upload. Reload the page and log in again.");
            }
            const pairing = await response.json();
            qr.innerHTML = pairing.svg;  // made by our own server from our own URL
            link.textContent = pairing.url;
            note.hidden = !["localhost", "127.0.0.1", "[::1]"].includes(window.location.hostname);
            status.textContent = "Scan this with your phone's camera, then take a photo of each page. Waiting for photos...";
            button.textContent = "Make a new code";
            button.disabled = false;
            timer = setInterval(() => poll(pairing.status_url), 2000);
            setTimeout(() => { if (timer) expired(); }, pairing.expires_in * 1000);
        } catch (error) {
            status.textContent = error.message;
            button.disabled = false;
        }
    });
});

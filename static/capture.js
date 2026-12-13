// A camera input takes one shot at a time, so keep every shot and send them all together.
const camera = document.getElementById('camera');
const count = document.getElementById('count');
const send = document.getElementById('send');
const shots = new DataTransfer();
window.letterShots = shots;   // phone-upload.js sends these straight to storage when it is switched on
function show() {
    count.textContent = shots.files.length + (shots.files.length === 1 ? ' photo ready' : ' photos ready') + '. Take the next page, or tap Send.';
    send.disabled = shots.files.length === 0;
}
send.disabled = true;
camera.addEventListener('change', () => {
    for (const file of camera.files) shots.items.add(file);
    show();
});
document.getElementById('form').addEventListener('submit', () => { camera.files = shots.files; });

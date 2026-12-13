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

async function autoSaveStatus(inputevent){
    const letterId = document.querySelector('[name = "id"]');
    
    try{
        const response = await fetch('/autosave-status', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json',
                'X-CSRFToken': document.querySelector('meta[name="csrf-token"]').content
            },
            body: JSON.stringify({ letter: letterId.value, status:  inputevent.target.value})
        })
        if (!response.ok){
            throw new Error(`Response status: ${response.status}`);
        }
        const result = await response.json();
        console.log('Status saved:', result.status);
        syncDraftButtons(result.status, inputevent.target.dataset.reviewedMessage);
        } catch (error) {
            console.error(error.message);
        }
}
async function autoSaveDescription(inputevent){
    console.log(inputevent.target)
    console.log(inputevent.target.value)
    console.log(inputevent.target.name)
    console.log("TYPING")
    console.log(inputevent.target.nextElementSibling)
    // saveMessage = document.getElementById("saveMessage")
    if (inputevent.target.nextElementSibling){
        inputevent.target.nextElementSibling.innerText = "Saving..."
    try{
        const response = await fetch('/autosave', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json',
                'X-CSRFToken': document.querySelector('meta[name="csrf-token"]').content
            },
            body: JSON.stringify({ page: inputevent.target.name, transcription:  inputevent.target.value})
        })
        if (!response.ok){
            throw new Error(`Response status: ${response.status}`);
        }
        const result = await response.json();

        inputevent.target.nextElementSibling.innerText = "Saved!"
        console.log(result.code);
        } catch (error) {
            console.error(error.message);
            inputevent.target.nextElementSibling.innerText = "Failed to save"
        }
    }
    }
     
    // console.log(textarea.data)

// const debouncedSaveDescription = debounce(autoSaveDescription)
document.addEventListener('DOMContentLoaded', function() {
    const textareas = document.querySelectorAll("textarea");
    const status = document.querySelector('[name = "status"]');
    console.log(status);
    console.log(textareas)
    if (textareas) {
        textareas.forEach((textarea) => textarea.addEventListener('input', debounce(autoSaveDescription)) )    
    }
    if (status){
        status.addEventListener('change', autoSaveStatus)
    }
    
    });

    
   

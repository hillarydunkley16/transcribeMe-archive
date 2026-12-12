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
async function autoSave(inputevent){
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

const debouncedSave = debounce(autoSave)
document.addEventListener('DOMContentLoaded', function() {
    const textareas = document.querySelectorAll("textarea");
    console.log(textareas)
    if (textareas) {
        textareas.forEach((textarea) => textarea.addEventListener('input', debounce(autoSave)) )    
    }
    });

    
   

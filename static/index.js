document.addEventListener("DOMContentLoaded", function(){
    console.log("DOM CONTENT LOADED")

    const datePicker = document.getElementById('datePicker');
    const data = document.querySelectorAll(".data");
    const resetBtn = document.getElementById('resetBtn');
    const tagFilter = document.getElementById('tagFilter');
    // data-tags holds a JSON list written by the template (tojson)
    const rowTags = item => JSON.parse(item.dataset.tags || '[]');

    // fill the dropdown with every distinct tag on the page
    [...new Set([...data].flatMap(rowTags))].sort().forEach(tag => {
        const option = document.createElement('option');
        option.value = option.textContent = tag;
        tagFilter.appendChild(option);
    });

    function applyFilters(){
        // Keyword search runs on the server (the search form); date and tag filter the rows it returned
        const selectedDate = datePicker.value;
        const selectedTag = tagFilter.value;
        data.forEach((item) => {
            const dateCell = item.querySelector('td[data-date]');
            const rowDate = dateCell ? dateCell.dataset.date.trim() : '';
            item.hidden = !((!selectedDate || rowDate === selectedDate)
                && (!selectedTag || rowTags(item).includes(selectedTag)));
        });
        // When a date or tag rules out every letter, say so instead of showing an empty table
        const noMatches = document.getElementById('noMatches');
        if (noMatches) noMatches.hidden = !data.length || [...data].some(item => !item.hidden);
    }
    datePicker.addEventListener('change', applyFilters);
    tagFilter.addEventListener('change', applyFilters);
    // clicking a tag in the table filters by it
    document.querySelectorAll('.tag-link').forEach(link => {
        link.addEventListener('click', e => {
            e.preventDefault();
            tagFilter.value = link.dataset.tag;
            applyFilters();
        });
    });
    // Reset is a link back to the unfiltered list; also clear the date and tag when the page is reused
    resetBtn.addEventListener('click', () => {
        datePicker.value = '';
        tagFilter.value = '';
        applyFilters();
    });

})



// data.forEach((item,index) => {
    //     const dateCell = item.querySelector('td[data-date]');
    //     const rowDate = dateCell ? dateCell.dataset.date.trim() : '';
    //     if (!selectedDate || rowDate === selectedDate) {
    //         item.hidden = false;
    //       } else {
    //         item.hidden = true;
    //       }
    // });
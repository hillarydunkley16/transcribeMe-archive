document.addEventListener('DOMContentLoaded', function(){
    const container = document.getElementById('tags_container');
    const input = document.createElement('input');
    input.id = 'tag-input';
    input.className = 'input';
    input.placeholder = 'Type a tag, then press Enter';   // no name: the typed text itself is not submitted
    const list = document.createElement('ul');
    list.setAttribute('name', 'tags_list');

    function addTag(text) {
        text = text.trim();
        if (!text) return;
        const li = document.createElement('li');
        li.textContent = text + ' ';

        const hidden = document.createElement('input');   // this is what gets submitted
        hidden.type = 'hidden';
        hidden.name = 'tag';
        hidden.value = text;

        const remove = document.createElement('button');
        remove.type = 'button';
        remove.textContent = '×';
        remove.setAttribute('aria-label', 'Remove tag ' + text);
        remove.addEventListener('click', () => li.remove());

        li.append(hidden, remove);
        list.appendChild(li);
    }

    input.addEventListener('keydown', e => {
        if (e.key === 'Enter' && input.value.trim()) {
            e.preventDefault();
            addTag(input.value);
            input.value = '';
        }
    });

    // tags already saved for this letter (rendered by details.html)
    JSON.parse(container.dataset.tags || '[]').forEach(addTag);

    container.append(input, list);
})

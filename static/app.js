// Dark Mode Toggle
function initDarkMode() {
    const darkModeToggle = document.getElementById('darkModeToggle');
    const htmlElement = document.documentElement;

    // Check for saved preference
    const savedTheme = localStorage.getItem('theme') || 'light';
    htmlElement.setAttribute('data-theme', savedTheme);

    if (darkModeToggle) {
        darkModeToggle.checked = savedTheme === 'dark';

        darkModeToggle.addEventListener('change', function () {
            const newTheme = this.checked ? 'dark' : 'light';
            htmlElement.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
        });
    }
}

// Autosave functionality
let autosaveTimer;
let lastSavedContent = '';

function initAutosave(noteId = null) {
    const titleInput = document.getElementById('title');
    const contentEditor = window.quill; // Quill editor instance

    if (!titleInput || !contentEditor) return;

    // Get initial content
    lastSavedContent = JSON.stringify({
        title: titleInput.value,
        content: contentEditor.getText()
    });

    // Autosave on content change
    function triggerAutosave() {
        clearTimeout(autosaveTimer);

        autosaveTimer = setTimeout(() => {
            const currentContent = JSON.stringify({
                title: titleInput.value,
                content: contentEditor.getText()
            });

            // Only save if content changed
            if (currentContent !== lastSavedContent && titleInput.value.trim() && contentEditor.getText().trim()) {
                saveNote(noteId);
                lastSavedContent = currentContent;
            }
        }, 2000); // Save 2 seconds after user stops typing
    }

    // Listen to changes
    titleInput.addEventListener('input', triggerAutosave);
    contentEditor.on('text-change', triggerAutosave);
}

function saveNote(noteId) {
    const statusIndicator = document.getElementById('saveStatus');

    if (statusIndicator) {
        statusIndicator.textContent = 'Saving...';
        statusIndicator.className = 'save-status saving';
    }

    // Simulate save (in real app, this would be an AJAX call)
    setTimeout(() => {
        if (statusIndicator) {
            statusIndicator.textContent = 'Saved ✓';
            statusIndicator.className = 'save-status saved';

            setTimeout(() => {
                statusIndicator.textContent = '';
                statusIndicator.className = 'save-status';
            }, 2000);
        }
    }, 500);
}

// Color Picker functionality
function initColorPicker(noteId) {
    const colorOptions = document.querySelectorAll('.color-option');
    const colorInput = document.getElementById('noteColor');

    colorOptions.forEach(option => {
        option.addEventListener('click', function () {
            const color = this.dataset.color;

            // Update visual selection
            colorOptions.forEach(opt => opt.classList.remove('selected'));
            this.classList.add('selected');

            // Update hidden input
            if (colorInput) {
                colorInput.value = color;
            }

            // If editing existing note, update via AJAX
            if (noteId) {
                updateNoteColor(noteId, color);
            }
        });
    });
}

function updateNoteColor(noteId, color) {
    fetch(`/update_color/${noteId}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ color: color })
    })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                console.log('Color updated successfully');
            }
        })
        .catch(error => console.error('Error updating color:', error));
}

// Export functionality
function exportNote(noteId, format) {
    window.location.href = `/export/${noteId}/${format}`;
}

// Grid/List View Toggle
function initViewToggle() {
    const viewToggle = document.getElementById('viewToggle');
    const notesGrid = document.querySelector('.notes-grid');

    if (!viewToggle || !notesGrid) return;

    // Load saved view preference
    const savedView = localStorage.getItem('notesView') || 'grid';
    notesGrid.classList.add(savedView === 'list' ? 'list-view' : 'grid-view');
    viewToggle.checked = savedView === 'list';

    viewToggle.addEventListener('change', function () {
        const newView = this.checked ? 'list' : 'grid';

        notesGrid.classList.remove('grid-view', 'list-view');
        notesGrid.classList.add(newView === 'list' ? 'list-view' : 'grid-view');

        localStorage.setItem('notesView', newView);
    });
}

// Drag and Drop for Notes
function initDragAndDrop() {
    const noteCards = document.querySelectorAll('.note-card');

    noteCards.forEach(card => {
        card.setAttribute('draggable', 'true');

        card.addEventListener('dragstart', function (e) {
            this.classList.add('dragging');
            e.dataTransfer.effectAllowed = 'move';
            e.dataTransfer.setData('text/html', this.innerHTML);
        });

        card.addEventListener('dragend', function () {
            this.classList.remove('dragging');
        });

        card.addEventListener('dragover', function (e) {
            e.preventDefault();
            const dragging = document.querySelector('.dragging');
            const afterElement = getDragAfterElement(this.parentElement, e.clientY);

            if (afterElement == null) {
                this.parentElement.appendChild(dragging);
            } else {
                this.parentElement.insertBefore(dragging, afterElement);
            }
        });
    });
}

function getDragAfterElement(container, y) {
    const draggableElements = [...container.querySelectorAll('.note-card:not(.dragging)')];

    return draggableElements.reduce((closest, child) => {
        const box = child.getBoundingClientRect();
        const offset = y - box.top - box.height / 2;

        if (offset < 0 && offset > closest.offset) {
            return { offset: offset, element: child };
        } else {
            return closest;
        }
    }, { offset: Number.NEGATIVE_INFINITY }).element;
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function () {
    initDarkMode();
    initViewToggle();
    initDragAndDrop();
});

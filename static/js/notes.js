
const notesList = document.getElementById("notes-list");
const notesCount = document.getElementById("notes-count");
const searchInput = document.getElementById("search-notes");

let allNotes = [];

// Fetch saved notes
async function loadNotes() {
    try {
        const response = await fetch("/notes/history");
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Could not load notes");
        }

        allNotes = data.notes || [];
        displayNotes(allNotes);

    } catch (error) {
        notesList.textContent = error.message;
    }
}

// Display notes
function displayNotes(notes) {
    notesList.innerHTML = "";

    notesCount.textContent = `${notes.length} saved notes`;

    if (notes.length === 0) {
        notesList.textContent = "No notes found. Generate your first AI notes!";
        return;
    }

    notes.forEach(note => {
        const card = document.createElement("div");
        card.className = "note-card";

        const heading = document.createElement("h3");
        heading.textContent = note.original_text.slice(0, 65) +
            (note.original_text.length > 65 ? "..." : "");

        const date = document.createElement("p");
        date.className = "note-date";
        date.textContent = new Date(note.created_at).toLocaleDateString();

        const preview = document.createElement("p");
        preview.textContent = note.generated_notes.slice(0, 120) + "...";

        const actions = document.createElement("div");
        actions.className = "note-actions";

        const viewButton = document.createElement("button");
        viewButton.className = "view-btn";
        viewButton.textContent = "Read Notes";
        viewButton.addEventListener("click", () => openNote(note));

        const deleteButton = document.createElement("button");
        deleteButton.className = "delete-btn";
        deleteButton.textContent = "Delete";
        deleteButton.addEventListener("click", () => deleteNote(note.id));

        actions.append(viewButton, deleteButton);
        card.append(heading, date, preview, actions);
        notesList.appendChild(card);
    });
}

// Open complete note
function openNote(note) {
    document.getElementById("modal-title").textContent =
        note.original_text.slice(0, 65);

    document.getElementById("modal-date").textContent =
        new Date(note.created_at).toLocaleString();

    document.getElementById("modal-original").textContent =
        note.original_text;

    document.getElementById("modal-generated").textContent =
        note.generated_notes;

    document.getElementById("note-modal").style.display = "block";
}

// Close modal
document.getElementById("close-modal").addEventListener("click", () => {
    document.getElementById("note-modal").style.display = "none";
});

// Search notes
searchInput.addEventListener("input", () => {
    const searchTerm = searchInput.value.toLowerCase();

    const filteredNotes = allNotes.filter(note =>
        note.original_text.toLowerCase().includes(searchTerm) ||
        note.generated_notes.toLowerCase().includes(searchTerm)
    );

    displayNotes(filteredNotes);
});

// Delete note
async function deleteNote(noteId) {
    if (!confirm("Are you sure you want to delete this note?")) {
        return;
    }

    try {
        const response = await fetch(`/notes/${noteId}`, {
            method: "DELETE"
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Could not delete note");
        }

        allNotes = allNotes.filter(note => note.id !== noteId);
        displayNotes(allNotes);

    } catch (error) {
        alert(error.message);
    }
}

// Initial loading
loadNotes();

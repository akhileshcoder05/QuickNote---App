# Notes App 📝

A beautiful, modern notes application built with Flask and SQLite. Create, read, update, and delete your notes with a stunning dark-themed UI.

## ✨ Features

- **Full CRUD Operations**: Create, Read, Update, and Delete notes
- **Clean UI**: Modern dark theme with smooth animations and gradients
- **Responsive Design**: Works perfectly on desktop, tablet, and mobile
- **Auto-timestamps**: Each note automatically records creation time
- **SQLite Database**: Lightweight and portable database
- **Form Validation**: Client-side validation for better UX
- **Delete Confirmation**: Prevents accidental deletions

## 📁 Project Structure

```
notes-app/
│
├── app.py                  # Flask backend application
├── requirements.txt        # Python dependencies
├── notes.db               # SQLite database (auto-created)
│
├── static/
│   └── style.css          # CSS styles
│
└── templates/
    ├── index.html         # Homepage - list all notes
    ├── add_note.html      # Create new note form
    ├── edit_note.html     # Edit existing note form
    └── view_note.html     # View single note
```

## 🗄️ Database Schema

**Table: notes**
- `id` (INTEGER, PRIMARY KEY, AUTOINCREMENT)
- `title` (TEXT, NOT NULL)
- `content` (TEXT, NOT NULL)
- `created_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP)

## 🚀 Installation & Setup

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Run the Application

```bash
python app.py
```

The application will:
- Automatically create the SQLite database (`notes.db`)
- Initialize the database schema
- Start the Flask development server on `http://localhost:5000`

### Step 3: Open in Browser

Navigate to: **http://localhost:5000**

## 🎯 Usage

### Creating a Note
1. Click "Create New Note" button
2. Enter a title and content
3. Click "Save Note"

### Viewing a Note
1. Click "View" button on any note card
2. Read the full content
3. Use action buttons to edit or delete

### Editing a Note
1. Click "Edit" button on a note
2. Modify the title or content
3. Click "Update Note"

### Deleting a Note
1. Click "Delete" button on any note
2. Confirm the deletion in the popup
3. Note will be permanently removed

## 🛠️ API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List all notes |
| GET | `/add` | Show create note form |
| POST | `/add` | Create new note |
| GET | `/note/<id>` | View single note |
| GET | `/edit/<id>` | Show edit note form |
| POST | `/edit/<id>` | Update note |
| POST | `/delete/<id>` | Delete note |

## 🎨 Design Features

- **Dark Theme**: Easy on the eyes with a modern color palette
- **Gradient Accents**: Beautiful gradients for buttons and headers
- **Smooth Animations**: Hover effects and transitions
- **Responsive Grid**: Auto-adjusting layout for different screen sizes
- **Custom Scrollbar**: Styled scrollbar matching the theme
- **Empty State**: Helpful message when no notes exist

## 🔧 Configuration

To change the port or enable/disable debug mode, modify `app.py`:

```python
if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)  # Change port here
```

## 📝 Notes

- The database file (`notes.db`) will be created automatically on first run
- All notes are stored locally in the SQLite database
- The app runs in debug mode by default (disable for production)
- No authentication is implemented (single-user app)

## 🚨 Important

This is a development application. For production use:
- Set `debug=False` in `app.py`
- Add proper error handling
- Implement authentication if needed
- Use a production WSGI server (e.g., Gunicorn)
- Add input sanitization for security

## 💡 Future Enhancements

- Search functionality
- Tags/categories for notes
- Rich text editor
- Export notes to PDF/Markdown
- User authentication
- Cloud sync
- Dark/Light theme toggle

## 📄 License

Free to use and modify for personal and commercial projects.

---

**Enjoy organizing your thoughts! 📝✨**

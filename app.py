from flask import Flask, render_template, request, redirect, url_for, jsonify
from datetime import datetime
import sqlite3
import os

app = Flask(__name__)
DATABASE = 'notes.db'

def get_db_connection():
    """Create a database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database with the notes and tags tables"""
    conn = get_db_connection()
    
    # Notes table with rich text support
    conn.execute('''
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            html_content TEXT,
            color TEXT DEFAULT '#ffffff',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tags table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS tags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            color TEXT DEFAULT '#7a9b7f'
        )
    ''')
    
    # Note-Tags junction table (many-to-many)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS note_tags (
            note_id INTEGER,
            tag_id INTEGER,
            FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE,
            FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE,
            PRIMARY KEY (note_id, tag_id)
        )
    ''')
    
    # Insert default tags if they don't exist
    default_tags = [
        ('Work', '#6366f1'),
        ('Personal', '#10b981'),
        ('College', '#f59e0b'),
        ('Ideas', '#8b5cf6'),
        ('Important', '#ef4444')
    ]
    
    for tag_name, tag_color in default_tags:
        conn.execute('INSERT OR IGNORE INTO tags (name, color) VALUES (?, ?)', 
                    (tag_name, tag_color))
    
    # Activity logs table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS activity_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            note_id INTEGER,
            action TEXT NOT NULL,
            note_title TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE SET NULL
        )
    ''')
    
    conn.commit()
    conn.close()

def log_activity(note_id, action, note_title):
    """Log an activity"""
    conn = get_db_connection()
    conn.execute('INSERT INTO activity_logs (note_id, action, note_title) VALUES (?, ?, ?)',
                (note_id, action, note_title))
    conn.commit()
    conn.close()

@app.route('/')
def index():
    """Homepage - List all notes with search and tag filtering"""
    conn = get_db_connection()
    
    # Get search query and tag filter from URL parameters
    search_query = request.args.get('search', '')
    tag_filter = request.args.get('tag', '')
    
    # Build SQL query based on filters
    if search_query and tag_filter:
        notes = conn.execute('''
            SELECT DISTINCT n.* FROM notes n
            LEFT JOIN note_tags nt ON n.id = nt.note_id
            LEFT JOIN tags t ON nt.tag_id = t.id
            WHERE (n.title LIKE ? OR n.content LIKE ?) AND t.name = ?
            ORDER BY n.created_at DESC
        ''', (f'%{search_query}%', f'%{search_query}%', tag_filter)).fetchall()
    elif search_query:
        notes = conn.execute('''
            SELECT * FROM notes 
            WHERE title LIKE ? OR content LIKE ?
            ORDER BY created_at DESC
        ''', (f'%{search_query}%', f'%{search_query}%')).fetchall()
    elif tag_filter:
        notes = conn.execute('''
            SELECT DISTINCT n.* FROM notes n
            JOIN note_tags nt ON n.id = nt.note_id
            JOIN tags t ON nt.tag_id = t.id
            WHERE t.name = ?
            ORDER BY n.created_at DESC
        ''', (tag_filter,)).fetchall()
    else:
        notes = conn.execute('SELECT * FROM notes ORDER BY created_at DESC').fetchall()
    
    # Get all tags for the filter dropdown
    all_tags = conn.execute('SELECT * FROM tags ORDER BY name').fetchall()
    
    # Get tags for each note
    notes_with_tags = []
    for note in notes:
        note_tags = conn.execute('''
            SELECT t.* FROM tags t
            JOIN note_tags nt ON t.id = nt.tag_id
            WHERE nt.note_id = ?
        ''', (note['id'],)).fetchall()
        notes_with_tags.append({
            'note': note,
            'tags': note_tags
        })
    
    conn.close()
    return render_template('index.html', 
                         notes_with_tags=notes_with_tags, 
                         all_tags=all_tags,
                         search_query=search_query,
                         tag_filter=tag_filter)

@app.route('/add', methods=['GET', 'POST'])
def add_note():
    """Add a new note with rich text and tags"""
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        html_content = request.form.get('html_content', '')
        selected_tags = request.form.getlist('tags')
        color = request.form.get('color', '#ffffff')
        
        if title and content:
            conn = get_db_connection()
            cursor = conn.execute('INSERT INTO notes (title, content, html_content, color) VALUES (?, ?, ?, ?)',
                        (title, content, html_content, color))
            note_id = cursor.lastrowid
            
            # Add tags to the note
            for tag_id in selected_tags:
                conn.execute('INSERT INTO note_tags (note_id, tag_id) VALUES (?, ?)',
                           (note_id, tag_id))
            
            conn.commit()
            conn.close()
            
            # Log activity
            log_activity(note_id, 'created', title)
            
            return redirect(url_for('index'))
    
    # Get all tags for the form
    conn = get_db_connection()
    all_tags = conn.execute('SELECT * FROM tags ORDER BY name').fetchall()
    conn.close()
    
    return render_template('add_note.html', all_tags=all_tags)

@app.route('/note/<int:id>')
def view_note(id):
    """View a single note with tags"""
    conn = get_db_connection()
    note = conn.execute('SELECT * FROM notes WHERE id = ?', (id,)).fetchone()
    
    if note is None:
        conn.close()
        return redirect(url_for('index'))
    
    # Get tags for this note
    note_tags = conn.execute('''
        SELECT t.* FROM tags t
        JOIN note_tags nt ON t.id = nt.tag_id
        WHERE nt.note_id = ?
    ''', (id,)).fetchall()
    
    conn.close()
    return render_template('view_note.html', note=note, note_tags=note_tags)

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_note(id):
    """Edit an existing note with rich text and tags"""
    conn = get_db_connection()
    note = conn.execute('SELECT * FROM notes WHERE id = ?', (id,)).fetchone()
    
    if note is None:
        conn.close()
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        html_content = request.form.get('html_content', '')
        selected_tags = request.form.getlist('tags')
        color = request.form.get('color', note['color'] if note['color'] else '#ffffff')
        
        if title and content:
            conn.execute('UPDATE notes SET title = ?, content = ?, html_content = ?, color = ? WHERE id = ?',
                        (title, content, html_content, color, id))
            
            # Update tags - remove old ones and add new ones
            conn.execute('DELETE FROM note_tags WHERE note_id = ?', (id,))
            for tag_id in selected_tags:
                conn.execute('INSERT INTO note_tags (note_id, tag_id) VALUES (?, ?)',
                           (id, tag_id))
            
            conn.commit()
            conn.close()
            
            # Log activity
            log_activity(id, 'edited', title)
            
            return redirect(url_for('view_note', id=id))
    
    # Get all tags and note's current tags
    all_tags = conn.execute('SELECT * FROM tags ORDER BY name').fetchall()
    note_tags = conn.execute('''
        SELECT t.id FROM tags t
        JOIN note_tags nt ON t.id = nt.tag_id
        WHERE nt.note_id = ?
    ''', (id,)).fetchall()
    note_tag_ids = [tag['id'] for tag in note_tags]
    
    conn.close()
    return render_template('edit_note.html', note=note, all_tags=all_tags, note_tag_ids=note_tag_ids)

@app.route('/delete/<int:id>', methods=['POST'])
def delete_note(id):
    """Delete a note"""
    conn = get_db_connection()
    note = conn.execute('SELECT title FROM notes WHERE id = ?', (id,)).fetchone()
    note_title = note['title'] if note else 'Unknown'
    
    conn.execute('DELETE FROM notes WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    # Log activity
    log_activity(id, 'deleted', note_title)
    
    return redirect(url_for('index'))

@app.route('/activity')
def activity_log():
    """View activity log"""
    conn = get_db_connection()
    logs = conn.execute('SELECT * FROM activity_logs ORDER BY timestamp DESC LIMIT 50').fetchall()
    conn.close()
    return render_template('activity.html', logs=logs)

@app.route('/export/<int:id>/<format>')
def export_note(id, format):
    """Export note to PDF or Markdown"""
    from flask import make_response
    import re
    
    conn = get_db_connection()
    note = conn.execute('SELECT * FROM notes WHERE id = ?', (id,)).fetchone()
    conn.close()
    
    if note is None:
        return redirect(url_for('index'))
    
    if format == 'markdown':
        # Convert HTML to Markdown (simple conversion)
        content = note['html_content'] if note['html_content'] else note['content']
        
        # Simple HTML to Markdown conversion
        content = re.sub(r'<h1>(.*?)</h1>', r'# \1\n', content)
        content = re.sub(r'<h2>(.*?)</h2>', r'## \1\n', content)
        content = re.sub(r'<h3>(.*?)</h3>', r'### \1\n', content)
        content = re.sub(r'<strong>(.*?)</strong>', r'**\1**', content)
        content = re.sub(r'<em>(.*?)</em>', r'*\1*', content)
        content = re.sub(r'<u>(.*?)</u>', r'__\1__', content)
        content = re.sub(r'<li>(.*?)</li>', r'- \1\n', content)
        content = re.sub(r'<[^>]+>', '', content)  # Remove remaining HTML tags
        
        markdown_content = f"# {note['title']}\n\n{content}\n\n---\n*Created: {note['created_at']}*"
        
        response = make_response(markdown_content)
        response.headers['Content-Type'] = 'text/markdown'
        response.headers['Content-Disposition'] = f'attachment; filename="{note["title"]}.md"'
        return response
    
    elif format == 'txt':
        txt_content = f"{note['title']}\n{'='*len(note['title'])}\n\n{note['content']}\n\n---\nCreated: {note['created_at']}"
        
        response = make_response(txt_content)
        response.headers['Content-Type'] = 'text/plain'
        response.headers['Content-Disposition'] = f'attachment; filename="{note["title"]}.txt"'
        return response
    
    return redirect(url_for('view_note', id=id))

@app.route('/export-pdf/<int:note_id>')
def export_pdf(note_id):
    """Export note to PDF"""
    from xhtml2pdf import pisa
    from io import BytesIO
    
    conn = get_db_connection()
    note = conn.execute('SELECT * FROM notes WHERE id = ?', (note_id,)).fetchone()
    conn.close()
    
    if note is None:
        return jsonify({'error': 'Note not found'}), 404
        
    # Prepare HTML content for PDF
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            @page {{
                size: A4;
                margin: 1in;
            }}
            body {{
                font-family: Helvetica, Arial, sans-serif;
                line-height: 1.6;
                color: #333;
            }}
            .header {{
                margin-bottom: 30px;
                border-bottom: 2px solid #58A6FF;
                padding-bottom: 10px;
            }}
            h1 {{
                font-size: 24px;
                color: #000;
                margin: 0 0 10px 0;
            }}
            .meta {{
                font-size: 10px;
                color: #666;
            }}
            .content {{
                font-size: 12px;
            }}
            /* Rich text styling */
            strong {{ color: #000; }}
            pre {{ 
                background-color: #f5f5f5; 
                padding: 10px; 
                border-radius: 4px;
                font-family: Courier, monospace;
            }}
            blockquote {{
                border-left: 4px solid #ccc;
                padding-left: 10px;
                color: #555;
                margin-left: 0;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>{note['title']}</h1>
            <div class="meta">
                Created: {note['created_at']}<br>
                ID: #{note['id']}
            </div>
        </div>
        <div class="content">
            {note['html_content'] if note['html_content'] else note['content']}
        </div>
    </body>
    </html>
    """
    
    # Generate PDF
    pdf_buffer = BytesIO()
    pisa_status = pisa.CreatePDF(html_content, dest=pdf_buffer)
    
    if pisa_status.err:
        return jsonify({'error': 'PDF generation failed'}), 500
        
    pdf_buffer.seek(0)
    
    from flask import send_file
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=f"note_{note_id}.pdf",
        mimetype='application/pdf'
    )

@app.route('/update_color/<int:id>', methods=['POST'])
def update_color(id):
    """Update note color via AJAX"""
    from flask import jsonify
    
    color = request.json.get('color', '#ffffff')
    
    conn = get_db_connection()
    conn.execute('UPDATE notes SET color = ? WHERE id = ?', (color, id))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'color': color})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)


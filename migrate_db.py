import sqlite3

def migrate():
    conn = sqlite3.connect('notes.db')
    cursor = conn.cursor()
    
    # Get existing columns
    cursor.execute('PRAGMA table_info(notes)')
    columns = [row[1] for row in cursor.fetchall()]
    
    # Add html_content if missing
    if 'html_content' not in columns:
        print("Adding html_content column...")
        cursor.execute('ALTER TABLE notes ADD COLUMN html_content TEXT')
        
    # Add color if missing
    if 'color' not in columns:
        print("Adding color column...")
        cursor.execute("ALTER TABLE notes ADD COLUMN color TEXT DEFAULT '#ffffff'")
        
    conn.commit()
    conn.close()
    print("Migration complete!")

if __name__ == '__main__':
    migrate()

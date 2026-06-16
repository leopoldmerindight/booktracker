import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

DB_PATH = 'database.db'

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

class UserModel:
    @staticmethod
    def create_user(email, password):
        hashed_password = generate_password_hash(password)
        try:
            conn = get_db_connection()
            conn.execute('INSERT INTO users (email, password) VALUES (?, ?)', (email, hashed_password))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        finally:
            conn.close()

    @staticmethod
    def authenticate(email, password):
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        conn.close()
        if user and check_password_hash(user['password'], password):
            return user
        return None

class BookModel:
    @staticmethod
    def add_to_reading_list(user_id, google_book_id, title, authors, published_date, page_count, image_url):
        conn = get_db_connection()
        try:
            conn.execute('''
                INSERT INTO user_books (user_id, google_book_id, title, authors, published_date, page_count, image_url)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, google_book_id, title, authors, published_date, page_count, image_url))
            conn.commit()
        except sqlite3.IntegrityError:
            pass 
        finally:
            conn.close()

    @staticmethod
    def get_user_books(user_id):
        conn = get_db_connection()
        books = conn.execute('SELECT * FROM user_books WHERE user_id = ?', (user_id,)).fetchall()
        conn.close()
        return books

    @staticmethod
    def update_progress(user_id, google_book_id, current_page):
        conn = get_db_connection()
        conn.execute('''
            UPDATE user_books SET current_page = ? WHERE user_id = ? AND google_book_id = ?
        ''', (current_page, user_id, google_book_id))
        conn.commit()
        conn.close()

    @staticmethod
    def is_book_saved(user_id, google_book_id):
        conn = get_db_connection()
        saved = conn.execute('SELECT 1 FROM user_books WHERE user_id = ? AND google_book_id = ?', 
                             (user_id, google_book_id)).fetchone()
        conn.close()
        return saved is not None
    
    @staticmethod
    def remove_from_reading_list(user_id, google_book_id):
        conn = get_db_connection()
        conn.execute('DELETE FROM user_books WHERE user_id = ? AND google_book_id = ?', 
                     (user_id, google_book_id))
        
     
        conn.execute('DELETE FROM comments WHERE user_id = ? AND google_book_id = ?', 
                     (user_id, google_book_id))
        
        conn.commit()
        conn.close()

class CommentModel:
    @staticmethod
    def add_comment(user_id, google_book_id, comment_text):
        conn = get_db_connection()
        conn.execute('INSERT INTO comments (user_id, google_book_id, comment_text) VALUES (?, ?, ?)',
                     (user_id, google_book_id, comment_text))
        conn.commit()
        conn.close()

    @staticmethod
    def get_comments(user_id, google_book_id):
        conn = get_db_connection()
       
        comments = conn.execute('''
            SELECT * FROM comments 
            WHERE user_id = ? AND google_book_id = ? 
            ORDER BY timestamp DESC
        ''', (user_id, google_book_id)).fetchall()
        conn.close()
        return comments
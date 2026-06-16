DROP TABLE IF EXISTS comments;
DROP TABLE IF EXISTS user_books;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
);

CREATE TABLE user_books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    google_book_id TEXT NOT NULL,
    title TEXT NOT NULL,
    authors TEXT,
    published_date TEXT,
    page_count INTEGER,
    current_page INTEGER DEFAULT 0,
    image_url TEXT, 
    FOREIGN KEY (user_id) REFERENCES users (id),
    UNIQUE(user_id, google_book_id)
);

CREATE TABLE comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    google_book_id TEXT NOT NULL,
    comment_text TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);
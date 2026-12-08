'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

# Written in SQLite syntax; the PostgreSQL backend translates it when it creates the tables.
SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    username TEXT PRIMARY KEY,
    password_salt TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS garments (
    garment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    category TEXT NOT NULL,
    garment_type TEXT NOT NULL,
    color TEXT NOT NULL,
    pattern TEXT NOT NULL,
    material TEXT NOT NULL,
    warmth INTEGER NOT NULL,
    formality INTEGER NOT NULL,
    image_path TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS interactions (
    interaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    garment_ids TEXT NOT NULL,
    occasion TEXT NOT NULL,
    temperature REAL NOT NULL,
    action TEXT NOT NULL,
    reward REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS preferences (
    user_id TEXT NOT NULL,
    feature TEXT NOT NULL,
    weight REAL NOT NULL,
    PRIMARY KEY (user_id, feature)
);
CREATE TABLE IF NOT EXISTS images (
    image_key TEXT PRIMARY KEY,
    image_data BLOB NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

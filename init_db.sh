#!/usr/bin/env zsh 
set -euo pipefail

DB_PATH="app.db"

sqlite3 "$DB_PATH" <<'SQL'

# DROP TABLE categories;
# DROP TABLE expenses;

CREATE TABLE IF NOT EXISTS categories (
    id TEXT NOT NULL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE CHECK (length(name)<30),
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    is_deleted INTEGER NOT NULL DEFAULT 0 CHECK (is_deleted IN (0, 1))
);

PRAGMA table_info(categories);

CREATE TABLE IF NOT EXISTS expenses (
    id TEXT NOT NULL PRIMARY KEY,
    amount INTEGER NOT NULL CHECK (typeof(amount)='integer' AND amount>0),
    description TEXT NOT NULL CHECK (length(description)<=100),
    spent_on TEXT DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    category_id TEXT REFERENCES categories(id) ON DELETE SET NULL ON UPDATE CASCADE, 
    is_deleted INTEGER NOT NULL DEFAULT 0 CHECK (is_deleted IN (0, 1))
);

PRAGMA table_info(expenses);

PRAGMA foreign_key_list(expenses);

SELECT * FROM categories;
SELECT * FROM expenses;

SQL
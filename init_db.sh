#!/bin/sh
set -eu

DB_PATH="${DB_PATH:-/data/app.db}"
mkdir -p "$(dirname "$DB_PATH")"

sqlite3 "$DB_PATH" <<'SQL'
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS categories (
    id TEXT NOT NULL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE CHECK (length(name)<30),
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    is_deleted INTEGER NOT NULL DEFAULT 0 CHECK (is_deleted IN (0, 1))
);

CREATE TABLE IF NOT EXISTS expenses (
    id TEXT NOT NULL PRIMARY KEY,
    amount INTEGER NOT NULL CHECK (typeof(amount)='integer' AND amount>0),
    description TEXT NOT NULL CHECK (length(description)<=100),
    spent_on TEXT DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    category_id TEXT REFERENCES categories(id) ON DELETE SET NULL ON UPDATE CASCADE,
    is_deleted INTEGER NOT NULL DEFAULT 0 CHECK (is_deleted IN (0, 1))
);
SQL
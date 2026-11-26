#!/usr/bin/env zsh
set -euo pipefail

DB_PATH="app.db"

new_uuid() {
    uuidgen | tr '[:upper:]' '[:lower:]'
}

cat_work_id="$(new_uuid)"
cat_food_id="$(new_uuid)"
cat_tools_id="$(new_uuid)"

exp_1_id="$(new_uuid)"
exp_2_id="$(new_uuid)"
exp_3_id="$(new_uuid)"
exp_4_id="$(new_uuid)"

sqlite3 "$DB_PATH" <<SQL
PRAGMA foreign_keys = ON;

INSERT OR IGNORE INTO categories (id, name, is_deleted) VALUES
    ('$cat_work_id', 'Work', 0),
    ('$cat_food_id', 'Food & Dining', 0),
    ('$cat_tools_id', 'Developer Tools', 0);

INSERT OR IGNORE INTO expenses (id, amount, description, spent_on, category_id, is_deleted) VALUES
    ('$exp_1_id', 1200, 'Mechanical keyboard switch puller', '2026-11-20', '$cat_tools_id', 0),
    ('$exp_2_id', 450, 'Lunch with team', '2026-11-25', '$cat_food_id', 0),
    ('$exp_3_id', 2500, 'Annual domain renewal', (date('now')), '$cat_work_id', 0),
    ('$exp_4_id', 300, 'Uncategorized notebook', '2026-11-26', NULL, 0);

.headers on
.mode table
SELECT id, name, is_deleted, created_at FROM categories;
SELECT id, amount, description, spent_on, category_id, is_deleted FROM expenses;
SQL

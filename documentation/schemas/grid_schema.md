# Schema of grid.db

Written by `document_databases.py` on 2026-12-30. Do not edit: it is written afresh each time.

- **What it holds:** A database of the grid experiment (grid_eval_test), kept apart from the program.
- **File:** `word_atlas/grid_eval_test/grid.db` (inside the program folders)
- **Size:** 83.0 MB, last changed 2026-11-13 13:48
- **Written by:** the scripts of grid_eval_test
- **Needed by:** the experiment only
- **In git:** no

5 tables, 17 columns (0 with a note on their meaning), 3 indexes, 0 views.

## Tables

| Table | Rows | Columns | What it holds |
|---|---:|---:|---|
| `chapters` | 929 | 5 |  |
| `fingerprints` | 106,948 | 3 |  |
| `pairs` | 861,082 | 4 |  |
| `roots` | 8,091 | 3 |  |
| `settings` | 6 | 2 |  |

## Table `chapters`

929 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `id` | INTEGER | key |  |
| `book` | TEXT |  |  |
| `chapter` | INTEGER |  |  |
| `label` | TEXT |  |  |
| `mean_score` | REAL |  |  |

Indexes: `idx_chapters_label`.

```sql
CREATE TABLE chapters     (id INTEGER PRIMARY KEY, book TEXT, chapter INTEGER,
                               label TEXT, mean_score REAL)
```

## Table `fingerprints`

106,948 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `chapter_id` | INTEGER | key |  |
| `root` | TEXT | key |  |
| `weight` | REAL |  |  |

```sql
CREATE TABLE fingerprints (chapter_id INTEGER, root TEXT, weight REAL,
                               PRIMARY KEY (chapter_id, root))
```

## Table `pairs`

861,082 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `a` | INTEGER | key |  |
| `b` | INTEGER | key |  |
| `score` | REAL |  |  |
| `adjusted` | REAL |  |  |

Indexes: `idx_pairs_a_adjusted`, `idx_pairs_a_score`.

```sql
CREATE TABLE pairs        (a INTEGER, b INTEGER, score REAL, adjusted REAL,
                               PRIMARY KEY (a, b))
```

## Table `roots`

8,091 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `root` | TEXT | key |  |
| `gloss` | TEXT |  |  |
| `chapters_holding` | INTEGER |  |  |

```sql
CREATE TABLE roots        (root TEXT PRIMARY KEY, gloss TEXT, chapters_holding INTEGER)
```

## Table `settings`

6 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `key` | TEXT | key |  |
| `value` | TEXT |  |  |

```sql
CREATE TABLE settings     (key TEXT PRIMARY KEY, value TEXT)
```

# Schema of results.db

Written by `document_databases.py` on 2026-12-15. Do not edit: it is written afresh each time.

- **What it holds:** An earlier results.db, kept so that runs can be compared with the newest.
- **File:** `word_atlas/reports/history13/results.db` (inside the program folders)
- **Size:** 857.5 MB, last changed 2026-10-08 16:53
- **Written by:** atlas_results.py
- **Needed by:** Word Atlas (optional)
- **In git:** no, built

6 tables, 32 columns (0 with a note on their meaning), 4 indexes, 0 views.

## Tables

| Table | Rows | Columns | What it holds |
|---|---:|---:|---|
| `cells` | 8,762,583 | 6 |  |
| `footers` | 53,605 | 3 |  |
| `pages` | 6,573 | 6 |  |
| `refs` | 2,514,364 | 3 |  |
| `runs` | 3 | 5 |  |
| `sections` | 73,752 | 9 |  |

## Table `cells`

8,762,583 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `section_id` | INTEGER | key |  |
| `row` | INTEGER | key |  |
| `col` | INTEGER | key |  |
| `column` | TEXT |  |  |
| `value` | TEXT |  |  |
| `number` | REAL |  |  |

Indexes: `idx_cells_section`.

```sql
CREATE TABLE cells (
    section_id  INTEGER NOT NULL REFERENCES sections(section_id),
    row         INTEGER NOT NULL,
    col         INTEGER NOT NULL,
    column      TEXT NOT NULL,
    value       TEXT NOT NULL,           -- the cell as the page prints it
    number      REAL,                    -- the cell as a number, when it is one
    PRIMARY KEY (section_id, row, col)
)
```

## Table `footers`

53,605 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `section_id` | INTEGER |  |  |
| `position` | INTEGER |  |  |
| `text` | TEXT |  |  |

```sql
CREATE TABLE footers (
    section_id  INTEGER NOT NULL REFERENCES sections(section_id),
    position    INTEGER NOT NULL,
    text        TEXT NOT NULL
)
```

## Table `pages`

6,573 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `page_id` | INTEGER | key |  |
| `run_id` | INTEGER |  |  |
| `name` | TEXT |  |  |
| `title` | TEXT |  |  |
| `kind` | TEXT |  |  |
| `notes` | TEXT |  |  |

Indexes: `idx_pages_run`.

```sql
CREATE TABLE pages (
    page_id     INTEGER PRIMARY KEY,
    run_id      INTEGER NOT NULL REFERENCES runs(run_id),
    name        TEXT NOT NULL,           -- the report's file-safe name
    title       TEXT NOT NULL,
    kind        TEXT NOT NULL,           -- Book, Chapter, Section, Passage, Word, Kin, Testament, Compare
    notes       TEXT NOT NULL DEFAULT ''
)
```

## Table `refs`

2,514,364 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `section_id` | INTEGER |  |  |
| `row` | INTEGER |  |  |
| `reference` | TEXT |  |  |

Indexes: `idx_refs_section`.

```sql
CREATE TABLE refs (
    section_id  INTEGER NOT NULL REFERENCES sections(section_id),
    row         INTEGER NOT NULL,
    reference   TEXT NOT NULL            -- a verse behind the row, as the page keeps it for the click
)
```

## Table `runs`

3 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `run_id` | INTEGER | key |  |
| `version` | TEXT |  |  |
| `build` | TEXT |  |  |
| `started` | TEXT |  |  |
| `note` | TEXT |  |  |

```sql
CREATE TABLE runs (
    run_id      INTEGER PRIMARY KEY,
    version     TEXT NOT NULL,           -- the program version
    build       TEXT NOT NULL,           -- the atlas's build line
    started     TEXT NOT NULL,           -- when the run began
    note        TEXT NOT NULL DEFAULT ''
)
```

## Table `sections`

73,752 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `section_id` | INTEGER | key |  |
| `page_id` | INTEGER |  |  |
| `position` | INTEGER |  |  |
| `number` | TEXT |  |  |
| `title` | TEXT |  |  |
| `note` | TEXT |  |  |
| `kind` | TEXT |  |  |
| `columns` | TEXT |  |  |
| `n_rows` | INTEGER |  |  |

Indexes: `idx_sections_page`.

```sql
CREATE TABLE sections (
    section_id  INTEGER PRIMARY KEY,
    page_id     INTEGER NOT NULL REFERENCES pages(page_id),
    position    INTEGER NOT NULL,        -- the section's place on the page
    number      TEXT NOT NULL,           -- 1, 1a, 4e, 7.2d
    title       TEXT NOT NULL,
    note        TEXT NOT NULL DEFAULT '',
    kind        TEXT NOT NULL DEFAULT 'table',
    columns     TEXT NOT NULL,           -- the column names, tab-separated
    n_rows      INTEGER NOT NULL
)
```

# Schema of sefaria_links.db

Written by `document_databases.py` on 2026-12-15. Do not edit: it is written afresh each time.

- **What it holds:** Pairs of passages that Sefaria's library cites together.
- **File:** `word_atlas/sefaria_links.db` (inside the program folders)
- **Size:** 219.6 MB, last changed 2026-10-10 06:37
- **Written by:** sefaria_links.py
- **Needed by:** Word Atlas
- **In git:** no, built

3 tables, 28 columns (0 with a note on their meaning), 4 indexes, 0 views.

## Tables

| Table | Rows | Columns | What it holds |
|---|---:|---:|---|
| `files` | 13 | 3 |  |
| `links` | 1,208,738 | 15 |  |
| `pairs` | 527,162 | 10 |  |

## Table `files`

13 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `name` | TEXT |  |  |
| `rows_read` | INTEGER |  |  |
| `rows_kept` | INTEGER |  |  |

```sql
CREATE TABLE files (name TEXT, rows_read INTEGER, rows_kept INTEGER)
```

## Table `links`

1,208,738 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `ref1` | TEXT |  |  |
| `ref2` | TEXT |  |  |
| `type` | TEXT |  |  |
| `cat1` | TEXT |  |  |
| `cat2` | TEXT |  |  |
| `book1` | TEXT |  |  |
| `chapter1` | INTEGER |  |  |
| `verse1` | INTEGER |  |  |
| `end1` | INTEGER |  |  |
| `book2` | TEXT |  |  |
| `chapter2` | INTEGER |  |  |
| `verse2` | INTEGER |  |  |
| `end2` | INTEGER |  |  |
| `heb1` | TEXT |  |  |
| `heb2` | TEXT |  |  |

Indexes: `ix_l1`, `ix_l2`.

```sql
CREATE TABLE links (ref1 TEXT, ref2 TEXT, type TEXT, cat1 TEXT, cat2 TEXT,
                    book1 TEXT, chapter1 INTEGER, verse1 INTEGER, end1 INTEGER,
                    book2 TEXT, chapter2 INTEGER, verse2 INTEGER, end2 INTEGER,
                    heb1 TEXT, heb2 TEXT)
```

## Table `pairs`

527,162 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `book_a` | TEXT |  |  |
| `chapter_a` | INTEGER |  |  |
| `verse_a` | INTEGER |  |  |
| `book_b` | TEXT |  |  |
| `chapter_b` | INTEGER |  |  |
| `verse_b` | INTEGER |  |  |
| `direct` | INTEGER |  |  |
| `commentary` | INTEGER |  |  |
| `cocited` | INTEGER |  |  |
| `commentators` | TEXT |  |  |

Indexes: `ix_pa`, `ix_pb`.

```sql
CREATE TABLE pairs (book_a TEXT, chapter_a INTEGER, verse_a INTEGER, book_b TEXT, chapter_b INTEGER, verse_b INTEGER,
                    direct INTEGER, commentary INTEGER, cocited INTEGER, commentators TEXT)
```

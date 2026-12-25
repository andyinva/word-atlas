# Schema of cross_references.db

Written by `document_databases.py` on 2026-12-15. Do not edit: it is written afresh each time.

- **What it holds:** The OpenBible cross references between verses.
- **File:** `word_atlas/cross_references.db` (inside the program folders)
- **Size:** 12.8 MB, last changed 2026-10-12 16:33
- **Written by:** openbible_import.py
- **Needed by:** Word Atlas
- **In git:** no, imported

2 tables, 11 columns (0 with a note on their meaning), 0 indexes, 0 views.

## Tables

| Table | Rows | Columns | What it holds |
|---|---:|---:|---|
| `cross_references` | 344,799 | 9 |  |
| `meta_info` | 1 | 2 |  |

## Table `cross_references`

344,799 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `from_book` | TEXT |  |  |
| `from_chapter` | INT |  |  |
| `from_verse_start` | INT |  |  |
| `from_verse_end` | INT |  |  |
| `to_book` | TEXT |  |  |
| `to_chapter` | INT |  |  |
| `to_verse_start` | INT |  |  |
| `to_verse_end` | INT |  |  |
| `relevance_score` | INT |  |  |

```sql
CREATE TABLE cross_references(from_book TEXT, from_chapter INT, from_verse_start INT, from_verse_end INT, to_book TEXT, to_chapter INT, to_verse_start INT, to_verse_end INT, relevance_score INT)
```

## Table `meta_info`

1 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `key` | TEXT |  |  |
| `value` | TEXT |  |  |

```sql
CREATE TABLE meta_info (key TEXT, value TEXT)
```

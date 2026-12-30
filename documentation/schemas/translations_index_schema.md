# Schema of translations_index.db

Written by `document_databases.py` on 2026-12-30. Do not edit: it is written afresh each time.

- **What it holds:** An index of the English translations, for the translations layer.
- **File:** `word_atlas/translations_index.db` (inside the program folders)
- **Size:** 44.0 MB, last changed 2026-10-10 17:12
- **Written by:** atlas_translations.py
- **Needed by:** Word Atlas
- **In git:** no, built

7 tables, 23 columns (0 with a note on their meaning), 2 indexes, 0 views.

## Tables

| Table | Rows | Columns | What it holds |
|---|---:|---:|---|
| `built` | 4 | 2 |  |
| `coverage` | 1,742 | 3 |  |
| `probe_count` | 69,218 | 3 |  |
| `probe_place` | 215,006 | 3 |  |
| `rare` | 346,476 | 3 |  |
| `roots` | 81,407 | 2 |  |
| `translations` | 33 | 7 |  |

## Table `built`

4 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `key` | TEXT | key |  |
| `value` | TEXT |  |  |

```sql
CREATE TABLE built (key TEXT PRIMARY KEY, value TEXT)
```

## Table `coverage`

1,742 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `tid` | INTEGER |  |  |
| `book` | TEXT |  |  |
| `verses` | INTEGER |  |  |

```sql
CREATE TABLE coverage (tid INTEGER, book TEXT, verses INTEGER)
```

## Table `probe_count`

69,218 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `tid` | INTEGER |  |  |
| `phrase` | TEXT |  |  |
| `verses` | INTEGER |  |  |

```sql
CREATE TABLE probe_count (tid INTEGER, phrase TEXT, verses INTEGER)
```

## Table `probe_place`

215,006 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `tid` | INTEGER |  |  |
| `phrase` | TEXT |  |  |
| `reference` | TEXT |  |  |

Indexes: `ix_probe`.

```sql
CREATE TABLE probe_place (tid INTEGER, phrase TEXT, reference TEXT)
```

## Table `rare`

346,476 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `tid` | INTEGER |  |  |
| `phrase` | TEXT |  |  |
| `reference` | TEXT |  |  |

Indexes: `ix_rare`.

```sql
CREATE TABLE rare (tid INTEGER, phrase TEXT, reference TEXT)
```

## Table `roots`

81,407 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `word` | TEXT | key |  |
| `root` | TEXT |  |  |

```sql
CREATE TABLE roots (word TEXT PRIMARY KEY, root TEXT)
```

## Table `translations`

33 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `tid` | INTEGER | key |  |
| `abbreviation` | TEXT |  |  |
| `name` | TEXT |  |  |
| `year` | INTEGER |  |  |
| `verses` | INTEGER |  |  |
| `identity` | REAL |  |  |
| `family` | TEXT |  |  |

```sql
CREATE TABLE translations (tid INTEGER PRIMARY KEY, abbreviation TEXT, name TEXT, year INTEGER,
                           verses INTEGER, identity REAL, family TEXT)
```

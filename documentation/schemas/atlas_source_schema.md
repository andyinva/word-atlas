# Schema of atlas_source.db

Written by `document_databases.py` on 2026-12-15. Do not edit: it is written afresh each time.

- **What it holds:** Word Atlas's own Bible text: the King James with its Strong's tags and the translations free of copyright, taken once out of Bible Search Lite's bibles.db.
- **File:** `word_atlas/atlas_source.db` (inside the program folders)
- **Size:** 188.5 MB, last changed 2026-10-12 18:06
- **Written by:** atlas_source.py make
- **Needed by:** Word Atlas (to build atlas.db)
- **In git:** no, built

6 tables, 26 columns (0 with a note on their meaning), 9 indexes, 0 views.

## Tables

| Table | Rows | Columns | What it holds |
|---|---:|---:|---|
| `books` | 66 | 5 |  |
| `source_info` | 13 | 2 |  |
| `translations` | 33 | 5 |  |
| `verse_strongs` | 351,804 | 6 |  |
| `verse_texts` | 799,620 | 4 |  |
| `verses` | 32,830 | 4 |  |

## Table `books`

66 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `id` | INTEGER | key |  |
| `name` | TEXT |  |  |
| `abbreviation` | TEXT |  |  |
| `testament` | TEXT |  |  |
| `order_index` | INTEGER |  |  |

Indexes: `idx_books_abbr`.

```sql
CREATE TABLE books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                abbreviation TEXT NOT NULL,
                testament TEXT NOT NULL CHECK (testament IN ('Old', 'New')),
                order_index INTEGER NOT NULL UNIQUE
            )
```

## Table `source_info`

13 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `key` | TEXT | key |  |
| `value` | TEXT |  |  |

```sql
CREATE TABLE source_info (key TEXT PRIMARY KEY, value TEXT)
```

## Table `translations`

33 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `id` | INTEGER | key |  |
| `name` | TEXT |  |  |
| `abbreviation` | TEXT |  |  |
| `description` | TEXT |  |  |
| `created_date` | TIMESTAMP |  |  |

Indexes: `idx_translations_abbr`.

```sql
CREATE TABLE translations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                abbreviation TEXT NOT NULL UNIQUE,
                description TEXT,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
```

## Table `verse_strongs`

351,804 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `id` | INTEGER | key |  |
| `verse_id` | INTEGER |  |  |
| `word_position` | INTEGER |  |  |
| `strongs_number` | TEXT |  |  |
| `morphology` | TEXT |  |  |
| `word_text` | TEXT |  |  |

Indexes: `idx_strongs_number`, `idx_strongs_verse`, `idx_strongs_word`.

```sql
CREATE TABLE verse_strongs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            verse_id INTEGER NOT NULL,
            word_position INTEGER NOT NULL,
            strongs_number TEXT NOT NULL,
            morphology TEXT,
            word_text TEXT,
            FOREIGN KEY (verse_id) REFERENCES verses(id)
        )
```

## Table `verse_texts`

799,620 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `id` | INTEGER | key |  |
| `verse_id` | INTEGER |  |  |
| `translation_id` | INTEGER |  |  |
| `text` | TEXT |  |  |

Indexes: `idx_verse_texts_composite`, `idx_verse_texts_translation`, `idx_verse_texts_verse`.

```sql
CREATE TABLE verse_texts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                verse_id INTEGER NOT NULL,
                translation_id INTEGER NOT NULL,
                text TEXT NOT NULL,
                FOREIGN KEY (verse_id) REFERENCES verses(id),
                FOREIGN KEY (translation_id) REFERENCES translations(id),
                UNIQUE(verse_id, translation_id)
            )
```

## Table `verses`

32,830 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `id` | INTEGER | key |  |
| `book_id` | INTEGER |  |  |
| `chapter` | INTEGER |  |  |
| `verse_number` | INTEGER |  |  |

Indexes: `idx_verses_book_chapter`.

```sql
CREATE TABLE verses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER NOT NULL,
                chapter INTEGER NOT NULL,
                verse_number INTEGER NOT NULL,
                FOREIGN KEY (book_id) REFERENCES books(id),
                UNIQUE(book_id, chapter, verse_number)
            )
```

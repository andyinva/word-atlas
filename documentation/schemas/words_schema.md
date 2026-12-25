# Schema of words.db

Written by `document_databases.py` on 2026-12-15. Do not edit: it is written afresh each time.

- **What it holds:** The word map's word table: one row for every Hebrew word of the Old Testament with its family.
- **File:** `word_atlas/word_map/words.db` (inside the program folders)
- **Size:** 32.0 MB, last changed 2026-12-15 10:32
- **Written by:** word_map/runs_scan.py
- **Needed by:** the word map
- **In git:** no, built

1 tables, 13 columns (0 with a note on their meaning), 2 indexes, 0 views.

## Tables

| Table | Rows | Columns | What it holds |
|---|---:|---:|---|
| `words` | 299,606 | 13 | One row for every element of every Hebrew word of the Old Testament: where it stands, its Strong's number, its family, its spelling and its English gloss. |

## Table `words`

One row for every element of every Hebrew word of the Old Testament: where it stands, its Strong's number, its family, its spelling and its English gloss.

299,606 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `word_no` | INTEGER |  |  |
| `book` | TEXT |  |  |
| `chapter` | INTEGER |  |  |
| `verse` | INTEGER |  |  |
| `in_verse` | INTEGER |  |  |
| `root` | TEXT |  |  |
| `family` | TEXT |  |  |
| `lemma` | TEXT |  |  |
| `is_stop` | INTEGER |  |  |
| `pos` | TEXT |  |  |
| `name_kind` | TEXT |  |  |
| `gloss` | TEXT |  |  |
| `surface` | TEXT |  |  |

Indexes: `words_book`, `words_family`.

```sql
CREATE TABLE words (
            word_no    integer not null,  -- running number of the Hebrew word in the Old Testament
            book       text not null,     -- TAHOT book code: Gen, Rut, Jol ...
            chapter    integer not null,  -- English chapter and verse numbering
            verse      integer not null,
            in_verse   integer not null,  -- the word's place in its verse (Hebrew order)
            root       text not null,     -- Strong's number of the root element
            family     text not null,     -- the family the root belongs to (root_families)
            lemma      text not null,     -- dictionary form
            is_stop    integer not null,  -- 1 for function words (prepositions, particles ...)
            pos        text,              -- part of speech
            name_kind  text,              -- person, place, people, title, or null
            gloss      text,              -- STEPBible's English for this element
            surface    text not null      -- the root element as the text spells it
        )
```

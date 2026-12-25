# Schema of word_map.db

Written by `document_databases.py` on 2026-12-15. Do not edit: it is written afresh each time.

- **What it holds:** The word map: runs, intersections, meetings, echoes, their levels, and the words and verses that have a place in it.
- **File:** `word_atlas/word_map/word_map.db` (inside the program folders)
- **Size:** 50.7 MB, last changed 2026-12-15 10:32
- **Written by:** word_map/map_build.py
- **Needed by:** the word map
- **In git:** no, built

10 tables, 142 columns (0 with a note on their meaning), 19 indexes, 0 views.

## Tables

| Table | Rows | Columns | What it holds |
|---|---:|---:|---|
| `about` | 13 | 2 | When the map was built and how big each part is. |
| `echo_links` | 24,844 | 17 | One row for each pair of verses of different books joined by an echo. |
| `echo_places` | 34,217 | 7 | Every verse where each echo stands. |
| `echoes` | 12,519 | 14 | One row for each echo: a rare phrase or word shared between books. |
| `intersections` | 13,416 | 31 | One row for each book and pair of families that meet in it again and again. |
| `map_words` | 180,267 | 14 | The Hebrew words that have a place in the map, with which part they belong to. |
| `meetings` | 230,153 | 8 | Every place in the Old Testament where a stored pair of families stands close. |
| `members` | 8,530 | 7 | Every Strong's number and the family it belongs to. |
| `runs` | 9,760 | 29 | One row for each book and word family the book uses at least 3 times and above the Old Testament rate.  strong = 1 marks a run. |
| `verse_map` | 22,926 | 13 | One row for each verse with a place in the map: what crosses it, and its crossroads score. |

## Table `about`

When the map was built and how big each part is.

13 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `item` | TEXT |  |  |
| `value` | TEXT |  |  |

```sql
CREATE TABLE about (item text, value text)
```

## Table `echo_links`

One row for each pair of verses of different books joined by an echo.

24,844 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `book_a` | TEXT |  |  |
| `book_no_a` | INTEGER |  |  |
| `chapter_a` | INTEGER |  |  |
| `verse_a` | INTEGER |  |  |
| `book_b` | TEXT |  |  |
| `book_no_b` | INTEGER |  |  |
| `chapter_b` | INTEGER |  |  |
| `verse_b` | INTEGER |  |  |
| `echoes` | INTEGER |  |  |
| `longest` | INTEGER |  |  |
| `shared` | INTEGER |  |  |
| `weight` | REAL |  |  |
| `echo_ids` | TEXT |  |  |
| `english` | TEXT |  |  |
| `computed` | INTEGER |  |  |
| `mark` | INTEGER |  |  |
| `level` | INTEGER |  |  |

Indexes: `echo_links_a`, `echo_links_b`.

```sql
CREATE TABLE echo_links (book_a text, book_no_a integer, chapter_a integer, verse_a integer,
            book_b text, book_no_b integer, chapter_b integer, verse_b integer,
            echoes integer, longest integer, shared integer, weight real, echo_ids text, english text, computed integer, mark integer, level integer)
```

## Table `echo_places`

Every verse where each echo stands.

34,217 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `echo_id` | INTEGER |  |  |
| `book` | TEXT |  |  |
| `book_no` | INTEGER |  |  |
| `chapter` | INTEGER |  |  |
| `verse` | INTEGER |  |  |
| `first_word` | INTEGER |  |  |
| `last_word` | INTEGER |  |  |

Indexes: `echo_places_echo`, `echo_places_verse`.

```sql
CREATE TABLE echo_places (echo_id integer, book text, book_no integer, chapter integer,
            verse integer, first_word integer, last_word integer)
```

## Table `echoes`

One row for each echo: a rare phrase or word shared between books.

12,519 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `echo_id` | INTEGER |  |  |
| `kind` | TEXT |  |  |
| `n` | INTEGER |  |  |
| `families` | TEXT |  |  |
| `words` | TEXT |  |  |
| `english` | TEXT |  |  |
| `verses` | INTEGER |  |  |
| `books` | INTEGER |  |  |
| `chance` | REAL |  |  |
| `lift` | REAL |  |  |
| `refs` | TEXT |  |  |
| `computed` | INTEGER |  |  |
| `mark` | INTEGER |  |  |
| `level` | INTEGER |  |  |

```sql
CREATE TABLE echoes (echo_id integer, kind text, n integer, families text, words text,
            english text, verses integer, books integer, chance real, lift real, refs text, computed integer, mark integer, level integer)
```

## Table `intersections`

One row for each book and pair of families that meet in it again and again.

13,416 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `pair_id` | INTEGER |  |  |
| `book` | TEXT |  |  |
| `book_no` | INTEGER |  |  |
| `family_a` | TEXT |  |  |
| `word_a` | TEXT |  |  |
| `english_a` | TEXT |  |  |
| `family_b` | TEXT |  |  |
| `word_b` | TEXT |  |  |
| `english_b` | TEXT |  |  |
| `b_is_run` | INTEGER |  |  |
| `uses_a` | INTEGER |  |  |
| `uses_b` | INTEGER |  |  |
| `meetings` | INTEGER |  |  |
| `verses` | INTEGER |  |  |
| `expected` | REAL |  |  |
| `lift` | REAL |  |  |
| `g2` | REAL |  |  |
| `closest` | INTEGER |  |  |
| `first_ref` | TEXT |  |  |
| `last_ref` | TEXT |  |  |
| `refs` | TEXT |  |  |
| `seen_in` | TEXT |  |  |
| `ot_meetings` | INTEGER |  |  |
| `ot_chance` | REAL |  |  |
| `ot_g2` | REAL |  |  |
| `elsewhere` | INTEGER |  |  |
| `books_elsewhere` | INTEGER |  |  |
| `closest_elsewhere` | TEXT |  |  |
| `computed` | INTEGER |  |  |
| `mark` | INTEGER |  |  |
| `level` | INTEGER |  |  |

Indexes: `intersections_book`, `intersections_level`, `intersections_pair`.

```sql
CREATE TABLE intersections (pair_id integer, book text, book_no integer, family_a text, word_a text, english_a text, family_b text, word_b text, english_b text, b_is_run integer, uses_a integer, uses_b integer, meetings integer, verses integer, expected real, lift real, g2 real, closest integer, first_ref text, last_ref text, refs text, seen_in text, ot_meetings integer, ot_chance real, ot_g2 real, elsewhere integer, books_elsewhere integer, closest_elsewhere text, computed integer, mark integer, level integer)
```

## Table `map_words`

The Hebrew words that have a place in the map, with which part they belong to.

180,267 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `word_no` | INTEGER |  |  |
| `book` | TEXT |  |  |
| `book_no` | INTEGER |  |  |
| `chapter` | INTEGER |  |  |
| `verse` | INTEGER |  |  |
| `in_verse` | INTEGER |  |  |
| `root` | TEXT |  |  |
| `family` | TEXT |  |  |
| `lemma` | TEXT |  |  |
| `surface` | TEXT |  |  |
| `gloss` | TEXT |  |  |
| `in_run` | INTEGER |  |  |
| `in_meeting` | INTEGER |  |  |
| `in_echo` | INTEGER |  |  |

Indexes: `map_words_family`, `map_words_no`, `map_words_verse`.

```sql
CREATE TABLE map_words (word_no integer, book text, book_no integer, chapter integer,
            verse integer, in_verse integer, root text, family text, lemma text, surface text,
            gloss text, in_run integer, in_meeting integer, in_echo integer)
```

## Table `meetings`

Every place in the Old Testament where a stored pair of families stands close.

230,153 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `pair_id` | INTEGER |  |  |
| `book` | TEXT |  |  |
| `book_no` | INTEGER |  |  |
| `chapter` | INTEGER |  |  |
| `verse` | INTEGER |  |  |
| `word_a` | INTEGER |  |  |
| `word_b` | INTEGER |  |  |
| `apart` | INTEGER |  |  |

Indexes: `meetings_pair`, `meetings_verse`.

```sql
CREATE TABLE meetings (
        pair_id integer, book text, book_no integer, chapter integer, verse integer,
        word_a integer, word_b integer, apart integer)
```

## Table `members`

Every Strong's number and the family it belongs to.

8,530 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `root` | TEXT |  |  |
| `family` | TEXT |  |  |
| `word` | TEXT |  |  |
| `hebrew` | TEXT |  |  |
| `english` | TEXT |  |  |
| `ot_uses` | INTEGER |  |  |
| `name_kind` | TEXT |  |  |

Indexes: `members_family`, `members_root`.

```sql
CREATE TABLE members (root text, family text, word text, hebrew text, english text,
            ot_uses integer, name_kind text)
```

## Table `runs`

One row for each book and word family the book uses at least 3 times and above the Old Testament rate.  strong = 1 marks a run.

9,760 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `book` | TEXT |  |  |
| `book_no` | INTEGER |  |  |
| `family` | TEXT |  |  |
| `word` | TEXT |  |  |
| `hebrew` | TEXT |  |  |
| `english` | TEXT |  |  |
| `members` | TEXT |  |  |
| `name_kind` | TEXT |  |  |
| `uses` | INTEGER |  |  |
| `ot_uses` | INTEGER |  |  |
| `share_of_ot` | REAL |  |  |
| `expected` | REAL |  |  |
| `lift` | REAL |  |  |
| `g2` | REAL |  |  |
| `bunching` | REAL |  |  |
| `strong` | INTEGER |  |  |
| `first_ref` | TEXT |  |  |
| `last_ref` | TEXT |  |  |
| `by_chapter` | TEXT |  |  |
| `peak_chapter` | INTEGER |  |  |
| `peak_uses` | INTEGER |  |  |
| `core_from` | TEXT |  |  |
| `core_to` | TEXT |  |  |
| `core_share` | REAL |  |  |
| `first_word` | INTEGER |  |  |
| `last_word` | INTEGER |  |  |
| `computed` | INTEGER |  |  |
| `mark` | INTEGER |  |  |
| `level` | INTEGER |  |  |

Indexes: `runs_book`, `runs_family`, `runs_level`.

```sql
CREATE TABLE runs (book text, book_no integer, family text, word text, hebrew text, english text, members text, name_kind text, uses integer, ot_uses integer, share_of_ot real, expected real, lift real, g2 real, bunching real, strong integer, first_ref text, last_ref text, by_chapter text, peak_chapter integer, peak_uses integer, core_from text, core_to text, core_share real, first_word integer, last_word integer, computed integer, mark integer, level integer)
```

## Table `verse_map`

One row for each verse with a place in the map: what crosses it, and its crossroads score.

22,926 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `book` | TEXT |  |  |
| `book_no` | INTEGER |  |  |
| `chapter` | INTEGER |  |  |
| `verse` | INTEGER |  |  |
| `runs` | INTEGER |  |  |
| `meetings` | INTEGER |  |  |
| `echoes` | INTEGER |  |  |
| `links` | INTEGER |  |  |
| `map_words` | INTEGER |  |  |
| `computed` | INTEGER |  |  |
| `mark` | INTEGER |  |  |
| `level` | INTEGER |  |  |
| `crossroads` | INTEGER |  |  |

Indexes: `verse_map_level`, `verse_map_verse`.

```sql
CREATE TABLE verse_map (book text, book_no integer, chapter integer, verse integer,
            runs integer, meetings integer, echoes integer, links integer, map_words integer, computed integer, mark integer, level integer, crossroads integer)
```

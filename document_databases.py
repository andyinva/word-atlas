#!/usr/bin/env python3
"""
document_databases.py  -  write the schema of every Word Atlas database.

Word Atlas and the Word Atlas Reader keep their data in SQLite database
files.  This script opens every one of them READ ONLY and writes, in the
documentation folder beside reports:

    documentation/DATABASES.md          the list of every database: what it
                                        is, which program needs it, what
                                        writes it, how big it is, and
                                        whether it lies INSIDE the program's
                                        own folders
    documentation/schemas/NAME_schema.md
                                        one file for each database: every
                                        table with its number of rows, every
                                        column with its type and meaning,
                                        the indexes, and the SQL that made it

The second column of DATABASES.md answers one question in particular:
does the program depend on a database OUTSIDE its own folder?  The hope
is that it should not.  Every outside database the code names is listed
at the end, with whether it is there and what stands in for it inside.

Where a database carries a schema_notes table (results.db does), the
meaning of each table and column is taken from it.  For the others the
table notes kept in this script are used, and a column without a note
shows only its name and type.

It changes no database.  Run it whenever a database gains a table:

    cd ~/projects/word_atlas
    venv/bin/python document_databases.py
    venv/bin/python document_databases.py --quick     skip counting rows (fast on the large files)

This script uses the standard library only.
"""

import argparse
import datetime
import os
import sqlite3
import ast
import tempfile
import zipfile

# the report standard keeps the shared glossary; the full glossary is written here too
import atlas_report_head

HERE = os.path.dirname(os.path.abspath(__file__))
READER = os.path.join(os.path.dirname(HERE), "word_atlas_reader")
DOCS = os.path.join(HERE, "documentation")

# folders never searched: not the program's own data
SKIP_DIRS = {"venv", ".git", "__pycache__", "build", "dist", "node_modules", "strongs3-master",
             "Sept With Strongs", "Claude outputs"}
DB_ENDINGS = (".db", ".sqlite", ".sqlite3")

# What each database is: (what it holds, written by, needed by, in git?)
# Keyed by file name.  A database not listed here is still documented; it is
# shown as "not described yet" so that the gap can be seen and filled.
KNOWN = {
    "atlas.db": ("The atlas itself: every count the pages are made from (words, books, chapters, "
                 "neighbors, echoes, shadows, themes).", "build_atlas.py", "Word Atlas", "no, built"),
    "atlas_source.db": ("Word Atlas's own Bible text: the King James with its Strong's tags and the "
                        "translations free of copyright, taken once out of Bible Search Lite's bibles.db.",
                        "atlas_source.py make", "Word Atlas (to build atlas.db)", "no, built"),
    "lxx.db": ("The original-language layer: the Septuagint, STEPBible's Greek New Testament (TAGNT) and "
               "Hebrew Old Testament (TAHOT), word by word, with the older word families.",
               "build_lxx.py, build_gnt.py, build_tahot.py", "Word Atlas, the word map", "no, built"),
    "metadata.db": ("What is known about the books: their kind, dates, sections, named passages, sources.  "
                    "Kept by hand through the program.", "create_metadata_db.py, atlas_metadata.py",
                    "Word Atlas", "through its text backup, metadata_backup.sql"),
    "cross_references.db": ("The OpenBible cross references between verses.", "openbible_import.py",
                            "Word Atlas", "no, imported"),
    "translations_index.db": ("An index of the English translations, for the translations layer.",
                              "atlas_translations.py", "Word Atlas", "no, built"),
    "translations.db": ("The export of the English translations the index is built from.",
                        "atlas_translations.py", "Word Atlas", "no, built"),
    "sefaria_links.db": ("Pairs of passages that Sefaria's library cites together.", "sefaria_links.py",
                         "Word Atlas", "no, built"),
    "renderings_cache.db": ("The learned pairings of each translation's words with the King James.",
                            "atlas_renderings.py align", "Word Atlas", "no, built"),
    "results.db": ("The results: every page of every run as rows, the heat tables, the constellations, "
                   "and notes on its own schema.  The Reader's dataset is packed from it.",
                   "atlas_query.py dossier all --results, atlas_heat.py, atlas_sets.py",
                   "Word Atlas; the Reader, as a .wadb pack", "no, built"),
    "words.db": ("The word map's word table: one row for every Hebrew word of the Old Testament with its "
                 "family.", "word_map/runs_scan.py", "the word map", "no, built"),
    "word_map.db": ("The word map: runs, intersections, meetings, echoes, their levels, and the words and "
                    "verses that have a place in it.", "word_map/map_build.py", "the word map", "no, built"),
}

# Notes on tables of databases that carry no schema_notes table of their own
TABLE_NOTES = {
    "word_map.db": {
        "runs": "One row for each book and word family the book uses at least 3 times and above the Old "
                "Testament rate.  strong = 1 marks a run.",
        "intersections": "One row for each book and pair of families that meet in it again and again.",
        "meetings": "Every place in the Old Testament where a stored pair of families stands close.",
        "echoes": "One row for each echo: a rare phrase or word shared between books.",
        "echo_places": "Every verse where each echo stands.",
        "echo_links": "One row for each pair of verses of different books joined by an echo.",
        "members": "Every Strong's number and the family it belongs to.",
        "map_words": "The Hebrew words that have a place in the map, with which part they belong to.",
        "verse_map": "One row for each verse with a place in the map: what crosses it, and its crossroads score.",
        "about": "When the map was built and how big each part is.",
    },
    "words.db": {
        "words": "One row for every element of every Hebrew word of the Old Testament: where it stands, "
                 "its Strong's number, its family, its spelling and its English gloss.",
    },
}

# Databases OUTSIDE the program folders that the code names, and what stands in for each inside
OUTSIDE = [
    ("~/Documents/BibleSearchLite/database/bibles.db",
     "Bible Search Lite's database.  Word Atlas reads it only to make atlas_source.db; once that file "
     "exists Word Atlas needs no bibles.db.",
     "atlas_source.db"),
    ("~/projects/translation_workbench/projects/english_literal/project.db",
     "The translation workbench's project.  A brief shows the workbench's glossary for a root when "
     "this file is there, and leaves the line out when it is not.",
     "nothing: an optional extra"),
]


def find_databases(folder):
    """Every database file under a folder, as paths, the skipped folders left out."""
    found = []
    for root, dirs, files in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            if name.endswith(DB_ENDINGS):
                found.append(os.path.join(root, name))
    return found


def newest_pack(folder):
    """The newest .wadb pack under a folder (the Reader's dataset), or None."""
    packs = []
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        packs += [os.path.join(root, n) for n in files if n.endswith(".wadb")]
    return max(packs, key=os.path.getmtime) if packs else None


class Database:
    """One database file, opened read only, and what can be said about it."""

    def __init__(self, path, shown_path=None, count_rows=True):
        self.path = path
        self.shown = shown_path or path
        self.name = os.path.basename(path)
        self.size = os.path.getsize(path)
        self.modified = datetime.datetime.fromtimestamp(os.path.getmtime(path))
        self.problem = None
        self.tables = []            # (name, rows or None, [(column, type, key?, not null?)], sql)
        self.indexes = []           # (name, table, sql)
        self.views = []             # (name, sql)
        self.notes = {}             # (table, column or '') -> meaning
        try:
            # mode=ro: the file cannot be changed by this script
            db = sqlite3.connect("file:" + os.path.abspath(path).replace("\\", "/") + "?mode=ro", uri=True)
            self.read(db, count_rows)
            db.close()
        except sqlite3.Error as problem:
            self.problem = str(problem)

    def read(self, db, count_rows):
        things = db.execute("select type, name, tbl_name, sql from sqlite_master "
                            "where name not like 'sqlite_%' order by name").fetchall()
        for kind, name, table, sql in things:
            if kind == "table":
                columns = [(c[1], c[2] or "", bool(c[5]), bool(c[3]))
                           for c in db.execute(f'pragma table_info("{name}")')]
                rows = db.execute(f'select count(*) from "{name}"').fetchone()[0] if count_rows else None
                self.tables.append((name, rows, columns, sql or ""))
            elif kind == "index":
                self.indexes.append((name, table, sql or "(made by a key)"))
            elif kind == "view":
                self.views.append((name, sql or ""))
        # the database's own notes on its tables and columns, where it keeps them
        if any(t[0] == "schema_notes" for t in self.tables):
            for table, column, meaning in db.execute("select table_name, column_name, meaning from schema_notes"):
                self.notes[(table, column)] = meaning
        for table, meaning in TABLE_NOTES.get(self.name, {}).items():
            self.notes.setdefault((table, ""), meaning)

    def markdown(self, where):
        """The schema file for this database, as text."""
        what, written_by, needed_by, in_git = describe(self)
        out = [f"# Schema of {self.name}", "",
               f"Written by `document_databases.py` on {datetime.date.today().isoformat()}. "
               "Do not edit: it is written afresh each time.", "",
               f"- **What it holds:** {what}",
               f"- **File:** `{self.shown}` ({where})",
               f"- **Size:** {self.size / 1e6:.1f} MB, last changed {self.modified:%Y-%m-%d %H:%M}",
               f"- **Written by:** {written_by}",
               f"- **Needed by:** {needed_by}",
               f"- **In git:** {in_git}", ""]
        if self.problem:
            return "\n".join(out + [f"Could not be read: {self.problem}", ""])
        described = sum(1 for t in self.tables for c in t[2] if (t[0], c[0]) in self.notes)
        columns = sum(len(t[2]) for t in self.tables)
        out += [f"{len(self.tables)} tables, {columns} columns ({described} with a note on their meaning), "
                f"{len(self.indexes)} indexes, {len(self.views)} views.", "", "## Tables", "",
                "| Table | Rows | Columns | What it holds |", "|---|---:|---:|---|"]
        for name, rows, cols, _ in self.tables:
            note = self.notes.get((name, ""), "").replace("|", "/")
            out.append(f"| `{name}` | {'' if rows is None else f'{rows:,}'} | {len(cols)} | {note} |")
        for name, rows, cols, sql in self.tables:
            out += ["", f"## Table `{name}`", ""]
            if (name, "") in self.notes:
                out += [self.notes[(name, "")], ""]
            if rows is not None:
                out += [f"{rows:,} rows.", ""]
            out += ["| Column | Type | Key | Meaning |", "|---|---|---|---|"]
            for column, kind, key, _ in cols:
                note = self.notes.get((name, column), "").replace("|", "/")
                out.append(f"| `{column}` | {kind} | {'key' if key else ''} | {note} |")
            mine = [i for i in self.indexes if i[1] == name]
            if mine:
                out += ["", "Indexes: " + ", ".join(f"`{i[0]}`" for i in mine) + "."]
            out += ["", "```sql", sql.strip(), "```"]
        if self.views:
            out += ["", "## Views", ""]
            for name, sql in self.views:
                out += [f"### `{name}`", "", "```sql", sql.strip(), "```", ""]
        return "\n".join(out) + "\n"


def describe(db):
    """(what it holds, written by, needed by, in git?) for a database, by its name and its place."""
    place = db.shown.replace("\\", "/")
    if "/builds/" in place:
        return ("A kept build of the atlas under a label: the same tables as atlas.db, kept so that two "
                "builds can be compared.", "build_atlas.py, kept from the window's Build box",
                "Word Atlas (optional)", "no, built")
    if "/reports/history" in place:
        return ("An earlier results.db, kept so that runs can be compared with the newest.",
                "atlas_results.py", "Word Atlas (optional)", "no, built")
    if "/grid_eval_test/" in place:
        return ("A database of the grid experiment (grid_eval_test), kept apart from the program.",
                "the scripts of grid_eval_test", "the experiment only", "no")
    if "/datasets/" in place and db.name == "results.db":
        return ("The Reader's dataset opened out of its pack: the results as the Reader reads them.",
                "the Reader, from a .wadb pack", "the Reader", "no")
    return KNOWN.get(db.name, ("Not described yet.", "?", "?", "?"))


def column_help():
    """The meanings of the pages' column headings, read out of atlas_help.py without importing it."""
    try:
        with open(os.path.join(HERE, "atlas_help.py"), encoding="utf-8") as f:
            for node in ast.parse(f.read()).body:
                if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "COLUMN_HELP":
                    return ast.literal_eval(node.value)
    except (OSError, SyntaxError, ValueError):
        pass
    return {}


def schema_name(db, taken):
    """A file name for the schema, made different when two databases share a name."""
    stem = os.path.splitext(db.name)[0]
    name, n = stem, 2
    while name in taken:
        name, n = f"{stem}_{n}", n + 1
    taken.add(name)
    return name + "_schema.md"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quick", action="store_true", help="do not count the rows of each table")
    args = ap.parse_args()
    os.makedirs(os.path.join(DOCS, "schemas"), exist_ok=True)

    # ---- find them: the program folder, then the Reader's ---------------------
    entries = []                    # (Database, where it lies, program)
    for folder, program in ((HERE, "Word Atlas"), (READER, "Word Atlas Reader")):
        if not os.path.isdir(folder):
            continue
        for path in find_databases(folder):
            shown = os.path.relpath(path, os.path.dirname(HERE))
            print(f"reading {shown} ...", flush=True)
            entries.append((Database(path, shown, not args.quick), "inside the program folders", program))
        # a .wadb pack is a zip holding a results.db: the newest one is opened to show what the Reader reads
        pack = newest_pack(folder)
        if pack:
            with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(pack) as z:
                inner = [n for n in z.namelist() if n.endswith(".db")]
                if inner:
                    print(f"reading {os.path.basename(pack)} ...", flush=True)
                    z.extract(inner[0], tmp)
                    shown = os.path.relpath(pack, os.path.dirname(HERE)) + " > " + inner[0]
                    db = Database(os.path.join(tmp, inner[0]), shown, not args.quick)
                    db.name = "results.db"
                    db.size = os.path.getsize(pack)
                    entries.append((db, "inside the program folders, in the newest .wadb pack", program))

    # ---- one schema file for each ---------------------------------------------
    taken, rows = set(), []
    for db, where, program in entries:
        file_name = schema_name(db, taken)
        if "wadb" in db.shown:
            file_name = file_name.replace("_schema.md", "_in_pack_schema.md")
        with open(os.path.join(DOCS, "schemas", file_name), "w", encoding="utf-8") as f:
            f.write(db.markdown(where))
        rows.append((db, program, file_name))

    # ---- the list of them all -------------------------------------------------
    out = ["# The databases of Word Atlas and the Word Atlas Reader", "",
           f"Written by `document_databases.py` on {datetime.date.today().isoformat()}. "
           "Do not edit: it is written afresh each time.", "",
           "Every database file found under the two program folders, with its schema in "
           "`documentation/schemas/`.", "",
           "| Database | Program | Size | Tables | What it holds | Written by | Schema |",
           "|---|---|---:|---:|---|---|---|"]
    for db, program, file_name in rows:
        what, written_by, _, _ = describe(db)
        out.append(f"| `{db.shown}` | {program} | {db.size / 1e6:.1f} MB | {len(db.tables)} | {what} | "
                   f"{written_by} | [{file_name}](schemas/{file_name}) |")
    unknown = sorted({db.name for db, _, _ in rows if describe(db)[0] == "Not described yet."})
    if unknown:
        out += ["", "Not described yet (add them to KNOWN in `document_databases.py`): "
                + ", ".join(f"`{n}`" for n in unknown) + "."]

    out += ["", "## Are all the databases inside the program folders?", "",
            "Every database listed above lies inside `word_atlas` or `word_atlas_reader`. "
            "The code also names these databases OUTSIDE them:", "",
            "| Outside database | There now? | What it is for | What stands in for it inside |", "|---|---|---|---|"]
    for path, what, inside in OUTSIDE:
        there = "yes" if os.path.exists(os.path.expanduser(path)) else "no"
        out.append(f"| `{path}` | {there} | {what} | {inside} |")
    have_source = any(db.name == "atlas_source.db" for db, _, _ in rows)
    out += ["",
            ("`atlas_source.db` is present, so Word Atlas can be built and run with no database outside "
             "its own folder." if have_source else
             "`atlas_source.db` is NOT present, so building the atlas still needs Bible Search Lite's "
             "`bibles.db`: run `venv/bin/python atlas_source.py make` once to bring the text inside."),
            "The Reader needs only its dataset, a `.wadb` pack, which lies in its own `datasets` folder.", ""]
    with open(os.path.join(DOCS, "DATABASES.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out))

    # ---- the glossary in full, so that a report's head can stay on one screen ----------
    atlas_report_head.write_glossary(os.path.join(DOCS, "GLOSSARY.md"), column_help())

    print(f"\n{len(rows)} databases documented in {DOCS}")
    print("  GLOSSARY.md (every term in full)")
    print(f"  DATABASES.md and schemas/ ({len(rows)} files)")
    if unknown:
        print("  not described yet: " + ", ".join(unknown))


if __name__ == "__main__":
    main()

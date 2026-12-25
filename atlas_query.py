#!/usr/bin/env python3
"""
Word Atlas - command-line pages
===============================

Prints any atlas page as plain text and saves it under reports/.
The pages themselves are built by atlas_pages.py; this script only
lays them out.  The window (word_atlas.py) shows the same pages as
tables.

Usage:
    python3 atlas_query.py book Joel
    python3 atlas_query.py chapter Joel 2
    python3 atlas_query.py word day
    python3 atlas_query.py word day Joel
    python3 atlas_query.py kin Ezekiel 47
    python3 atlas_query.py kin Ezekiel 47:1-12
    python3 atlas_query.py testament New
    python3 atlas_query.py compare Exodus x Leviticus    two books, chapter against chapter
    python3 atlas_query.py section Psalms: Book II       one section of a book (see atlas_sections.py)
    python3 atlas_query.py section 2 Samuel: The Succession Narrative   a section across a book boundary (CROSS_SECTIONS)
    python3 atlas_query.py passage Harlot city           a named passage of the catalogue (metadata.db)
    python3 atlas_query.py theme land_inheritance        a theme: its strip of lift per chapter and its verses (themes/)
    python3 atlas_query.py dossier Isaiah, Hebrews, Mark  several dossiers, one file each (--brief for the short form; "all" for every book)
    python3 atlas_query.py dossier all --results         ... and every page as rows in reports/results.db, one run (atlas_report.py),
                                                         with the constellations of atlas_sets.py under the same run

Any page can be trimmed for reading at a glance:
    --top 8            the first 8 rows of every table
    --only 1,2,4a      only the sections numbered so (1, 1a, 4a2, 6b ...)
    --quiet            no section notes or footers
    python3 atlas_query.py book Joel --only 1,2 --top 8 --quiet
    python3 atlas_query.py dossier Ezekiel          everything about one book, one file
    python3 atlas_query.py dossier Ezekiel --brief  the same with chapter pages trimmed
    python3 atlas_query.py dossier Ruth --time      ... printing the seconds each section of each page took
    python3 atlas_query.py ask "'day' + 'night' [Ezekiel]"     (any line of notation)

Author: Andrew Hopkins (with Claude)
"""

import os
import re
import sys

import atlas_map
import atlas_report
import atlas_report_head
from atlas_ask import AskError, parse
from atlas_pages import (Atlas, book_page, chapter_page, chief_partners, compare_page, kin_page,
                         passage_page, section_page, testament_page, theme_page, word_page)
from atlas_sections import divisions_of, section_date, cross_sections_of_book


# The text layout lives in atlas_report.py, the reporting module; this
# script passes its --time flag through and keeps the names it always had
def render(report, atlas=None):
    return atlas_report.render(report, atlas, timing=TIMING)


trim = atlas_report.trim
save = atlas_report.save


DOSSIER_MAP_LEVEL = 3    # the level the word map is shown at in a dossier: 3 (worth seeing) and up

TIMING = False      # --time: print the seconds each section of each page took


def trim_options(argv):
    """Pull --top N, --only LIST, --quiet and --time out of the arguments; return (argv, top, only, quiet)."""
    global TIMING
    top, only, quiet = None, None, False
    out = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--top" and i + 1 < len(argv):
            top = int(argv[i + 1]); i += 2; continue
        if a.startswith("--top="):
            top = int(a[6:]); i += 1; continue
        if a == "--only" and i + 1 < len(argv):
            only = argv[i + 1]; i += 2; continue
        if a.startswith("--only="):
            only = a[7:]; i += 1; continue
        if a == "--quiet":
            quiet = True; i += 1; continue
        if a == "--time":
            TIMING = True; i += 1; continue
        out.append(a); i += 1
    return out, top, only, quiet


def ask(atlas, line, top=None, only=None, quiet=False):
    """Carry out one line of notation on the command line."""
    try:
        a = parse(line)
    except AskError as e:
        raise SystemExit(str(e))
    kind = a["action"]
    if kind in ("word", "book", "chapter", "kin", "testament", "compare", "section", "passage"):
        if kind == "passage":
            report = passage_page(atlas, a["passage"])
        elif kind == "word":
            report = word_page(atlas, a["word"], a["book"])
        elif kind == "testament":
            report = testament_page(atlas, a["testament"])
        elif kind == "compare":
            report = compare_page(atlas, a["book"], a["other"])
        elif kind == "section":
            report = section_page(atlas, a["book"], a["section"])
        elif kind == "book":
            report = book_page(atlas, a["book"])
        elif kind == "chapter":
            report = chapter_page(atlas, a["book"], a["chapter"])
        else:
            report = kin_page(atlas, a["book"], a["chapter"])
        text = render(trim(report, top, only, quiet), atlas)
        print(text)
        print(f"(saved to {save(report, text)})")
        return
    # The rest are verse lists
    book = atlas.find_book(a["book"]) if a.get("book") else None
    if kind == "verse":
        refs = [a["reference"]]
        head = a["reference"]
    elif kind == "phrase":
        phrase = " ".join(w if (w.isupper() and len(w) > 1) else w.lower() for w in a["phrase"].split())
        refs = atlas.verses_with_phrase(phrase, book)
        head = f'"{a["phrase"]}" [{book or "Bible"}]'
    else:
        testament = atlas.book_info[book]["testament"] if book else None
        root, pair = atlas.root_of(a["word"], testament), atlas.root_of(a["pair"], testament)
        refs = []
        for r in atlas.verses_with(root, book, a.get("chapter"), limit=2000):
            v = atlas.verse_by_reference(r)
            pos = {}
            for p_, rt in atlas.db.execute(
                    "SELECT position, root FROM tokens WHERE verse_id = ? AND root IN (?, ?)",
                    (v["verse_id"], root, pair)):
                pos.setdefault(rt, []).append(p_)
            if any(abs(f - c) <= atlas.window for f in pos.get(pair, []) for c in pos.get(root, [])):
                refs.append(r)
        head = f"'{root}' + '{pair}' [{book or 'Bible'}]"
    print(f"{head}  ({len(refs)} verses)")
    for r in refs[:200]:
        v = atlas.verse_by_reference(r)
        if v:
            print(f"  {r}  {v['text']}")


MAX_COMPARE_PAGES = 5     # Compare pages in a dossier: the book's two chief partners plus the sections' own


def testament_slice(atlas, book):
    """
    The testament page cut down to one book: section 1 keeps the
    book's row, section 2 (the home map) the book's row, section 3 the
    words whose home or second home the book is.  The columns and notes
    are the testament page's own.
    """
    testament = atlas.book_info[book]["testament"]
    full = testament_page(atlas, testament)
    full.title = f"Testament page [{testament}], the rows for {book}"
    for sec in full.sections:
        keep = []
        for i, row in enumerate(sec.rows):
            link = sec.links[i] or {}
            if sec.title.startswith("3."):
                mine = row[1] == book or str(row[6]).startswith(book + " ")
            else:
                mine = link.get("book") == book
            if mine:
                keep.append(i)
        sec.rows = [sec.rows[i] for i in keep]
        sec.refs = [sec.refs[i] for i in keep]
        sec.links = [sec.links[i] for i in keep]
        if sec.title.startswith("3."):
            sec.note += f"  Cut to the words whose home or second home is {book}."
    return full


def dossier(atlas, book_name, brief=False, writer=None, run_id=None):
    """
    Everything the atlas can say about one book, in one text file:
    the book page, the book's rows of its testament page (home words,
    home map, whose word is this), the Compare page against each of
    its two chief partners, every chapter page, and the word pages of
    the book's top signature words.  With brief=True a chapter page keeps only its leading
    words, signature words, formulas, synopsis and kin, which is what a
    review usually needs, and the file is about a third the size.
    Returns the path written.
    """
    book = atlas.find_book(book_name)
    # One build line for the whole file, at the top, with a list of what
    # the file holds; the parts below are rendered without their own
    n_chapters = atlas.book_info[book]["chapters"]
    # The Compare pages: the book's two chief partners, then each
    # section's chief partner when the book has sections, so a book
    # whose parts have different sources (2 Kings: 2 Chronicles, Isaiah
    # for Hezekiah, Jeremiah for the fall) gets a page for each
    partners = chief_partners(atlas, book, 2)
    # Every division's sections in turn, the main one first: a source
    # division (Numbers' old narrative, Jeremiah's C) can name a partner
    # the book's places do not (Deuteronomy for Numbers)
    for division, secs in divisions_of(book, n_chapters):
        for name, chapters, is_rest in secs:
            if is_rest:
                continue
            # the section's first partner not already listed, one per section
            for pb in chief_partners(atlas, book, 2, chapters):
                if pb not in partners and len(partners) < MAX_COMPARE_PAGES:
                    partners.append(pb)
                    break
    head = [f"WORD ATLAS  -  Dossier [{book}]" + (" (brief)" if brief else "")]
    head.append("#" * len(head[0]))
    head.append(atlas.build_line())
    n_sections = sum(1 for d_index, (division, secs) in enumerate(divisions_of(book, n_chapters))
                     for name, chapters, is_rest in secs
                     if not is_rest and (d_index == 0 or section_date(book, name) is not None))
    n_sections += len(cross_sections_of_book(book, {b: atlas.book_info[b]["chapters"] for b in atlas.books}))
    head.append(f"Contents: the book page; the {book} rows of its testament page; the Compare page "
                f"against {', '.join(partners[:-1]) + ' and ' + partners[-1] if len(partners) > 1 else partners[0]}"
                + (f"; {n_sections} section pages" if n_sections else "")
                + f"; the {n_chapters} chapter pages"
                + (" (trimmed to leading words, signature words, formulas, synopsis and kin)" if brief else "")
                + "; the word pages of the ten most key signature words.")
    # The word map of the book (atlas_map.py): for a book of the Hebrew Old
    # Testament, when the map has been built.  A dossier is the full record of
    # a book, so the map is shown at level 3 (worth seeing) and up.
    with_map = book in atlas_map.CODE_OF and atlas_map.available()
    if with_map:
        head[-1] = head[-1][:-1] + (f"; and the word map of the book at level {DOSSIER_MAP_LEVEL} and up "
                                    "(its runs, intersections, crossroads verses and echoes, counted on the Hebrew).")
    # Every page is kept with its title, so that the head can list the
    # pages by the line each begins on once all are laid out
    pages = []                      # (title, rendered text)
    reports = []                    # the same pages as Report objects, for the head's glossary

    def add(report, to_results=True):
        pages.append((atlas_report.plain_title(report, atlas.settings["translation"]), render(report)))
        reports.append(report)
        # With a results writer, the same report goes to the results
        # database as rows (--results)
        if writer is not None and to_results:
            writer.write(report, run_id)

    report = book_page(atlas, book)
    add(report)
    # The book's slice of its testament page: its home words, its row of
    # the home map, and the words whose home (or second home) it is
    add(testament_slice(atlas, book))
    # The word map of the book, after the pages about the book as a whole.
    # It goes into the dossier's text only, not into results.db: the Reader
    # does not know this kind of page yet, and its dataset is left as it was.
    if with_map:
        add(atlas_map.book_page(book, DOSSIER_MAP_LEVEL), to_results=False)
    # The book against each of its two chief partners, chapter against
    # chapter: the companion to 4b and the synopsis
    for partner in partners:
        add(compare_page(atlas, book, partner))
    # The section pages: every section of the main division, and any
    # section of another division that carries its own date (Second
    # Isaiah), whose dating footer is the most citable thing the layer
    # produces; the rest-of-book rows are left out
    section_names = []
    for d_index, (division, secs) in enumerate(divisions_of(book, n_chapters)):
        for name, chapters, is_rest in secs:
            if is_rest or name in section_names:
                continue
            if d_index == 0 or section_date(book, name) is not None:
                section_names.append(name)
    for name in section_names:
        section_report = section_page(atlas, book, name)
        if brief:
            keep = ("1.", "1a", "2.", "4")
            section_report.sections = [sec for sec in section_report.sections
                                       if sec.title.startswith(keep)]
        add(section_report)
    # The sections that cross this book's boundary (the Succession
    # Narrative in 2 Samuel's and 1 Kings' dossiers both), with their
    # division tables kept in the brief form, since those are the point
    n_chapters_of = {b: atlas.book_info[b]["chapters"] for b in atlas.books}
    for group, division, name, cparts in cross_sections_of_book(book, n_chapters_of):
        cross_report = section_page(atlas, group, name)
        if brief:
            keep = ("1.", "1a", "2.", "4", "7")
            cross_report.sections = [sec for sec in cross_report.sections if sec.title.startswith(keep)]
        add(cross_report)
    top_words = [r["root"] for r in atlas.db.execute(
        "SELECT root FROM word_book WHERE book = ? AND weight >= 3 ORDER BY keyness DESC LIMIT 10", (book,))]
    for chapter in range(1, atlas.book_info[book]["chapters"] + 1):
        chapter_report = chapter_page(atlas, book, chapter)
        if brief:
            keep = ("1.", "2.", "5.", "6.")
            chapter_report.sections = [sec for sec in chapter_report.sections
                                       if sec.title.startswith(keep)]
        add(chapter_report)
    for root in top_words:
        try:
            # exact: the root as the book page counted it, so an untagged
            # stem opens its own page rather than a Strong's number
            add(word_page(atlas, root, book, exact=True))
        except ValueError:
            continue
    # The head, the page list by line and the pages, laid out by the
    # reporting module
    # The report standard: one full head at the top of the dossier and none
    # on the pages inside it.  The standard head goes in front of the
    # dossier's own head lines, so the page list still counts its lines right
    name = f"dossier_{book.lower().replace(' ', '_')}" + ("_brief" if brief else "")
    path = atlas_report_head.report_file(name)
    head = atlas_report.standard_head(name, head[0].replace("WORD ATLAS  -  ", ""), path, reports, atlas) + head
    text = atlas_report.dossier_text(head, pages)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return
    atlas = Atlas()
    # --top N, --only 1,2,4a and --quiet trim any page for reading at a glance
    argv, top, only, quiet = trim_options(argv)
    command = argv[1].lower()
    if command == "ask":
        return ask(atlas, " ".join(argv[2:]), top, only, quiet)
    if command == "dossier":
        # One book, or several separated by commas, each to its own file:
        #   dossier Isaiah, Hebrews, Mark --brief
        # "all" writes every book.  A book that fails is reported and the
        # rest go on
        brief = "--brief" in argv
        results = "--results" in argv
        words = [a for a in argv[2:] if a not in ("--brief", "--results")]
        names = [n.strip() for n in " ".join(words).split(",") if n.strip()]
        if names == ["all"]:
            names = list(atlas.books)
        if not names:
            raise SystemExit("dossier needs a book: dossier Ezekiel, or several: dossier Isaiah, Hebrews, Mark")
        # --results: every page of every dossier written to reports/results.db
        # as rows too, one run for the whole command, so a question across
        # the books is a query (atlas_report.py)
        writer = run_id = None
        if results:
            writer = atlas_report.ResultsWriter(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                             "reports", "results.db"))
            run_id = writer.begin(atlas, note="dossier " + ", ".join(names) + (" --brief" if brief else ""))
            print(f"(results run {run_id} in reports/results.db)")
        for i, name in enumerate(names, start=1):
            try:
                path = dossier(atlas, name, brief, writer, run_id)
            except (ValueError, SystemExit) as e:
                print(f"{name}: {e}")
                continue
            prefix = f"[{i}/{len(names)}] " if len(names) > 1 else ""
            print(f"{prefix}(written to {path}, {os.path.getsize(path) // 1000} KB)")
        if writer is not None and names == list(atlas.books):
            # The canon run also writes the constellations (atlas_sets.py):
            # both testaments and every book, under the same run
            import atlas_sets
            print("(constellations: atlas_sets.py --all into the same run)")
            n = atlas_sets.run_all(atlas_sets.Text(), writer.db, run_id, log=lambda *_: None)
            print(f"({n:,} constellation and phrase sets written)")
        if writer is not None:
            writer.close()
            # Each canon-wide run adds some 400 MB; the diff needs only the
            # newest two, so say so when a third is there
            import atlas_results
            hint = atlas_results.prune_hint(writer.path)
            if hint:
                print(hint)
        return
    try:
        if command == "book":
            report = book_page(atlas, " ".join(argv[2:]))
        elif command == "chapter":
            report = chapter_page(atlas, " ".join(argv[2:-1]), argv[-1])
        elif command == "word":
            report = word_page(atlas, argv[2], " ".join(argv[3:]) or None)
        elif command == "kin":
            report = kin_page(atlas, " ".join(argv[2:-1]), argv[-1])
        elif command == "testament":
            report = testament_page(atlas, " ".join(argv[2:]))
        elif command == "section":
            # a book and a section name, separated by a colon: section Psalms: Book II
            rest = " ".join(argv[2:])
            if ":" not in rest:
                raise SystemExit("section needs a book and a section name: section Psalms: Book II")
            book_part, sec_part = rest.split(":", 1)
            report = section_page(atlas, book_part.strip(), sec_part.strip())
        elif command == "passage":
            # a named passage of the catalogue: passage Harlot city
            report = passage_page(atlas, " ".join(argv[2:]).strip())
        elif command == "theme":
            # a theme by id or name: theme land_inheritance
            report = theme_page(atlas, " ".join(argv[2:]).strip())
        elif command == "compare":
            # two books, separated by x or a comma: compare Exodus x Leviticus
            rest = " ".join(argv[2:])
            parts = [p.strip() for p in re.split(r"\s+x\s+|,", rest) if p.strip()]
            if len(parts) != 2:
                raise SystemExit("compare needs two books: compare Exodus x Leviticus")
            report = compare_page(atlas, parts[0], parts[1])
        else:
            print(__doc__)
            return
    except ValueError as e:
        raise SystemExit(str(e))
    text = render(trim(report, top, only, quiet), atlas)
    print(text)
    print(f"(saved to {save(report, text)})")


if __name__ == "__main__":
    main(sys.argv)

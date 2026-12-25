#!/usr/bin/env python3
"""
atlas_evidence.py  -  everything the atlas can tell a translator, written once into evidence.db

    python3 atlas_evidence.py reports/word_atlas_0.10.117_2026-10-27.wadb evidence.db

The translation workbench runs on its own: instead of asking Word Atlas for
a brief one verse at a time, it opens evidence.db, read only, and reads
nothing else.  Everything in it concerns the source side, the Hebrew and
Greek words and how they have been read, so the same file serves an English
translation, a Telugu one, and a second pass at either.  Word Atlas need not
be installed on the computer the translation is made on.

WHAT IT READS
    a packed dataset (a .wadb, or the results.db inside it) for the
    disagreement strip, the renderings tables, the word sets, the Hebrew and
    Greek forms and the sources; and, from Word Atlas's own folder, the
    databases the verse brief reads besides (atlas.db, lxx.db,
    renderings_cache.db, atlas_source.db, the Hebrew to Greek map and the
    quotation readings).  It reads them through atlas_brief.py itself, so the
    brief and the file can never disagree: the verse brief and the root brief
    are shredded into rows here and put back together by EvidenceBrief below,
    and a test (test_atlas.py) prints the briefs both ways and compares them.

WHAT IT WRITES
    evidence.db, always whole: a new dataset means a new file, never rows
    added to an old one.  Nothing is written into it by anyone but this
    module.  Every table and column is described in its own schema_notes.

THE READER
    EvidenceBrief(path).verse("Genesis 1:2") and .root("H3722") return the
    same dicts as atlas_brief.Brief does from the dataset, from the file
    alone.  The workbench may copy this module and use only that class.

The priority rank is left out: it is the workbench's own table.

Standard library only; runs the same on Ubuntu and Windows 11.

Author: Andrew Hopkins (with Claude)
"""

import argparse
import json
import multiprocessing
import os
import re
import shutil
import sqlite3
import sys
import tempfile
import time
import zipfile
from collections import Counter

PROGRAM_DIR = os.path.dirname(os.path.abspath(__file__))

MODULE_VERSION = "1.0"          # this module's own version, written to the manifest
EVIDENCE_FORMAT = 1             # raised when a table or column changes meaning

HG = re.compile(r"^[HG]\d+$")
MAX_ROOT_VERSES = 400           # the root brief lists this many verses (atlas_brief.MAX_ROOT_VERSES)
LIVE_MAX_VERSES = 40            # a root this rare is counted afresh over its few verses (atlas_brief)


# ---------------------------------------------------------------------------
# The tables
# ---------------------------------------------------------------------------

# Each table: its create statement, then what it holds and what every column
# means.  The text is written into the file as its schema_notes.
TABLES = {}


def table(name, create, about, columns):
    """Register a table: its SQL, what it is, and a meaning (and units) for each column."""
    TABLES[name] = {"create": create, "about": about, "columns": columns}


table("manifest", """CREATE TABLE manifest (key TEXT PRIMARY KEY, value TEXT NOT NULL)""",
      "Where this file came from.  The workbench records it with every decision it makes, so that it can later list "
      "the decisions whose evidence has changed.",
      {"key": ("the name of the fact: dataset_file, program_version and canon_run (of the dataset), packed (when the "
               "dataset was packed), written (when this build began), module_version, evidence_format (raised when a "
               "table or column changes meaning), brief_version, translation_order, quotations_available, books_read, "
               "books_missing, verses, roots", ""),
       "value": ("the fact as text (translation_order is a JSON array of abbreviations, in the order the "
                 "renderings of word_renderings_here are written)", "")})

table("books", """CREATE TABLE books (
    book_num INTEGER PRIMARY KEY, name TEXT NOT NULL, abbreviation TEXT, testament TEXT NOT NULL,
    chapters INTEGER, verses INTEGER)""",
      "The sixty-six books in Bible order, King James numbering.",
      {"book_num": ("the book's place in the Bible, 1 to 66", ""),
       "name": ("the book's name as the atlas spells it (Psalms, Song of Solomon, 1 Samuel)", ""),
       "abbreviation": ("the short name", ""),
       "testament": ("Old or New", ""),
       "chapters": ("chapters in the book", "chapters"),
       "verses": ("verses in the book", "verses")})

table("translations", """CREATE TABLE translations (
    position INTEGER PRIMARY KEY, abbreviation TEXT NOT NULL, name TEXT, year INTEGER, date_label TEXT,
    tagged_share REAL)""",
      "The translations whose renderings word_renderings_here holds, in the one fixed order they are written in "
      "(by date, then abbreviation), the King James itself apart.",
      {"position": ("the translation's place in the order; item n of a renderings array in word_renderings_here "
                    "belongs to position n + 1", ""),
       "abbreviation": ("the translation's short name", ""),
       "name": ("its full name where the atlas has it", ""),
       "year": ("the year it was made, where known", "year"),
       "date_label": ("the date as the brief prints it ('1599', 'c. 1382')", ""),
       "tagged_share": ("the share of its words the alignment could pair with a Strong's tag, from the dataset", "share")})

table("verses", """CREATE TABLE verses (
    verse_id INTEGER PRIMARY KEY, book_num INTEGER NOT NULL, book TEXT NOT NULL, chapter INTEGER NOT NULL,
    verse INTEGER NOT NULL, reference TEXT NOT NULL UNIQUE, testament TEXT NOT NULL, kjv TEXT NOT NULL,
    original_language TEXT, original_text TEXT,
    has_disagreement INTEGER NOT NULL, excess REAL, mean_distance REAL, present INTEGER, expected INTEGER,
    missing INTEGER, merged INTEGER, lost INTEGER, rank INTEGER, ranked INTEGER, top_share REAL,
    far_a TEXT, far_b TEXT, far_distance REAL, unique_words TEXT)""",
      "Every verse of the King James Bible, with its original text and its place on the disagreement strip "
      "(the header of the verse brief).",
      {"verse_id": ("the verse's number in Bible order, as in atlas.db", ""),
       "book_num": ("the book, 1 to 66 (books.book_num)", ""),
       "book": ("the book's name", ""),
       "chapter": ("the chapter, King James numbering", ""),
       "verse": ("the verse, King James numbering", ""),
       "reference": ("'Genesis 1:2'", ""),
       "testament": ("Old or New", ""),
       "kjv": ("the King James text of the verse", ""),
       "original_language": ("Hebrew or Greek; empty where the tagged text has no such verse", ""),
       "original_text": ("the verse in the original, from the tagged text (TAHOT or the Greek New Testament)", ""),
       "has_disagreement": ("1 when the dataset has a row for the verse on the disagreement strip, else 0 and the "
                            "columns below are empty", "flag"),
       "excess": ("how much further apart the translations are on this verse than their words would predict; "
                  "empty when the verse is not ranked", "distance"),
       "mean_distance": ("the mean distance between the translations' wordings of the verse", "distance"),
       "present": ("translations that have the verse", "translations"),
       "expected": ("translations that were expected to have it", "translations"),
       "missing": ("translations that lack the verse", "translations"),
       "merged": ("translations that put the verse together with a neighbour", "translations"),
       "lost": ("translations whose text of the verse was lost in import", "translations"),
       "rank": ("the verse's place when all ranked verses are ordered by excess, 1 the furthest apart", ""),
       "ranked": ("how many verses are ranked", "verses"),
       "top_share": ("rank over ranked: 0.01 means the top one per cent", "share"),
       "far_a": ("one of the two translations furthest apart on the verse", ""),
       "far_b": ("the other", ""),
       "far_distance": ("the distance between them", "distance"),
       "unique_words": ("words found in one translation only, separated by spaces", "")})

table("verse_words", """CREATE TABLE verse_words (
    verse_id INTEGER NOT NULL, position INTEGER NOT NULL, strongs TEXT, label TEXT, form TEXT,
    form_translit TEXT, form_translit_long TEXT, parsing TEXT, gloss_here TEXT, sense_here TEXT,
    function_word INTEGER NOT NULL, content_word INTEGER NOT NULL, kjv_here TEXT, prefixes TEXT, suffixes TEXT,
    elements TEXT, PRIMARY KEY (verse_id, position)) WITHOUT ROWID""",
      "One row per original word of a verse, in text order (blocks 1 and 5 of the verse brief).  A prefix or a "
      "suffix is a column on the word it attaches to, not a row.",
      {"verse_id": ("the verse (verses.verse_id)", ""),
       "position": ("the word's place in the verse, from 1", ""),
       "strongs": ("the Strong's number of the word's root (H1254, G26); empty for a word with none", ""),
       "label": ("the number with its letters and spelling as the pages print them ('H922 בֹהוּ vohu'); this is the "
                 "form the text has, where it differs from the dictionary's (roots.script_dictionary)", ""),
       "form": ("the word as it stands in the verse, in its script, prefixes and suffixes included", ""),
       "form_translit": ("its spelling as it stands in the verse, by the atlas's rules (vavohu, not vohu)", ""),
       "form_translit_long": ("the same with the long vowels marked", ""),
       "parsing": ("the grammar in plain words ('verb, qal, perfect, third feminine singular')", ""),
       "gloss_here": ("the tagged text's gloss of the word in this verse", ""),
       "sense_here": ("the sense the word carries here: the gloss with its editorial marks, articles and "
                      "possessives taken off, to be set against root_senses; empty when the word has no gloss", ""),
       "function_word": ("1 when the word is a function word (an article, a particle) and has no blocks of its own", "flag"),
       "content_word": ("1 when the word has a Strong's number and is not a function word: the rows of "
                        "word_renderings_here and the root's tables belong to these", "flag"),
       "kjv_here": ("the King James's words for this root in this verse, a JSON array of strings", ""),
       "prefixes": ("the word's prefixes in its script, separated by ' + '", ""),
       "suffixes": ("the word's suffixes in its script, separated by ' + '", ""),
       "elements": ("the word's parts in order, a JSON array of {element, form, root, gloss}: element is prefix, "
                    "root, suffix or word", "")})

table("word_renderings_here", """CREATE TABLE word_renderings_here (
    verse_id INTEGER NOT NULL, position INTEGER NOT NULL, function_word INTEGER NOT NULL, renderings TEXT,
    PRIMARY KEY (verse_id, position)) WITHOUT ROWID""",
      "For each content word of a verse, how each translation rendered it here (block 2 of the verse brief).  One "
      "row per word, all the translations in one JSON array, in the order of manifest.translation_order (and "
      "translations.position), so the file stays small; unpack a row when a verse is shown.",
      {"verse_id": ("the verse (verses.verse_id)", ""),
       "position": ("the word (verse_words.position)", ""),
       "function_word": ("1 when the King James renders the root here by a function word, which the alignment sets "
                         "aside; renderings is then empty and there is nothing to pair", "flag"),
       "renderings": ("a JSON array with one item per translation, in translation order: an array of strings is "
                      "the rendering(s) paired with the word (each once); null is '(no such verse)'; "
                      "{\"u\": [...]} is '(no word paired)' with the words of the verse left unpaired, as the brief "
                      "prints them; false means the translation does not hold the book at all", "")})

table("roots", """CREATE TABLE roots (
    strongs TEXT PRIMARY KEY, language TEXT, label TEXT NOT NULL, script TEXT, translit TEXT, translit_long TEXT,
    script_dictionary TEXT, translit_dictionary TEXT, attested_share REAL, lexicon_word TEXT, kjv_glosses TEXT,
    definition TEXT, has_lexicon INTEGER NOT NULL, count_ot INTEGER, count_nt INTEGER, bible_count INTEGER,
    books_reached INTEGER, has_weight INTEGER NOT NULL, home_book TEXT, home_count INTEGER, home_keyness REAL,
    hapax INTEGER, rare INTEGER, septuagint TEXT, across TEXT, across_verses INTEGER, senses_distinct INTEGER)""",
      "One row per Strong's number: its forms, its lexicon entry, how often it is used and where, and whether it "
      "is a hapax or rare (blocks 1 and 7 of the verse brief).",
      {"strongs": ("the number (H3722, G2435)", ""),
       "language": ("Hebrew, Aramaic or Greek", ""),
       "label": ("the number with the letters and spelling the pages print ('H3722 כִּפֶּר kipper')", ""),
       "script": ("the letters as the pages print them: the form the text has where it differs from the dictionary's", ""),
       "translit": ("the spelling as the pages print it (vohu)", ""),
       "translit_long": ("the same with the long vowels marked", ""),
       "script_dictionary": ("the dictionary's letters where they differ from script (בֹּהוּ), else empty", ""),
       "translit_dictionary": ("the dictionary's spelling where it differs from translit (bohu), else empty", ""),
       "attested_share": ("the share of the number's words that the printed form holds, where it is not the "
                          "dictionary's; empty otherwise", "share"),
       "lexicon_word": ("the lexicon's word for the number", ""),
       "kjv_glosses": ("the glosses Strong's gives from the King James", ""),
       "definition": ("Strong's definition", ""),
       "has_lexicon": ("1 when the lexicon has an entry for the number", "flag"),
       "count_ot": ("uses in the Old Testament (the weight of the word, summed over its books)", "uses"),
       "count_nt": ("uses in the New Testament", "uses"),
       "bible_count": ("uses in the Bible", "uses"),
       "books_reached": ("books the word occurs in", "books"),
       "has_weight": ("1 when the atlas has weights for the word", "flag"),
       "home_book": ("the book where the word is most at home (highest keyness)", ""),
       "home_count": ("its uses there", "uses"),
       "home_keyness": ("how strongly the word belongs to that book", "keyness"),
       "hapax": ("1 when the word occurs once in the Bible", "flag"),
       "rare": ("1 when the word occurs five times or fewer in the Bible", "flag"),
       "septuagint": ("the direction of the Septuagint map for the number: 'Hebrew to Greek' or 'Greek from "
                      "Hebrew'; empty when there is no map", ""),
       "across": ("how the renderings across the Bible were found: 'table' (the renderings table), 'live' (counted "
                  "afresh over the few verses of a rare word), 'too_rare' (in neither), 'none' (no renderings tables)", ""),
       "across_verses": ("for a live count, the verses it was counted over", "verses"),
       "senses_distinct": ("the number of different glosses in root_senses", "")})

table("root_renderings", """CREATE TABLE root_renderings (
    strongs TEXT NOT NULL, seq INTEGER NOT NULL, translation TEXT NOT NULL, date_label TEXT, tagged_share REAL,
    leading TEXT, share REAL, renderings INTEGER, words INTEGER, tagged INTEGER, others TEXT,
    PRIMARY KEY (strongs, seq)) WITHOUT ROWID""",
      "How each translation rendered a root across the Bible (block 3 of the verse brief): the leading rendering "
      "and its share, the number of different renderings and of different words once the folds are made, "
      "and the next commonest.",
      {"strongs": ("the root (roots.strongs)", ""),
       "seq": ("the row's place in date order, from 1", ""),
       "translation": ("the translation (the King James appears here as KJV)", ""),
       "date_label": ("its date as the brief prints it", ""),
       "tagged_share": ("the share of the translation's words that were tagged", "share"),
       "leading": ("the translation's commonest rendering of the root", ""),
       "share": ("the leading rendering's share of the root's tagged uses in the translation", "share"),
       "renderings": ("how many different renderings the translation has for the root", "renderings"),
       "words": ("how many different words they come to once spellings and inflections are folded", "words"),
       "tagged": ("the root's tagged uses in the translation", "uses"),
       "others": ("up to three more renderings with their counts, a JSON array of [rendering, count]", "")})

table("root_kjv", """CREATE TABLE root_kjv (
    strongs TEXT NOT NULL, seq INTEGER NOT NULL, rendering TEXT NOT NULL, count INTEGER NOT NULL,
    PRIMARY KEY (strongs, seq)) WITHOUT ROWID""",
      "The King James's own renderings of a root, commonest first (block 3).",
      {"strongs": ("the root", ""), "seq": ("the place in the order, from 1", ""),
       "rendering": ("the King James word", ""), "count": ("uses", "uses")})

table("root_septuagint", """CREATE TABLE root_septuagint (
    strongs TEXT NOT NULL, rank INTEGER NOT NULL, other TEXT NOT NULL, share REAL, PRIMARY KEY (strongs, rank)) WITHOUT ROWID""",
      "Per Hebrew root the Greek words that render it in the Septuagint with their strengths; per Greek root the "
      "Hebrew roots it renders (block 4).  Only the strongest six are kept, as the brief keeps them.",
      {"strongs": ("the root", ""), "rank": ("1 the strongest", ""),
       "other": ("the other side: a Greek Strong's number or a Greek lemma written 'L:lemma' for a Hebrew root, a "
                 "Hebrew Strong's number for a Greek root", ""),
       "share": ("the share of the Hebrew root's renderings the Greek word has; for a Greek root, its share of the "
                 "uses of the Hebrew root", "share")})

table("verse_septuagint", """CREATE TABLE verse_septuagint (
    verse_id INTEGER NOT NULL, position INTEGER NOT NULL, strongs TEXT, greek TEXT, form TEXT, lemma TEXT,
    score REAL, PRIMARY KEY (verse_id, position)) WITHOUT ROWID""",
      "The Greek the Septuagint has in a verse for each Hebrew content word, where the verse exists in Greek.  For a "
      "rare root this is the only trustworthy Greek.  The Greek word is the one of the verse that the Hebrew to "
      "Greek map scores best for the root (both directions of the map).",
      {"verse_id": ("the verse", ""), "position": ("the Hebrew word (verse_words.position)", ""),
       "strongs": ("its root", ""),
       "greek": ("the Greek root of the word found; empty when the verse is in the Septuagint but no word of the "
                 "map renders the root", ""),
       "form": ("the Greek word as it stands in the verse", ""),
       "lemma": ("its lemma", ""),
       "score": ("forward share times backward share of the pairing; 0 when no word was found", "score")})

table("root_senses", """CREATE TABLE root_senses (
    strongs TEXT NOT NULL, rank INTEGER NOT NULL, gloss TEXT NOT NULL, count INTEGER NOT NULL,
    PRIMARY KEY (strongs, rank)) WITHOUT ROWID""",
      "Per root each distinct gloss of the tagged text with its count, commonest first (block 6).  The glosses "
      "are cleaned: editorial marks, articles and possessives before the gloss and a closing 'of' are taken away, "
      "so 'a land of' and 'land' are one sense.",
      {"strongs": ("the root", ""), "rank": ("1 the commonest", ""), "gloss": ("the sense", ""),
       "count": ("the tagged uses with that gloss", "uses")})

table("root_company", """CREATE TABLE root_company (
    strongs TEXT NOT NULL, scope TEXT NOT NULL, rank INTEGER NOT NULL, companion TEXT NOT NULL,
    companion_form TEXT, count INTEGER, pull REAL, PRIMARY KEY (strongs, scope, rank)) WITHOUT ROWID""",
      "Per root, per book and for the whole Bible, its five strongest neighbours with their pull (block 7).  The "
      "atlas keeps neighbours for each book and for the Bible, not for each testament; a testament's company is not "
      "in the tables the brief reads.",
      {"strongs": ("the root", ""), "scope": ("a book's name, or Bible", ""),
       "rank": ("1 the strongest pull", ""), "companion": ("the neighbouring root", ""),
       "companion_form": ("the atlas's word for it (the King James word of the lexicon form)", ""),
       "count": ("times the two stand near each other in the scope", "times"),
       "pull": ("how much more often than chance the two stand together (rounded to one place)", "pull")})

table("sets", """CREATE TABLE sets (
    set_id INTEGER PRIMARY KEY, scope TEXT, norm TEXT, scale TEXT, window_size INTEGER, size INTEGER, roots TEXT,
    words TEXT, support INTEGER, stretches INTEGER, expected REAL, lift REAL, keyness REAL, kind TEXT)""",
      "The closed word sets of the dataset's latest run: constellations (words that keep company), frames and "
      "set phrases (block 7).",
      {"set_id": ("the set's number in the dataset", ""),
       "scope": ("the book, or Old or New, the set was found in", ""),
       "norm": ("what it is measured against: the book, the testament, the Bible", ""),
       "scale": ("window, chapter or book: the stretch of text the words were gathered from", ""),
       "window_size": ("the window in verses", "verses"), "size": ("words in the set", "words"),
       "roots": ("the roots, separated by spaces", ""), "words": ("their King James words, separated by commas", ""),
       "support": ("windows in which the set stands", "windows"),
       "stretches": ("separate stretches of text it covers", "stretches"),
       "expected": ("windows expected by chance", "windows"), "lift": ("support over expected", "ratio"),
       "keyness": ("how strongly the set belongs to its scope", "keyness"),
       "kind": ("constellation, frame or phrase", "")})

table("set_members", """CREATE TABLE set_members (
    set_id INTEGER NOT NULL, root TEXT NOT NULL, word TEXT, position INTEGER, PRIMARY KEY (set_id, root)) WITHOUT ROWID""",
      "The roots of each closed set.",
      {"set_id": ("the set", ""), "root": ("the root", ""), "word": ("its word", ""), "position": ("its place in the set", "")})

table("set_windows", """CREATE TABLE set_windows (
    set_id INTEGER NOT NULL, book TEXT NOT NULL, start_chapter INTEGER, start_verse INTEGER, end_chapter INTEGER,
    end_verse INTEGER, start_id INTEGER, end_id INTEGER)""",
      "The places where each closed set stands, as stretches of verses.  Join to verses by verse_id between "
      "start_id and end_id, or use the view verse_sets.",
      {"set_id": ("the set", ""), "book": ("the book", ""),
       "start_chapter": ("the first chapter", ""), "start_verse": ("the first verse", ""),
       "end_chapter": ("the last chapter", ""), "end_verse": ("the last verse", ""),
       "start_id": ("verses.verse_id of the first verse", ""), "end_id": ("verses.verse_id of the last verse", "")})

table("root_counts", """CREATE TABLE root_counts (
    strongs TEXT NOT NULL, book TEXT NOT NULL, count INTEGER NOT NULL, verses_reached INTEGER, chapters_reached INTEGER,
    keyness REAL, PRIMARY KEY (strongs, book)) WITHOUT ROWID""",
      "Per root per book its count, so that a translator working through a book sees the root's weight there "
      "(block 7).  A root absent from a book has no row.",
      {"strongs": ("the root", ""), "book": ("the book", ""), "count": ("uses in the book", "uses"),
       "verses_reached": ("verses of the book the word's influence reaches", "verses"),
       "chapters_reached": ("chapters it reaches", "chapters"),
       "keyness": ("how strongly the word belongs to the book", "keyness")})

table("root_verses", """CREATE TABLE root_verses (
    strongs TEXT NOT NULL, seq INTEGER NOT NULL, verse_id INTEGER NOT NULL, reference TEXT NOT NULL, kjv_word TEXT,
    PRIMARY KEY (strongs, seq)) WITHOUT ROWID""",
      "Every verse a root occurs in, in Bible order, with the King James's word there (the root brief's list).",
      {"strongs": ("the root", ""), "seq": ("the place in Bible order, from 1", ""),
       "verse_id": ("the verse", ""), "reference": ("its reference", ""),
       "kjv_word": ("the King James's words for the root there, a JSON array of strings", "")})

table("verse_echoes", """CREATE TABLE verse_echoes (
    verse_id INTEGER NOT NULL, seq INTEGER NOT NULL, partner TEXT NOT NULL, partner_id INTEGER, kind TEXT, grade INTEGER,
    phrase TEXT, roots TEXT, here TEXT, there TEXT, greek_confirmed INTEGER, greek_run TEXT,
    PRIMARY KEY (verse_id, seq)) WITHOUT ROWID""",
      "Every echo between two verses, in both directions (block 8): a verse and each other verse that shares a "
      "phrase with it, the longest phrase kept for each partner.  The atlas has one kind of echo, a shared phrase, "
      "and its grade is the phrase's length in words; the Greek side tells whether the Greek of the two verses "
      "shares a run of two words or more.",
      {"verse_id": ("the verse the echo is heard in", ""), "seq": ("the echo's place, longest phrase first", ""),
       "partner": ("the other verse's reference", ""), "partner_id": ("its verse_id", ""),
       "kind": ("phrase", ""), "grade": ("words in the shared phrase", "words"),
       "phrase": ("the phrase as the King James has it", ""),
       "roots": ("the Strong's numbers among the phrase's words, a JSON array", ""),
       "here": ("this verse's King James text with the shared words in « »", ""),
       "there": ("the partner's text with the shared words in « »", ""),
       "greek_confirmed": ("1 when the Greek of the two verses shares a run of two content words or more, 0 when "
                           "it shares none, empty when either verse has no Greek here", "flag"),
       "greek_run": ("the shared run of Greek words (lemmas), a JSON array", "")})

table("verse_quotations", """CREATE TABLE verse_quotations (
    seq INTEGER PRIMARY KEY, here TEXT, there TEXT, verdict TEXT, quotation INTEGER, both_words TEXT,
    septuagint_only TEXT, hebrew_only TEXT, votes INTEGER, greek_nt TEXT, greek_lxx TEXT, hebrew TEXT)""",
      "The quotation study's pairs: a verse of the New Testament (here) and the Old Testament verse it quotes or is "
      "read against (there), with the study's verdict and the Greek and Hebrew texts (block 8).  A verse's "
      "quotations are the rows where it is here or there.",
      {"seq": ("the pair's place in the study's list", ""),
       "here": ("the verse that quotes", ""), "there": ("the verse quoted", ""),
       "verdict": ("agree, septuagint, masoretic, mixed or free: which text the quotation follows", ""),
       "quotation": ("1 when the study counts the pair as a quotation", "flag"),
       "both_words": ("words the quotation shares with both the Hebrew and the Septuagint", ""),
       "septuagint_only": ("words it shares with the Septuagint only", ""),
       "hebrew_only": ("words it shares with the Hebrew only", ""),
       "votes": ("the votes the study counted for the pair", ""),
       "greek_nt": ("the New Testament verse in Greek", ""), "greek_lxx": ("the Septuagint verse in Greek", ""),
       "hebrew": ("the Hebrew verse", "")})

table("verse_formulas", """CREATE TABLE verse_formulas (
    verse_id INTEGER NOT NULL, seq INTEGER NOT NULL, phrase TEXT, units TEXT, verses INTEGER, others TEXT,
    PRIMARY KEY (verse_id, seq)) WITHOUT ROWID""",
      "The set phrases of a verse that recur elsewhere, longest first, with some of their other occurrences "
      "(block 9).  At most ten per verse and twelve other verses per phrase, as the brief prints them.",
      {"verse_id": ("the verse", ""), "seq": ("the place in the verse's list", ""),
       "phrase": ("the phrase as the King James has it", ""), "units": ("the phrase as the atlas keys it", ""),
       "verses": ("verses in the Bible that hold it", "verses"),
       "others": ("the first of those verses' references, a JSON array", "")})

table("sources", """CREATE TABLE sources (
    position INTEGER, name TEXT, supplies TEXT, license TEXT, credit TEXT, adapted TEXT)""",
      "The dataset's sources table, copied whole, so that the workbench can print the credits and licences of "
      "what it rests on.",
      {"position": ("the source's place in the list", ""), "name": ("the source", ""),
       "supplies": ("what it supplies", ""), "license": ("its licence", ""),
       "credit": ("the credit line", ""), "adapted": ("what Word Atlas has done to it", "")})

table("schema_notes", """CREATE TABLE schema_notes (
    table_name TEXT NOT NULL, column_name TEXT NOT NULL, meaning TEXT NOT NULL, units TEXT)""",
      "What every table and column of this file holds, in plain words.  The workbench reads it as documentation.  "
      "A row with an empty column_name describes the table.",
      {"table_name": ("a table or view of this file", ""), "column_name": ("a column, or empty for the table itself", ""),
       "meaning": ("what it holds", ""), "units": ("the unit of a number", "")})

VIEWS = {
    "verse_sets": ("CREATE VIEW verse_sets AS SELECT v.verse_id, s.set_id, s.scope, s.kind, s.norm, s.keyness, s.size, "
                   "s.words FROM verses v JOIN set_windows w ON v.verse_id BETWEEN w.start_id AND w.end_id "
                   "JOIN sets s ON s.set_id = w.set_id",
                   "Which constellations, frames and phrases each verse's window belongs to, with the set's words "
                   "(block 7).  A view over set_windows, so that the file does not hold five million rows.",
                   {"verse_id": ("the verse", ""), "set_id": ("the set (sets.set_id)", ""), "scope": ("its scope", ""),
                    "kind": ("constellation, frame or phrase", ""), "norm": ("what it is measured against", ""),
                    "keyness": ("how strongly it belongs to its scope", "keyness"), "size": ("words in it", "words"),
                    "words": ("the set's words", "")}),
}

INDEXES = [
    "CREATE INDEX verse_words_strongs ON verse_words (strongs)",
    "CREATE INDEX root_verses_verse ON root_verses (verse_id)",
    "CREATE INDEX set_members_root ON set_members (root, set_id)",
    "CREATE INDEX set_windows_set ON set_windows (set_id)",
    "CREATE INDEX set_windows_book ON set_windows (book, start_id, end_id)",
    "CREATE INDEX sets_scope ON sets (scope, kind)",
    "CREATE INDEX verse_quotations_here ON verse_quotations (here)",
    "CREATE INDEX verse_quotations_there ON verse_quotations (there)",
    "CREATE INDEX verse_echoes_partner ON verse_echoes (partner_id)",
]


def create_schema(db, indexes=True):
    """Make every table (and the view and indexes) in an empty database."""
    for name, t in TABLES.items():
        db.execute(t["create"])
    if indexes:
        for sql in INDEXES:
            db.execute(sql)
        for name, (sql, _about, _cols) in VIEWS.items():
            db.execute(sql)


def schema_note_rows():
    """[(table, column, meaning, units)] for every table and view."""
    rows = []
    for name, t in TABLES.items():
        rows.append((name, "", t["about"], ""))
        rows += [(name, c, m, u) for c, (m, u) in t["columns"].items()]
    for name, (_sql, about, cols) in VIEWS.items():
        rows.append((name, "", about, ""))
        rows += [(name, c, m, u) for c, (m, u) in cols.items()]
    return rows


def js(value):
    """A value as compact JSON text (the small lists the tables keep in a column)."""
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def now():
    return time.strftime("%Y-%m-%d %H:%M:%S")


# ---------------------------------------------------------------------------
# The sources of a build
# ---------------------------------------------------------------------------

def results_from(path, scratch):
    """
    The path of a results.db and the dataset's manifest (a dict) given a .wadb
    or a results.db.  A .wadb is unzipped into the scratch folder.
    """
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
            manifest = json.loads(z.read("manifest.json").decode("utf-8")) if "manifest.json" in names else {}
            z.extract("results.db", scratch)
        return os.path.join(scratch, "results.db"), manifest
    return path, {}


def program_paths(program_dir):
    """The databases and files the brief reads, under the program's folder."""
    import atlas_brief as B
    join = lambda *p: os.path.join(program_dir, *p)
    return {"atlas": join("atlas.db"), "lxx": join("lxx.db"), "cache": join("renderings_cache.db"),
            "metadata": join("metadata.db"), "map_path": join("Eval_data", "results", "hebrew_greek_map.json.gz"),
            "readings": join("Eval_data", "results", "hebrew_readings.json")}


# ---------------------------------------------------------------------------
# The two passes (each runs in a process of its own and writes a part file)
# ---------------------------------------------------------------------------

_STATE = {}


def _brief(results_path, program_dir):
    """The Brief this process uses (made once per process and kept: its caches are the point)."""
    key = (results_path, program_dir)
    if _STATE.get("key") != key:
        import atlas_brief as B
        sys.path.insert(0, program_dir)
        paths = program_paths(program_dir)
        src = B.Sources(atlas=paths["atlas"], lxx=paths["lxx"], results=results_path, cache=paths["cache"],
                        workbench=None, map_path=paths["map_path"], readings=paths["readings"],
                        metadata=paths["metadata"])
        _STATE["key"] = key
        _STATE["src"] = src
        _STATE["brief"] = B.Brief(src)
        _STATE["verse_pass"] = None
    return _STATE["src"], _STATE["brief"]


def _verse_pass_brief(results_path, program_dir):
    """A Brief for the verse pass: the root-level blocks are left to the root pass, so they are not built here."""
    src, brief = _brief(results_path, program_dir)
    if _STATE.get("verse_pass") is None:
        import atlas_brief as B

        class VersePass(B.Brief):
            """Builds only what belongs to a verse: the root's own blocks come from the root pass."""
            def definition(self, root):
                return None

            def across(self, root):
                return None

            def senses(self, root, gloss_here):
                return {"glosses": [], "distinct": 0, "here": B.clean_gloss(gloss_here) if gloss_here else None}

            def company(self, root, book, chapter=None, verse=None):
                return {"book": [], "bible": [], "sets": []}

            def weight(self, root, book):
                return {}

        vp = VersePass(src)
        _STATE["verse_pass"] = vp
    return src, _STATE["verse_pass"]


def _new_part(path):
    """An empty part file with every table (no indexes: the merge makes them)."""
    if os.path.exists(path):
        os.remove(path)
    db = sqlite3.connect(path)
    db.execute("PRAGMA journal_mode = OFF")
    db.execute("PRAGMA synchronous = OFF")
    create_schema(db, indexes=False)
    return db


def _insert(db, name, rows):
    """Insert rows into a table, as many columns as the rows have."""
    if rows:
        db.executemany(f"INSERT OR REPLACE INTO {name} VALUES ({','.join('?' * len(rows[0]))})", rows)


def _formulas_cached(vp):
    """The brief's formulas(), with the other verses of each phrase looked up once however often the phrase recurs."""
    import atlas_brief as B
    from atlas_text import has_substance
    cache = {}

    def others_of(a, phrase):
        if phrase not in cache:
            cache[phrase] = [r for (r,) in a.execute(
                "SELECT reference FROM verses WHERE phrase_string LIKE ? ORDER BY verse_id LIMIT ?",
                (f"% {phrase} %", B.MAX_OTHERS + 1))]
        return cache[phrase]

    def formulas(book, chapter, verse):
        a = vp.src.atlas
        if a is None:
            return None
        row = a.execute("SELECT phrase_string, word_string FROM verses WHERE book = ? AND chapter = ? AND verse = ?",
                        (book, chapter, verse)).fetchone()
        if not row:
            return []
        units = row[0].split()
        found = {}
        for n in range(5, 1, -1):
            for i in range(len(units) - n + 1):
                phrase = " ".join(units[i:i + n])
                hit = a.execute("SELECT verses_total, display FROM ngrams WHERE phrase = ?", (phrase,)).fetchone()
                if hit and hit[0] >= 2 and has_substance(hit[1]):
                    if any(phrase in longer and f[0] == hit[0] for longer, f in found.items()):
                        continue
                    found[phrase] = hit
        ref = f"{book} {chapter}:{verse}"
        out = []
        for phrase, (total, display) in sorted(found.items(), key=lambda kv: (-len(kv[0].split()), kv[1][0]))[:B.MAX_FORMULAS]:
            others = [r for r in others_of(a, phrase) if r != ref][:B.MAX_OTHERS]
            out.append({"phrase": display, "units": phrase, "verses": total, "others": others})
        return out
    return formulas


def verse_task(args):
    """
    The verse pass for some books: for every verse the brief's verse-level
    parts, shredded into rows in a part file.  Returns (part path, verses done).
    """
    results_path, program_dir, part_path, books, progress = args[:5]
    refs = args[5] if len(args) > 5 else None             # only these verses (for tests)
    src, vp = _verse_pass_brief(results_path, program_dir)
    if "formulas" not in _STATE:
        _STATE["formulas"] = _formulas_cached(vp)
    vp.formulas = _STATE["formulas"]
    a = src.atlas
    ids = {ref: vid for vid, ref in a.execute("SELECT verse_id, reference FROM verses")}
    book_num = {name: i + 1 for i, (name, _t) in enumerate(src.books())}
    db = _new_part(part_path)
    marks = ",".join("?" * len(books))
    verses = a.execute(f"SELECT verse_id, book, chapter, verse, reference FROM verses WHERE book IN ({marks}) "
                       "ORDER BY verse_id", list(books)).fetchall()
    if refs:
        verses = [v for v in verses if v[4] in set(refs)]
    # The fixed order of the translations: the same as every verse's own order
    setup = vp.translation_setup()
    abbreviations = [] if setup is None else _translation_order(vp)
    place = {abbr: i for i, abbr in enumerate(abbreviations)}
    n_done = 0
    batch = {k: [] for k in ("verses", "verse_words", "word_renderings_here", "verse_septuagint", "verse_echoes",
                             "verse_formulas")}
    for vid, book, chapter, verse, ref in verses:
        d = vp.verse(ref)
        h = d["header"]
        dis = h["disagreement"] or {}
        orig = h["original"] or {}
        fur = dis.get("furthest") or [None, None, None]
        batch["verses"].append((
            vid, book_num[book], book, chapter, verse, ref, vp.testament(book), h["kjv"], orig.get("language"),
            orig.get("text"), 1 if h["disagreement"] is not None else 0, dis.get("excess"), dis.get("mean_distance"),
            dis.get("present"), dis.get("expected"), dis.get("missing"), dis.get("merged"), dis.get("lost"),
            dis.get("rank"), dis.get("ranked"), dis.get("top_share"), fur[0], fur[1], fur[2],
            " ".join(dis["unique_words"]) if h["disagreement"] is not None else None))
        for b in d["words"]:
            content = 1 if "in_verse" in b else 0
            els = b["elements"]
            batch["verse_words"].append((
                vid, b["position"], b["strongs"], b["label"], b["form"], b["form_translit"], b["form_translit_long"],
                b["parsing"], b["gloss_here"], (b["senses"] or {}).get("here") if content and b.get("senses") else None,
                1 if b["function_word"] else 0, content, js(b["kjv_here"]),
                " + ".join((e["form"] or "") for e in els if e["element"] == "prefix"),
                " + ".join((e["form"] or "") for e in els if e["element"] == "suffix"), js(els)))
            if not content:
                continue
            iv = b["in_verse"]
            if isinstance(iv, dict):
                batch["word_renderings_here"].append((vid, b["position"], 1, None))
            elif iv is None:
                batch["word_renderings_here"].append((vid, b["position"], 0, None))
            else:
                items = [False] * len(abbreviations)
                for e in iv:
                    if e["status"] == "paired":
                        items[place[e["translation"]]] = e["rendering"]
                    elif e["status"] == "no such verse":
                        items[place[e["translation"]]] = None
                    else:
                        items[place[e["translation"]]] = {"u": e.get("unpaired", [])}
                batch["word_renderings_here"].append((vid, b["position"], 0, js(items)))
            sx = b.get("septuagint")
            if sx and sx["direction"] == "Hebrew to Greek" and sx["here"]:
                g = sx["here"][0]
                batch["verse_septuagint"].append((vid, b["position"], b["strongs"], g["greek"], g["form"], g["lemma"],
                                                  g["score"]))
        for i, e in enumerate(d["echoes"] or [], 1):
            g = e["greek"]
            batch["verse_echoes"].append((
                vid, i, e["partner"], ids.get(e["partner"]), "phrase", e["words"], e["phrase"], js(e["roots"]),
                e["here"], e["there"], None if g["confirmed"] is None else (1 if g["confirmed"] else 0), js(g["run"])))
        for i, f in enumerate(d["formulas"] or [], 1):
            batch["verse_formulas"].append((vid, i, f["phrase"], f["units"], f["verses"], js(f["others"])))
        n_done += 1
        if n_done % 200 == 0:
            for name, rows in batch.items():
                _insert(db, name, rows)
                rows.clear()
            db.commit()
            if progress is not None:
                progress.put(("verses", 200))
    for name, rows in batch.items():
        _insert(db, name, rows)
    db.commit()
    db.close()
    if progress is not None:
        progress.put(("verses", n_done % 200))
    return part_path, n_done


def _translation_order(vp):
    """The abbreviations of every translation in the one fixed order (by date, then abbreviation), the King James apart."""
    import atlas_renderings as R
    setup = vp.translation_setup()
    years = setup["years"]
    abbrs = [abbr for _tid, abbr, _name in setup["translations"] if abbr != R.BASE]
    return sorted(set(abbrs), key=lambda a: (years.get(a) or 9999, a))


def _companion_form(src, x):
    """The atlas's word for a neighbour, taken back out of the brief's 'form label' text."""
    if re.match(r"^[HG]\d+$", x["root"]):
        return x["shown"][:-(len(src.label(x["root"])) + 1)]
    return x["shown"]


def root_task(args):
    """
    The root pass for some roots: everything about a root that does not depend
    on a verse, built by the brief's own methods.  Returns (part path, roots done).
    """
    results_path, program_dir, part_path, roots, progress = args
    import atlas_brief as B
    src, b = _brief(results_path, program_dir)
    a, r = src.atlas, src.results
    db = _new_part(part_path)
    lang = {}
    for conn in (r, src.metadata):
        if B.has_table(conn, "lexicon_forms") and not lang:
            have = {c[1] for c in conn.execute("PRAGMA table_info(lexicon_forms)")}
            share = "attested_share" if "attested_share" in have else "NULL"
            lang = {s: (l, sh) for s, l, sh in conn.execute(f"SELECT strongs, language, {share} FROM lexicon_forms")}
    batch = {k: [] for k in ("roots", "root_renderings", "root_kjv", "root_septuagint", "root_senses", "root_company",
                             "root_counts", "root_verses")}
    verse_id = {}
    n_done = 0
    for root in roots:
        f = src.forms().get(root)
        dictionary = getattr(src, "_dictionary", {}).get(root)
        d = b.definition(root)
        across = b.across(root)
        if across is not None and not across["in_table"]:
            across = b.across_live(root, b.root_refs(root)) or across
        if across is None:
            status = "none"
        elif across.get("live"):
            status = "live"
        elif across["in_table"]:
            status = "table"
        else:
            status = "too_rare"
        if across:
            for i, t in enumerate(across["by_translation"], 1):
                batch["root_renderings"].append((root, i, t["translation"], t["date"], t["tagged_share"], t["leading"],
                                                 t["share"], t["renderings"], t["words"], t["tagged"], js(t["others"])))
            for i, (w, n) in enumerate(across["kjv"], 1):
                batch["root_kjv"].append((root, i, w, n))
        sx = b.septuagint(root, None, None, None)
        if sx:
            for i, x in enumerate(sx["renderings"], 1):
                batch["root_septuagint"].append((root, i, x.get("greek") or x.get("hebrew"), x["share"]))
        counts = b.sense_counts(root)
        if counts is not None:
            for i, (g, n) in enumerate(counts.most_common(), 1):
                batch["root_senses"].append((root, i, g, n))
        # The neighbours in each book that has any, and in the Bible
        scopes = [s for (s,) in a.execute("SELECT DISTINCT scope FROM pairs WHERE focus = ?", (root,)) if s != "Bible"]
        for scope in scopes:
            for i, x in enumerate(b.company_pairs(root, scope)["book"], 1):
                batch["root_company"].append((root, scope, i, x["root"], _companion_form(src, x), x["count"], x["pull"]))
        for i, x in enumerate(b.company_pairs(root, "")["bible"], 1):
            batch["root_company"].append((root, "Bible", i, x["root"], _companion_form(src, x), x["count"], x["pull"]))
        w = b.weight(root, "")
        wb = a.execute("SELECT book, weight, verses_reached, chapters_reached, keyness FROM word_book WHERE root = ?",
                       (root,)).fetchall()
        for book, weight, vr, cr, kn in wb:
            batch["root_counts"].append((root, book, weight, vr, cr, kn))
        testament = dict(src.books())
        ot = sum(x[1] for x in wb if testament.get(x[0]) == "Old")
        nt = sum(x[1] for x in wb if testament.get(x[0]) == "New")
        home = w.get("home") or {}
        batch["roots"].append((
            root, (lang.get(root) or (None, None))[0], src.label(root), f[0] if f else None, f[1] if f else None,
            f[2] if f else None, dictionary[0] if dictionary else None, dictionary[1] if dictionary else None,
            (lang.get(root) or (None, None))[1], d["lexicon_word"] if d else None, d["kjv_glosses"] if d else None,
            d["definition"] if d else None, 1 if d else 0, ot, nt, w.get("bible"), w.get("books"),
            1 if "bible" in w else 0, home.get("book"), home.get("count"), home.get("keyness"),
            (1 if w.get("hapax") else 0) if "bible" in w else None, (1 if w.get("rare") else 0) if "bible" in w else None,
            sx["direction"] if sx else None, status, across.get("verses") if across else None,
            len(counts) if counts is not None else None))
        for seq, (vid, book, chapter, verse, ref) in enumerate(a.execute(
                "SELECT DISTINCT v.verse_id, v.book, v.chapter, v.verse, v.reference FROM tokens t JOIN verses v "
                "USING (verse_id) WHERE t.root = ? ORDER BY v.verse_id", (root,)).fetchall(), 1):
            batch["root_verses"].append((root, seq, vid, ref, js(b.kjv_here(book, chapter, verse, root))))
        n_done += 1
        if n_done % 100 == 0:
            for name, rows in batch.items():
                _insert(db, name, rows)
                rows.clear()
            db.commit()
            if progress is not None:
                progress.put(("roots", 100))
    for name, rows in batch.items():
        _insert(db, name, rows)
    db.commit()
    db.close()
    if progress is not None:
        progress.put(("roots", n_done % 100))
    return part_path, n_done


def light_root_task(args):
    """The roots outside a trial build's focus: only their forms and label, so that the briefs print the same words."""
    results_path, program_dir, part_path, roots, _progress = args
    import atlas_brief as B
    src, _b = _brief(results_path, program_dir)
    db = _new_part(part_path)
    lang = {}
    for conn in (src.results, src.metadata):
        if B.has_table(conn, "lexicon_forms") and not lang:
            have = {c[1] for c in conn.execute("PRAGMA table_info(lexicon_forms)")}
            share = "attested_share" if "attested_share" in have else "NULL"
            lang = {s: (l, sh) for s, l, sh in conn.execute(f"SELECT strongs, language, {share} FROM lexicon_forms")}
    rows = []
    for root in roots:
        f = src.forms().get(root)
        dictionary = getattr(src, "_dictionary", {}).get(root)
        l = lang.get(root) or (None, None)
        rows.append((root, l[0], src.label(root), f[0] if f else None, f[1] if f else None, f[2] if f else None,
                     dictionary[0] if dictionary else None, dictionary[1] if dictionary else None, l[1], None, None, None,
                     0, None, None, None, None, 0, None, None, None, None, None, None, "none", None, None))
    _insert(db, "roots", rows)
    db.commit()
    db.close()
    return part_path, 0


def roots_in_verses(results_path, program_dir, refs):
    """The Strong's numbers of the words of some verses (the tagged text's and the King James's)."""
    import atlas_brief as B
    paths = program_paths(program_dir)
    a, l = B.connect(paths["atlas"]), B.connect(paths["lxx"])
    names = [n for n, _t in a.execute("SELECT book, testament FROM books ORDER BY order_index")]
    found = set()
    for ref in refs:
        book, c, v = ref.rsplit(" ", 1)[0], *ref.rsplit(" ", 1)[1].split(":")
        found |= {r for (r,) in a.execute("SELECT DISTINCT t.root FROM tokens t JOIN verses v USING (verse_id) "
                                          "WHERE v.reference = ?", (ref,)) if r and HG.match(r)}
        found |= {r for (r,) in l.execute("SELECT DISTINCT t.root FROM tokens t JOIN verses v USING (verse_id) "
                                          "WHERE v.eng_book = ? AND v.eng_chapter = ? AND v.eng_verse = ?",
                                          (names.index(book) + 1, int(c), int(v))) if r and HG.match(r)}
    a.close()
    l.close()
    return found


def root_numbers(results_path, program_dir):
    """Every Strong's number the file keeps a row for: the forms, the lexicon, the words, the tagged texts, the map."""
    import atlas_brief as B
    paths = program_paths(program_dir)
    found = set()
    ok = lambda s: bool(s) and re.match(r"^[HG]\d+$", s)
    r = B.connect(results_path)
    if B.has_table(r, "lexicon_forms"):
        found |= {s for (s,) in r.execute("SELECT strongs FROM lexicon_forms") if ok(s)}
    a = B.connect(paths["atlas"])
    found |= {s for (s,) in a.execute("SELECT root FROM words") if ok(s)}
    found |= {s for (s,) in a.execute("SELECT number FROM lexicon") if ok(s)}
    found |= {s for (s,) in a.execute("SELECT DISTINCT companion FROM pairs") if ok(s)}
    l = B.connect(paths["lxx"])
    found |= {s for (s,) in l.execute("SELECT DISTINCT root FROM tokens WHERE root GLOB '[HG][0-9]*'") if ok(s)}
    import gzip
    if os.path.exists(paths["map_path"]):
        with gzip.open(paths["map_path"], "rt", encoding="utf-8") as fh:
            m = json.load(fh).get("map", {})
        found |= {k for k in m if ok(k)} | {g for gs in m.values() for g, _s in gs if ok(g)}
    for c in (r, a, l):
        c.close()
    return sorted(found, key=lambda s: (s[0], int(s[1:])))


# ---------------------------------------------------------------------------
# The whole build
# ---------------------------------------------------------------------------

def static_tables(db, results_path, program_dir, manifest, log):
    """
    The tables that are copied or counted rather than built word by word:
    books, translations, sources, sets and their places, the quotation pairs.
    Returns the translation order.
    """
    import atlas_brief as B
    import atlas_renderings as R
    paths = program_paths(program_dir)
    src = B.Sources(atlas=paths["atlas"], lxx=paths["lxx"], results=results_path, cache=paths["cache"],
                    workbench=None, map_path=paths["map_path"], readings=paths["readings"], metadata=paths["metadata"])
    brief = B.Brief(src)
    a, r = src.atlas, src.results
    # books
    names = src.books()
    abbreviations = {}
    if B.has_table(r, "kjv_books"):
        abbreviations = {n: ab for n, ab in r.execute("SELECT name, abbreviation FROM kjv_books")}
    counts = {b: (c, v) for b, c, v in a.execute("SELECT book, chapters, verses FROM books")}
    _insert(db, "books", [(i + 1, n, abbreviations.get(n), t, counts.get(n, (None, None))[0], counts.get(n, (None, None))[1])
                          for i, (n, t) in enumerate(names)])
    # translations
    setup = brief.translation_setup()
    order = []
    if setup is not None:
        order = _translation_order(brief)
        years = setup["years"]
        full = {abbr: name for _tid, abbr, name in setup["translations"]}
        share = {}
        if B.has_table(r, "renderings_translations"):
            share = dict(r.execute("SELECT translation, share FROM renderings_translations"))
        _insert(db, "translations", [(i + 1, ab, full.get(ab), years.get(ab), R.date_label(ab, years.get(ab)).strip(),
                                      share.get(ab)) for i, ab in enumerate(order)])
    # sources, copied whole
    if B.has_table(r, "sources"):
        cols = [c[1] for c in r.execute("PRAGMA table_info(sources)")]
        want = ["position", "name", "supplies", "license", "credit", "adapted"]
        _insert(db, "sources", [tuple(row) for row in r.execute(
            "SELECT " + ",".join(c if c in cols else "NULL" for c in want) + " FROM sources ORDER BY position")])
    # sets (the latest run's closed sets), their roots and their places
    if B.has_table(r, "word_sets"):
        run = r.execute("SELECT MAX(run_id) FROM word_sets").fetchone()[0]
        have = {c[1] for c in r.execute("PRAGMA table_info(word_sets)")}
        want = ["set_id", "scope", "norm", "scale", "window_size", "size", "roots", "words", "support", "stretches",
                "expected", "lift", "keyness", "kind"]
        _insert(db, "sets", [tuple(row) for row in r.execute(
            "SELECT " + ",".join(c if c in have else "NULL" for c in want) + " FROM word_sets WHERE run_id IS ? AND closed = 1",
            (run,))])
        ids = {x[0] for x in db.execute("SELECT set_id FROM sets")}
        _insert(db, "set_members", [tuple(x) for x in r.execute("SELECT set_id, root, word, position FROM word_set_members")
                                    if x[0] in ids])
        verse_id = {(b, c, v): i for i, b, c, v in a.execute("SELECT verse_id, book, chapter, verse FROM verses")}
        rows = []
        for sid, book, sc, sv, ec, ev in r.execute("SELECT set_id, book, start_chapter, start_verse, end_chapter, end_verse "
                                                   "FROM word_set_windows"):
            if sid in ids:
                rows.append((sid, book, sc, sv, ec, ev, verse_id.get((book, sc, sv)), verse_id.get((book, ec, ev))))
        _insert(db, "set_windows", rows)
    # the quotation study's pairs that the brief shows
    quotations = 0
    pairs = src.readings()
    if pairs:
        quotations = 1
        seq, rows = 0, []
        for p in pairs:
            if not (p.get("quotation") or p.get("verdict") in B.QUOTE_VERDICTS):
                continue
            seq += 1
            rows.append((seq, p.get("here"), p.get("there"), p.get("verdict"), 1 if p.get("quotation") else 0,
                         p.get("both", ""), p.get("septuagint_only", ""), p.get("hebrew_only", ""), p.get("votes"),
                         brief.original_text(p.get("here"), "GNT"), brief.original_text(p.get("there"), "LXX"),
                         brief.original_text(p.get("there"), "TAHOT")))
        _insert(db, "verse_quotations", rows)
    manifest["quotations_available"] = str(quotations)
    manifest["translation_order"] = js(order)
    manifest["books_read"] = js(src.read)
    manifest["books_missing"] = js(src.missing)
    db.commit()
    for c in (src.atlas, src.lxx, src.results, src.metadata):
        if c is not None:
            c.close()
    return order


def merge_parts(db, parts, log):
    """Copy every row of every part file into the final database."""
    for i, part in enumerate(parts):
        db.execute(f"ATTACH DATABASE '{part}' AS part{i}")
        for name in TABLES:
            if name in ("manifest", "schema_notes"):
                continue
            n = db.execute(f"SELECT COUNT(*) FROM part{i}.{name}").fetchone()[0]
            if n:
                db.execute(f"INSERT OR REPLACE INTO main.{name} SELECT * FROM part{i}.{name}")
        db.commit()
        db.execute(f"DETACH DATABASE part{i}")


def build(dataset, out, program_dir=PROGRAM_DIR, processes=2, log=print, books=None, root_limit=None, verses=None):
    """
    Write evidence.db from a dataset.  books limits the verse pass to some
    books and root_limit the root pass to the first roots (for tests).
    Returns {'seconds', 'bytes', 'verses', 'roots'}.
    """
    started = time.time()
    program_dir = os.path.abspath(program_dir)
    if program_dir not in sys.path:
        sys.path.insert(0, program_dir)
    out = os.path.abspath(out)
    folder = os.path.dirname(out) or "."
    scratch = tempfile.mkdtemp(prefix="evidence_", dir=folder)
    try:
        results_path, dataset_manifest = results_from(dataset, scratch)
        runs = dataset_manifest.get("runs") or []
        manifest = {"dataset_file": os.path.basename(dataset),
                    "program_version": dataset_manifest.get("program_version", ""),
                    "canon_run": str(runs[-1]["run_id"]) if runs else "",
                    "packed": dataset_manifest.get("packed", ""), "written": now(),
                    "module_version": MODULE_VERSION, "evidence_format": str(EVIDENCE_FORMAT)}
        try:
            import atlas_brief as B
            manifest["brief_version"] = str(B.BRIEF_VERSION)
        except ImportError:
            manifest["brief_version"] = ""
        tmp_out = out + ".building"
        if os.path.exists(tmp_out):
            os.remove(tmp_out)
        db = sqlite3.connect(tmp_out)
        db.execute("PRAGMA journal_mode = OFF")
        db.execute("PRAGMA synchronous = OFF")
        create_schema(db, indexes=False)
        log("  static tables ...")
        order = static_tables(db, results_path, program_dir, manifest, log)
        # The work: root chunks and the books, largest first, shared by the processes
        roots = root_numbers(results_path, program_dir)
        if root_limit:
            roots = roots[:root_limit]
        import atlas_brief as B
        src = B.Sources(atlas=program_paths(program_dir)["atlas"], lxx=None, results=None, cache=None, workbench=None,
                        map_path=None, readings=None, metadata=None)
        sizes = dict(src.atlas.execute("SELECT book, verses FROM books"))
        names = [n for n, _t in src.books()]
        src.atlas.close()
        todo_books = [b for b in names if not books or b in books]
        tasks = []
        focus = roots
        if verses:
            focus = sorted(set(roots) & roots_in_verses(results_path, program_dir, verses),
                           key=lambda x: (x[0], int(x[1:])))
            rest = [x for x in roots if x not in set(focus)]
            todo_books = sorted({v.rsplit(" ", 1)[0] for v in verses}, key=names.index)
            for i in range(0, len(rest), 4000):
                tasks.append((light_root_task, (results_path, program_dir, os.path.join(scratch, f"light-{i:06d}.part"),
                                                rest[i:i + 4000], None)))
        for i in range(0, len(focus), 600):
            tasks.append((root_task, (results_path, program_dir, os.path.join(scratch, f"roots-{i:06d}.part"),
                                      focus[i:i + 600], None)))
        for b in sorted(todo_books, key=lambda x: -sizes.get(x, 0)):
            tasks.append((verse_task, (results_path, program_dir,
                                       os.path.join(scratch, f"verses-{names.index(b):02d}.part"), [b], None,
                                       verses)))
        # roots first (they are the slower), so the books fill in the gaps
        tasks.sort(key=lambda t: 0 if t[0] is not verse_task else 1)
        log(f"  {len(roots)} roots in {sum(1 for t in tasks if t[0] is root_task)} chunks, "
            f"{len(todo_books)} books, {processes} processes")
        parts, done_verses, done_roots = [], 0, 0
        if processes <= 1:
            results = (fn(arg) for fn, arg in tasks)
            pool = None
        else:
            pool = multiprocessing.get_context("spawn").Pool(processes)
            results = pool.imap_unordered(_run, tasks)
        for part, n in results:
            parts.append(part)
            if os.path.basename(part).startswith(("roots", "light")):
                done_roots += n
            else:
                done_verses += n
            log(f"    {done_roots}/{len(roots)} roots, {done_verses} verses ({time.time() - started:.0f} s)")
        if pool is not None:
            pool.close()
            pool.join()
        log("  merging ...")
        merge_parts(db, sorted(parts), log)
        manifest["verses"] = str(db.execute("SELECT COUNT(*) FROM verses").fetchone()[0])
        manifest["roots"] = str(db.execute("SELECT COUNT(*) FROM roots").fetchone()[0])
        _insert(db, "manifest", sorted(manifest.items()))
        _insert(db, "schema_notes", schema_note_rows())
        for sql in INDEXES:
            db.execute(sql)
        for name, (sql, _about, _cols) in VIEWS.items():
            db.execute(sql)
        db.commit()
        db.execute("ANALYZE")
        db.commit()
        db.close()
        if os.path.exists(out):
            os.remove(out)
        os.replace(tmp_out, out)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    info = {"seconds": time.time() - started, "bytes": os.path.getsize(out), "verses": int(manifest["verses"]),
            "roots": int(manifest["roots"])}
    log(f"  wrote {out}: {info['bytes'] / 1e6:.1f} MB in {info['seconds']:.0f} s "
        f"({info['verses']} verses, {info['roots']} roots)")
    return info


def _run(task):
    """Run one task in a pool worker (a top-level function so that spawn can import it)."""
    fn, arg = task
    return fn(arg)


def rewrite_notes(path):
    """Write schema_notes again from this module's text (for when only the wording of the notes has changed)."""
    db = sqlite3.connect(path)
    db.execute("DELETE FROM schema_notes")
    _insert(db, "schema_notes", schema_note_rows())
    db.commit()
    db.close()


def size_report(path, log=print):
    """
    The size of the file with and without word_renderings_here, and the same table
    written the other way (one row per rendering), measured by writing it.
    """
    out = {"with": os.path.getsize(path)}
    folder = os.path.dirname(os.path.abspath(path))
    scratch = tempfile.mkdtemp(prefix="size_", dir=folder)
    try:
        copy = os.path.join(scratch, "without.db")
        shutil.copyfile(path, copy)
        db = sqlite3.connect(copy)
        db.execute("DROP TABLE word_renderings_here")
        db.commit()
        db.execute("VACUUM")
        db.close()
        out["without"] = os.path.getsize(copy)
        # the table the other way: one row for each rendering of each word by each translation
        src = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        order = json.loads(src.execute("SELECT value FROM manifest WHERE key = 'translation_order'").fetchone()[0])
        other = sqlite3.connect(os.path.join(scratch, "per_rendering.db"))
        other.execute("CREATE TABLE word_renderings_here (verse_id INTEGER NOT NULL, position INTEGER NOT NULL, "
                      "translation TEXT NOT NULL, status TEXT NOT NULL, rendering TEXT, "
                      "PRIMARY KEY (verse_id, position, translation)) WITHOUT ROWID")
        rows = 0
        batch = []
        for vid, pos, fw, text in src.execute("SELECT verse_id, position, function_word, renderings FROM word_renderings_here"):
            if not text:
                continue
            for abbr, item in zip(order, json.loads(text)):
                if item is False:
                    continue
                if isinstance(item, list):
                    for w in item:
                        batch.append((vid, pos, abbr, "paired", w))
                elif item is None:
                    batch.append((vid, pos, abbr, "no such verse", None))
                else:
                    batch.append((vid, pos, abbr, "no word paired", None))
            if len(batch) > 200000:
                other.executemany("INSERT OR IGNORE INTO word_renderings_here VALUES (?,?,?,?,?)", batch)
                rows += len(batch)
                batch.clear()
        other.executemany("INSERT OR IGNORE INTO word_renderings_here VALUES (?,?,?,?,?)", batch)
        rows += len(batch)
        other.commit()
        other.close()
        out["per_rendering_table"] = os.path.getsize(os.path.join(scratch, "per_rendering.db"))
        out["per_rendering_rows"] = rows
        out["json_rows"] = src.execute("SELECT COUNT(*) FROM word_renderings_here").fetchone()[0]
        src.close()
        out["with_per_rendering"] = out["without"] + out["per_rendering_table"]
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    log(f"  evidence.db: {out['with'] / 1e6:.1f} MB as built (one row per word, {out['json_rows']:,} rows)")
    log(f"  without word_renderings_here: {out['without'] / 1e6:.1f} MB")
    log(f"  with it one row per rendering: {out['with_per_rendering'] / 1e6:.1f} MB ({out['per_rendering_rows']:,} rows)")
    return out


# ---------------------------------------------------------------------------
# Reading the file: the briefs from evidence.db alone
# ---------------------------------------------------------------------------

TOP_SENSES = 8                  # glosses a brief lists (atlas_brief.TOP_SENSES)
TOP_SETS = 5                    # sets a brief lists for a word (atlas_brief.TOP_SETS)
BRIEF_VERSION = 1               # the JSON shape's version (atlas_brief.BRIEF_VERSION)
BOOK_ALIASES = {"psalm": "Psalms", "song of songs": "Song of Solomon", "canticles": "Song of Solomon"}


class EvidenceBrief:
    """
    The verse brief and the root brief, put together from evidence.db alone
    and returned as the same dicts atlas_brief.Brief returns from the
    dataset.  The file is opened read only.
    """

    def __init__(self, path):
        if not os.path.exists(path):
            raise FileNotFoundError(f"no evidence file at {path}")
        self.path = path
        self.db = sqlite3.connect("file:" + os.path.abspath(path).replace("\\", "/") + "?mode=ro", uri=True)
        self.manifest = dict(self.db.execute("SELECT key, value FROM manifest"))
        order = json.loads(self.manifest.get("translation_order", "[]"))
        dates = {a: d for a, d in self.db.execute("SELECT abbreviation, date_label FROM translations")}
        self.translations = [(a, dates.get(a, "")) for a in order]
        self._labels = None
        self._root = {}
        self._books = None

    # --- small lookups ------------------------------------------------------
    def books(self):
        """[(book name, testament)] in Bible order."""
        if self._books is None:
            self._books = list(self.db.execute("SELECT name, testament FROM books ORDER BY book_num"))
        return self._books

    def label(self, number):
        """'H6635 צָבָא tsava', or the number alone when the file knows no form."""
        if self._labels is None:
            self._labels = dict(self.db.execute("SELECT strongs, label FROM roots"))
        return self._labels.get(number, number)

    def parse_reference(self, text):
        m = re.match(r"^\s*(.+?)\s+(\d+):(\d+)\s*$", text)
        if not m:
            raise ValueError(f"'{text}' is not a reference like 'Genesis 1:2'")
        name = m.group(1).strip().lower()
        name = BOOK_ALIASES.get(name, name)
        for b, _t in self.books():
            if b.lower() == name.lower():
                return b, int(m.group(2)), int(m.group(3))
        raise ValueError(f"no book '{m.group(1)}'")

    def root_row(self, number):
        if number not in self._root:
            cur = self.db.execute("SELECT * FROM roots WHERE strongs = ?", (number,))
            row = cur.fetchone()
            self._root[number] = dict(zip([c[0] for c in cur.description], row)) if row else None
        return self._root[number]

    # --- the root-level blocks -------------------------------------------------------
    def definition(self, r):
        if not r or not r["has_lexicon"]:
            return None
        return {"lexicon_word": r["lexicon_word"], "kjv_glosses": r["kjv_glosses"], "definition": r["definition"]}

    def across(self, r):
        status = r["across"] if r else "none"
        if status == "none":
            return None
        if status == "too_rare":
            return {"in_table": False, "by_translation": [], "kjv": []}
        out = []
        for t, d, ts, lead, share, n, words, tagged, others in self.db.execute(
                "SELECT translation, date_label, tagged_share, leading, share, renderings, words, tagged, others "
                "FROM root_renderings WHERE strongs = ? ORDER BY seq", (r["strongs"],)):
            out.append({"translation": t, "date": d, "tagged_share": ts, "leading": lead, "share": share,
                        "renderings": n, "words": words, "tagged": tagged, "others": json.loads(others)})
        kjv = [[w, n] for w, n in self.db.execute("SELECT rendering, count FROM root_kjv WHERE strongs = ? ORDER BY seq",
                                                  (r["strongs"],))]
        if status == "live":
            return {"in_table": True, "live": True, "verses": r["across_verses"], "by_translation": out, "kjv": kjv}
        return {"in_table": True, "by_translation": out, "kjv": kjv}

    def greek_word(self, key):
        return key[2:] if key.startswith("L:") else self.label(key)

    def septuagint(self, r, vid=None, position=None):
        if not r or not r["septuagint"]:
            return None
        rows = self.db.execute("SELECT other, share FROM root_septuagint WHERE strongs = ? ORDER BY rank",
                               (r["strongs"],)).fetchall()
        if r["septuagint"] == "Hebrew to Greek":
            here = []
            if vid is not None:
                x = self.db.execute("SELECT greek, form, lemma, score FROM verse_septuagint WHERE verse_id = ? AND position = ?",
                                    (vid, position)).fetchone()
                if x:
                    here = [{"greek": x[0], "form": x[1], "lemma": x[2], "score": x[3]}]
            return {"direction": "Hebrew to Greek", "here": here,
                    "renderings": [{"greek": g, "shown": self.greek_word(g), "share": s} for g, s in rows]}
        return {"direction": "Greek from Hebrew", "here": [],
                "renderings": [{"hebrew": h, "shown": self.label(h), "share": s} for h, s in rows]}

    def senses(self, r, here=None):
        if not r or r["senses_distinct"] is None:
            return None
        glosses = [[g, n] for g, n in self.db.execute(
            "SELECT gloss, count FROM root_senses WHERE strongs = ? ORDER BY rank LIMIT ?", (r["strongs"], TOP_SENSES))]
        return {"glosses": glosses, "distinct": r["senses_distinct"], "here": here}

    def neighbours(self, number, scope):
        out = []
        for c, form, n, p in self.db.execute(
                "SELECT companion, companion_form, count, pull FROM root_company WHERE strongs = ? AND scope = ? "
                "ORDER BY rank", (number, scope)):
            out.append({"root": c, "shown": f"{form} {self.label(c)}" if HG.match(c) else form, "count": n, "pull": p})
        return out

    def sets(self, number, book, verse_id=None):
        """The sets of the book that hold the root (and, given a verse, whose places hold it), strongest first."""
        sql = ("SELECT s.words, s.kind, s.norm, s.keyness, s.size FROM sets s WHERE s.scope = ? AND s.set_id IN "
               "(SELECT set_id FROM set_members WHERE root = ?)")
        args = [book, number]
        if verse_id is not None:
            sql += (" AND s.set_id IN (SELECT set_id FROM set_windows WHERE book = ? AND start_id <= ? AND end_id >= ?)")
            args += [book, verse_id, verse_id]
        sql += " ORDER BY s.keyness DESC, s.set_id LIMIT ?"
        return [{"words": w, "kind": k, "norm": nm, "keyness": round(kn, 1), "size": sz}
                for w, k, nm, kn, sz in self.db.execute(sql, args + [TOP_SETS])]

    def weight(self, r, book):
        if not r or not r["has_weight"]:
            return {}
        here = self.db.execute("SELECT count FROM root_counts WHERE strongs = ? AND book = ?", (r["strongs"], book)).fetchone()
        home = {"book": r["home_book"], "count": r["home_count"], "keyness": r["home_keyness"]} if r["home_book"] else None
        return {"bible": r["bible_count"], "books": r["books_reached"], "book": here[0] if here else 0, "home": home,
                "hapax": bool(r["hapax"]), "rare": bool(r["rare"])}

    # --- the verse brief --------------------------------------------------------------------
    def in_verse(self, vid, position):
        row = self.db.execute("SELECT function_word, renderings FROM word_renderings_here WHERE verse_id = ? AND position = ?",
                              (vid, position)).fetchone()
        if row is None or (not row[0] and row[1] is None):
            return None
        if row[0]:
            return {"function_word": True}
        out = []
        for (abbr, date), item in zip(self.translations, json.loads(row[1])):
            if item is False:
                continue
            entry = {"translation": abbr, "date": date}
            if item is None:
                entry.update(rendering=[], status="no such verse")
            elif isinstance(item, list):
                entry.update(rendering=item, status="paired")
            else:
                entry.update(rendering=[], status="no word paired", unpaired=item["u"])
            out.append(entry)
        return out

    def verse(self, reference):
        book, chapter, verse = self.parse_reference(reference)
        cur = self.db.execute("SELECT * FROM verses WHERE book = ? AND chapter = ? AND verse = ?", (book, chapter, verse))
        row = cur.fetchone()
        if row is None:
            raise ValueError(f"no verse {book} {chapter}:{verse}")
        v = dict(zip([c[0] for c in cur.description], row))
        vid = v["verse_id"]
        head = {"reference": v["reference"], "kjv": v["kjv"],
                "original": {"language": v["original_language"], "text": v["original_text"]} if v["original_text"] else None,
                "disagreement": None}
        if v["has_disagreement"]:
            head["disagreement"] = {
                "excess": v["excess"], "mean_distance": v["mean_distance"], "present": v["present"],
                "expected": v["expected"], "missing": v["missing"], "merged": v["merged"], "lost": v["lost"],
                "rank": v["rank"], "ranked": v["ranked"], "top_share": v["top_share"],
                "furthest": [v["far_a"], v["far_b"], v["far_distance"]], "unique_words": (v["unique_words"] or "").split()}
        words = []
        cur = self.db.execute("SELECT * FROM verse_words WHERE verse_id = ? ORDER BY position", (vid,))
        names = [c[0] for c in cur.description]
        for w in (dict(zip(names, x)) for x in cur.fetchall()):
            block = {"position": w["position"], "strongs": w["strongs"], "label": w["label"], "form": w["form"],
                     "form_translit": w["form_translit"], "form_translit_long": w["form_translit_long"],
                     "parsing": w["parsing"], "gloss_here": w["gloss_here"], "function_word": bool(w["function_word"]),
                     "elements": json.loads(w["elements"]), "kjv_here": json.loads(w["kjv_here"])}
            if w["content_word"]:
                r = self.root_row(w["strongs"])
                block["definition"] = self.definition(r)
                block["in_verse"] = self.in_verse(vid, w["position"])
                block["across"] = self.across(r)
                block["septuagint"] = self.septuagint(r, vid, w["position"])
                block["senses"] = self.senses(r, w["sense_here"])
                block["company"] = {"book": self.neighbours(w["strongs"], book), "bible": self.neighbours(w["strongs"], "Bible"),
                                    "sets": self.sets(w["strongs"], book, vid)}
                block["weight"] = self.weight(r, book)
            words.append(block)
        echoes = []
        for partner, kind, grade, phrase, roots, here, there, confirmed, run in self.db.execute(
                "SELECT partner, kind, grade, phrase, roots, here, there, greek_confirmed, greek_run FROM verse_echoes "
                "WHERE verse_id = ? ORDER BY seq", (vid,)):
            echoes.append({"partner": partner, "phrase": phrase, "words": grade, "roots": json.loads(roots), "here": here,
                           "there": there, "greek": {"confirmed": None if confirmed is None else bool(confirmed),
                                                    "run": json.loads(run)}})
        quotations = None
        if self.manifest.get("quotations_available") == "1":
            quotations = [{"here": a, "there": b, "verdict": vd, "quotation": bool(q), "both": both,
                           "septuagint_only": so, "hebrew_only": ho, "votes": votes, "greek_nt": nt, "greek_lxx": lx,
                           "hebrew": he}
                          for a, b, vd, q, both, so, ho, votes, nt, lx, he in self.db.execute(
                              "SELECT here, there, verdict, quotation, both_words, septuagint_only, hebrew_only, votes, "
                              "greek_nt, greek_lxx, hebrew FROM verse_quotations WHERE here = ? OR there = ? ORDER BY seq",
                              (v["reference"], v["reference"]))]
        formulas = [{"phrase": p, "units": u, "verses": n, "others": json.loads(o)} for p, u, n, o in self.db.execute(
            "SELECT phrase, units, verses, others FROM verse_formulas WHERE verse_id = ? ORDER BY seq", (vid,))]
        return {"brief": "verse", "version": BRIEF_VERSION, "made": time.strftime("%Y-%m-%d %H:%M"),
                "read": [self.read_note()], "missing": [], "header": head, "words": words, "echoes": echoes,
                "quotations": quotations, "formulas": formulas}

    def read_note(self):
        m = self.manifest
        return f"evidence.db (from {m.get('dataset_file', '?')}, Word Atlas {m.get('program_version', '?')})"

    # --- the root brief ------------------------------------------------------------------------
    def root(self, number):
        number = number.upper()
        if not HG.match(number):
            raise ValueError(f"'{number}' is not a Strong's number like H3722")
        r = self.root_row(number)
        verses = []
        if r:
            verses = [{"reference": ref, "kjv_word": json.loads(w)} for ref, w in self.db.execute(
                "SELECT reference, kjv_word FROM root_verses WHERE strongs = ? ORDER BY seq LIMIT ?",
                (number, MAX_ROOT_VERSES))]
        home = r["home_book"] if r else None
        dictionary = ""
        if r and (r["script_dictionary"] or r["translit_dictionary"]):
            dictionary = f"{r['script_dictionary']} {r['translit_dictionary']}"
        block = {"strongs": number, "label": self.label(number), "script": (r["script"] if r else None) or "",
                 "translit": (r["translit"] if r else None) or "", "translit_dictionary": dictionary,
                 "definition": self.definition(r), "across": self.across(r), "septuagint": self.septuagint(r),
                 "senses": self.senses(r),
                 "company": ({"book": self.neighbours(number, home), "bible": self.neighbours(number, "Bible"),
                              "sets": self.sets(number, home)} if home else {"book": [], "bible": [], "sets": []}),
                 "company_book": home, "weight": self.weight(r, home or ""), "workbench_glossary": []}
        return {"brief": "root", "version": BRIEF_VERSION, "made": time.strftime("%Y-%m-%d %H:%M"),
                "read": [self.read_note()], "missing": [], "root": block, "verses": verses, "verses_shown": len(verses)}


# ---------------------------------------------------------------------------
# The command line
# ---------------------------------------------------------------------------

def main(argv=None):
    parser = argparse.ArgumentParser(description="Write evidence.db: everything the atlas tells a translator, in one file")
    parser.add_argument("dataset", help="a packed dataset (.wadb) or a results.db")
    parser.add_argument("out", nargs="?", default="evidence.db", help="the file to write (default evidence.db)")
    parser.add_argument("--program-dir", default=PROGRAM_DIR, help="Word Atlas's folder (atlas.db, lxx.db, ...)")
    parser.add_argument("--processes", type=int, default=2, help="worker processes (default 2)")
    parser.add_argument("--books", nargs="*", help="only these books (for trying it out)")
    parser.add_argument("--roots", type=int, help="only the first N roots (for trying it out)")
    parser.add_argument("--verses", nargs="*", help="only these verses, e.g. 'Genesis 1:2' (quote each); roots outside "
                        "them get their forms only (for tests)")
    parser.add_argument("--notes", action="store_true", help="only rewrite schema_notes in an existing file "
                        "(the second argument), for when the wording of the notes has changed")
    parser.add_argument("--size-report", action="store_true", help="afterwards measure the file with and without "
                        "word_renderings_here, and with that table written one row per rendering")
    args = parser.parse_args(argv)
    if args.notes:
        rewrite_notes(args.out)
        print(f"schema_notes rewritten in {args.out}")
        return 0
    info = build(args.dataset, args.out, args.program_dir, args.processes, books=args.books, root_limit=args.roots, verses=args.verses)
    if args.size_report:
        size_report(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())

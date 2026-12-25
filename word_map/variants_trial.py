#!/usr/bin/env python3
"""
variants_trial.py  -  the word map's pairs held against the English translations.

The word map finds its pairs in the Hebrew.  This trial asks, for the
pairs of a book (Ruth and Hosea to start), how the English translations
treat the two words where they meet: does each translation keep both,
reword one, or drop one?  The Septuagint in English (Brenton, BST) is one
of them, so where it departs at a pair's words the Greek reads otherwise
there.  It also looks at the words the translations ADD where the King
James has nothing, and asks whether an added word suggests a pair the
Hebrew map does not hold.

THE LINK FROM A TRANSLATION TO A HEBREW FAMILY
  echo_forward_translation's variants_public.db records every place a
  translation differs from the King James: a replacement, an insertion
  or a deletion, at King James word positions start to end in a verse.
  variants.db (same project, same positions) tags each King James word
  with its Strong's number (word_strongs).  words.db gives the number's
  family.  So a difference reads: translation X, at the Hebrew word H,
  says Y instead, or adds Y, or drops it.  The positions of the two
  files are checked against each other before anything is counted.

WHAT IT REPORTS
  witness   For every stored intersection of the book (word_map.db) and
            every verse of the book where its two families meet, each
            translation that has the book is judged:
              holds    both words are there: unchanged, or reworded with a
                       rendering of the same word
              unclear  one of them is inside a replacement that does not
                       show the word (it may be there in other words)
              loses    one of them is deleted
            A verse that a translation rewrites almost throughout (80 in
            100 of its words) is counted apart as rewritten: this is
            usually a different verse division, not a different reading.
  BST       Where the Brenton Septuagint departs at a pair's words, its
            wording is printed beside the King James.
  inserts   Words a translation adds where the King James has none.  Each
            content word added is traced to the Hebrew number it usually
            renders in that translation (renderings_cache.db, the
            translations' learned pairings with the King James) and so to
            a likely family.  Where that family is not in the Hebrew of the
            verse and makes a pair with a strong run of the book that the
            map does not hold, it is listed as a suggested pair, marked
            likely: it rests on the alignment, not on a Hebrew word.

It reads words.db and word_map.db (here), ../renderings_cache.db and the
two variant databases in ~/projects/echo_forward_translation, all opened
read only.  It writes:

    variants_trial.tsv     one row for each pair, verse and translation
    reports/word_map/variants_trial_report.txt    the trial, for reading

Usage (run from the word_map folder, with the Word Atlas venv):

    cd ~/projects/word_atlas/word_map
    ../venv/bin/python variants_trial.py                    Ruth and Hosea
    ../venv/bin/python variants_trial.py --books Jol Jon    other books
    ../venv/bin/python variants_trial.py --echo DIR         the variants elsewhere
"""

import argparse
import csv
import os
import re
import sqlite3
import sys
from collections import Counter, defaultdict

import word_repeat_experiment as wre        # book list, Lexicon
import atlas_report_head as head            # the standard head

HERE = os.path.dirname(os.path.abspath(__file__))
ECHO_DIR = os.path.expanduser("~/projects/echo_forward_translation")
RENDERINGS = os.path.join(wre.PROJECT, "renderings_cache.db")

REWRITTEN_SHARE = 0.8      # a verse this much replaced or deleted is "rewritten"
LIKELY_SCORE = 0.5         # least pairing score for an added word's likely number
SEPTUAGINT = "BST"

# English words that carry no subject: an added one is not traced
ENGLISH_STOP = set("""a an the and or but nor of to in on at by for from with into unto upon out up
down over under than then that this these those there here which who whom whose what when where
why how as so if not no yea nay be is am are was were been being have has had having do does did
shall should will would may might must can could i me my mine we us our ours thou thee thy thine
you your yours ye he him his she her hers it its they them their theirs o oh lo behold also even
all any some such very again let said say saith except save unless because therefore now only
indeed surely thus yet while""".split())

RANK = {"kept": 3, "reworded": 2, "replaced": 1, "dropped": 0}

# The English kin words written as three ("mother in law"): read as one word, with the Hebrew
# number each stands for, so that "law" is not taken for torah nor "mother" for em
IN_LAW = {"mother": "H2545", "father": "H2524", "daughter": "H3618", "son": "H2860",
          "sister": None, "brother": None}

CHECKS_PATH = os.path.join(HERE, "map_checks.tsv")


def added_words(text):
    """The words of an added phrase, with "mother in law" and the like joined into one."""
    w = tokens(text)
    out, i = [], 0
    while i < len(w):
        if i + 2 < len(w) and w[i] in IN_LAW and w[i + 1] == "in" and w[i + 2] == "law":
            out.append(w[i] + "-in-law")
            i += 3
        else:
            out.append(w[i])
            i += 1
    return out


def tokens(text):
    """The King James word positions, by the variant databases' own rule (their meta table):
    lower case, punctuation removed, hyphens and dashes split words, curly apostrophes straight."""
    text = text.lower().replace("\u2019", "'").replace("\u2018", "'")
    text = re.sub(r"[-\u2010-\u2015]", " ", text)
    text = re.sub(r"[^\w\s']", "", text)
    return text.split()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--books", nargs="+", default=["Rut", "Hos"], help="TAHOT book codes")
    ap.add_argument("--echo", default=ECHO_DIR, help="the echo_forward_translation folder")
    ap.add_argument("--db", default=os.path.join(HERE, "words.db"))
    ap.add_argument("--map", default=os.path.join(HERE, "word_map.db"))
    ap.add_argument("--renderings", default=RENDERINGS)
    ap.add_argument("--show", type=int, default=12, help="pairs and suggestions printed per list")
    ap.add_argument("--tsv", default=os.path.join(HERE, "variants_trial.tsv"))
    ap.add_argument("--out", default=head.report_file("variants_trial", subfolder="word_map", make=False))
    args = ap.parse_args()

    tags_path = os.path.join(args.echo, "database", "variants.db")
    diffs_path = os.path.join(args.echo, "variants_public.db")
    for p in (args.db, args.map, args.renderings, tags_path, diffs_path):
        if not os.path.exists(p):
            sys.exit(f"missing: {p}")

    def ro(path):
        return sqlite3.connect(f"file:{path}?mode=ro", uri=True)

    order = [c for c, _ in wre.BOOKS]
    books = [b for b in order if b in args.books]

    # ---- the Hebrew: families, and which families stand in each verse ----------
    db = ro(args.db)
    lex = wre.Lexicon(db)
    verse_fams = defaultdict(set)                 # (book, ch, vs) -> families in the Hebrew
    verse_root_fam = {}                           # (book, ch, vs, plain number) -> family
    root_family = Counter()
    fam_votes = defaultdict(Counter)
    name_roots = set()
    verse_of = {}                                 # word_no -> (ch, vs), for the books asked for
    fam_pos = defaultdict(list)                   # (book, family) -> its word numbers
    for word_no, book, ch, vs, root, family, is_stop, name_kind in db.execute(
            "select word_no, book, chapter, verse, root, family, is_stop, name_kind from words"):
        plain = root.rstrip("ABCDEFG")
        fam_votes[plain][family] += 1
        if name_kind:
            name_roots.add(plain)
        if book in books:
            verse_of[word_no] = (ch, vs)
            fam_pos[(book, family)].append(word_no)
            verse_root_fam[(book, ch, vs, plain)] = family
            if not is_stop and not name_kind:
                verse_fams[(book, ch, vs)].add(family)
    family_of = {r: c.most_common(1)[0][0] for r, c in fam_votes.items()}
    db.close()

    def name(family):
        top = lex.members[family].most_common(1)[0][0] if lex.members[family] else family
        return f"{lex.translit(top)} ({lex.gloss.get(top, '')})".strip()

    # ---- the map: strong runs, stored pairs and where they meet in the book ----
    mapdb = ro(args.map)
    runs = defaultdict(set)
    for book, family in mapdb.execute("select book, family from runs where strong = 1 and name_kind = ''"):
        runs[book].add(family)
    pairs = defaultdict(dict)                     # book -> {sorted pair: (pair_id, g2, ot_g2, seen_in)}
    for pid, book, fa, fb, g2, ot_g2, seen in mapdb.execute(
            "select pair_id, book, family_a, family_b, g2, ot_g2, seen_in from intersections"):
        if book in books:
            pairs[book][tuple(sorted((fa, fb)))] = (pid, g2, ot_g2, seen)
    # (book, pair) -> the meetings in the book, as (verse of the first family's word, verse of the
    # second's): a meeting can cross a verse break, so each word is judged in its own verse.
    # The meetings table stores word_a for the family that sorts first, as the pair key here.
    meet_verses = defaultdict(set)
    across_books = 0
    pid_key = {v[0]: (b, k) for b in pairs for k, v in pairs[b].items()}
    for pid, book, word_a, word_b in mapdb.execute("select pair_id, book, word_a, word_b from meetings"):
        if (pid in pid_key) and book == pid_key[pid][0]:
            if word_a not in verse_of or word_b not in verse_of:
                across_books += 1          # the map's walk does not stop at a book's end
                continue
            meet_verses[pid_key[pid]].add((verse_of[word_a], verse_of[word_b]))
    mapdb.close()

    # ---- the variant databases ----------------------------------------------------
    tags = ro(tags_path)
    book_id = {abbr: bid for bid, abbr in tags.execute("select id, abbreviation from books")}
    base = {}                                     # (book, ch, vs) -> King James tokens
    kjv_tags = defaultdict(list)                  # (book, ch, vs) -> [(token, plain number)]
    for code in books:
        bid = book_id[code]
        for ch, vs, text in tags.execute("select chapter, verse, text from base_verses where book_id = ?", (bid,)):
            base[(code, ch, vs)] = tokens(text)
        for strongs, ch, vs, tok in tags.execute(
                "select strongs, chapter, verse, token from word_strongs where book_id = ?", (bid,)):
            kjv_tags[(code, ch, vs)].append((tok, strongs))
    synonyms = defaultdict(set)                   # King James word -> words translations use for it
    for kjv_norm, syn in tags.execute("select kjv_norm, synonym from synonyms"):
        synonyms[kjv_norm].add(syn)
    # Renderings learned from the differences themselves, over the whole Old Testament: where a
    # translation replaces a King James span of at most three words holding exactly one Hebrew
    # number with at most four words, those words render that number ("the grave" -> "Sheol",
    # "Hades").  Kept when seen at least twice.
    tags.execute(f"attach database 'file:{diffs_path}?mode=ro' as pub")
    learned = defaultdict(set)                    # plain number -> words that render it
    for num, norm, n in tags.execute(
            "select ws.strongs, p.norm, count(*) from pub.variants v "
            "join word_strongs ws on ws.book_id = v.book_id and ws.chapter = v.chapter "
            "and ws.verse = v.verse and ws.token >= v.kjv_start and ws.token < v.kjv_end "
            "join pub.phrases p on p.id = v.variant_phrase_id "
            "where v.kind = 'replace' and v.kjv_end - v.kjv_start <= 3 and ws.strongs like 'H%' "
            "and p.norm not like '% % % % %' "
            "and (select count(*) from word_strongs w2 where w2.book_id = v.book_id and "
            "w2.chapter = v.chapter and w2.verse = v.verse and w2.token >= v.kjv_start "
            "and w2.token < v.kjv_end) = 1 "
            "group by ws.strongs, p.norm having count(*) >= 2"):
        learned[num].update(w for w in tokens(norm) if w not in ENGLISH_STOP)
    tags.execute("detach database pub")
    tags.close()

    diffs = ro(diffs_path)
    abbr_of = dict(diffs.execute("select id, abbreviation from translations"))
    phrase = {}
    changes = defaultdict(lambda: defaultdict(list))   # (book, ch, vs) -> translation -> [(kind, s, e, kjv, alt)]
    checked = mismatched = 0
    for code in books:
        rows = diffs.execute(
            "select v.id, v.chapter, v.verse, v.kind, v.kjv_start, v.kjv_end, v.kjv_phrase_id, "
            "v.variant_phrase_id from variants v where v.book_id = ?", (book_id[code],)).fetchall()
        need = {r[6] for r in rows} | {r[7] for r in rows}
        for pid, norm, display in diffs.execute(
                f"select id, norm, display from phrases where id in ({','.join(map(str, need)) or 0})"):
            phrase[pid] = display
        ids = [r[0] for r in rows]
        who = defaultdict(list)
        for i in range(0, len(ids), 900):
            chunk = ids[i:i + 900]
            for vid, tid in diffs.execute(
                    f"select variant_id, translation_id from variant_translations where variant_id in "
                    f"({','.join('?' * len(chunk))})", chunk):
                who[vid].append(abbr_of[tid])
        for vid, ch, vs, kind, s, e, kp, vp in rows:
            kjv_text, alt = phrase.get(kp, ""), phrase.get(vp, "")
            toks = base.get((code, ch, vs), [])
            if kind != "insert":
                checked += 1
                if tokens(kjv_text) != toks[s:e]:
                    mismatched += 1
            for t in who[vid]:
                changes[(code, ch, vs)][t].append((kind, s, e, kjv_text, alt))
    diffs.close()

    # ---- the translations of each book, and their learned pairings -------------------
    ren = ro(args.renderings)
    has_book = defaultdict(set)
    for t, bname in ren.execute("select translation, book from translation_books"):
        has_book[bname].add(t)
    renders = defaultdict(set)                    # (translation, plain number) -> its words for it
    renders_any = defaultdict(set)                # plain number -> every word any translation uses
    likely = defaultdict(Counter)                 # (translation, word) -> {number: score}
    any_likely = defaultdict(Counter)             # word -> {number: score}, any translation
    for t, kjv, word, score in ren.execute("select translation, kjv, word, score from pairs"):
        if "|" not in kjv:
            continue
        kw, num = kjv.split("|", 1)
        plain = num.rstrip("ABCDEFG")
        if not plain.startswith("H"):
            continue
        renders[(t, plain)].add(word.lower())
        renders[(t, plain)].add(kw.lower())
        renders_any[plain].update((word.lower(), kw.lower()))
        likely[(t, word.lower())][plain] += score
        any_likely[word.lower()][plain] += score
    ren.close()

    def translations_of(code):
        return sorted(t for t in has_book[wre.BOOK_NAME[code]] if t != "KJV")

    # ---- the judgement of one family in one verse by one translation -------------------
    def likely_family(t, w):
        """The family an English word most likely renders in translation t, or None."""
        scores = likely.get((t, w)) or any_likely.get(w)
        if not scores:
            return None
        num, score = scores.most_common(1)[0]
        total = sum(scores.values())
        if total <= 0 or score / total < LIKELY_SCORE:
            return None
        return family_of.get(num)

    def shows(t, num, family, word, alt_words):
        """Does a translation's wording show this Hebrew word?  The King James word itself, a
        rendering this translation is known to use for the number, a synonym translations use for
        the King James word, or a content word whose likely family is the same family."""
        if (word in alt_words or renders[(t, num)] & alt_words or synonyms[word] & alt_words
                or learned[num] & alt_words):
            return True
        return any(likely_family(t, w) == family for w in alt_words if w not in ENGLISH_STOP)

    def side(code, ch, vs, family, t):
        """kept / reworded / replaced / dropped for the best of the family's King James words,
        or None when no King James word of the verse is tagged with the family.  A word deleted
        in one place but shown in a replacement or an insertion elsewhere in the verse has only
        moved: it counts as reworded."""
        key = (code, ch, vs)
        toks = base.get(key, [])
        mine = [(tok, num) for tok, num in kjv_tags[key]
                if verse_root_fam.get((code, ch, vs, num), family_of.get(num)) == family]
        if not mine:
            return None, ""
        mine_changes = changes[key].get(t, [])
        elsewhere = set()                         # every word the translation puts into the verse
        for kind, s, e, kjv_text, alt in mine_changes:
            elsewhere.update(tokens(alt))
        best, shown = None, ""
        for tok, num in mine:
            state, text = "kept", ""
            word = toks[tok] if tok < len(toks) else ""
            for kind, s, e, kjv_text, alt in mine_changes:
                if kind == "insert" or not (s <= tok < e):
                    continue
                if kind == "delete":
                    if shows(t, num, family, word, elsewhere):
                        state, text = "reworded", f"moves '{word}'"
                    else:
                        state, text = "dropped", f"drops '{kjv_text}'"
                    break
                if shows(t, num, family, word, set(tokens(alt))):
                    state = "reworded"
                elif shows(t, num, family, word, elsewhere):
                    state = "reworded"
                else:
                    state = "replaced"
                text = f"'{kjv_text}' -> '{alt}'"
            if best is None or RANK[state] > RANK[best]:
                best, shown = state, text
        return best, shown

    def rewritten(code, ch, vs, t):
        toks = base.get((code, ch, vs), [])
        covered = set()
        for kind, s, e, *_ in changes[(code, ch, vs)].get(t, []):
            if kind != "insert":
                covered.update(range(s, e))
        return bool(toks) and len(covered) >= REWRITTEN_SHARE * len(toks)

    # ---- witness of every stored pair ------------------------------------------------
    witness_rows = []
    pair_summary = defaultdict(dict)              # book -> pair -> Counter of results
    bst_lines = defaultdict(list)                 # book -> lines
    for code in books:
        trans = translations_of(code)
        for key, (pid, g2, ot_g2, seen) in pairs[code].items():
            a, b = key
            tally = Counter()
            for va, vb in sorted(meet_verses[(code, key)]):
                label = f"{va[0]}:{va[1]}" + ("" if va == vb else f"-{vb[0]}:{vb[1]}")
                for t in trans:
                    if rewritten(code, *va, t) or rewritten(code, *vb, t):
                        result, sa, sb, ta, tb = "rewritten", "", "", "", ""
                    else:
                        sa, ta = side(code, *va, a, t)
                        sb, tb = side(code, *vb, b, t)
                        if sa is None or sb is None:
                            result = "untagged"
                        elif "dropped" in (sa, sb):
                            result = "loses"
                        elif "replaced" in (sa, sb):
                            result = "unclear"
                        else:
                            result = "holds"
                    tally[result] += 1
                    witness_rows.append([code, a, name(a), b, name(b), label, t,
                                         sa or "", sb or "", result, ta, tb])
                    if t == SEPTUAGINT and result in ("loses", "unclear", "rewritten"):
                        bst_lines[code].append((key, label, result, ta, tb))
            pair_summary[code][key] = tally

    # ---- inserts that suggest a pair --------------------------------------------------
    suggest = defaultdict(lambda: defaultdict(lambda: {"trans": set(), "words": Counter()}))
    traced = untraced = 0
    for (code, ch, vs), by_t in changes.items():
        hebrew = verse_fams[(code, ch, vs)]
        verse_runs = runs[code] & hebrew
        if not verse_runs:
            continue
        for t, items in by_t.items():
            if rewritten(code, ch, vs, t):
                continue
            toks = base.get((code, ch, vs), [])
            tag_at = defaultdict(list)
            for tok, num in kjv_tags[(code, ch, vs)]:
                tag_at[tok].append(num)
            for kind, s, e, kjv_text, alt in items:
                if kind != "insert":
                    continue
                # the King James words on either side of the insertion: an added word that is a
                # rendering of one of them ("threshing" beside "floor") belongs to that word
                beside = [(toks[i], num) for i in (s - 1, s) if 0 <= i < len(toks) for num in tag_at[i]]
                for w in added_words(alt):
                    if w in ENGLISH_STOP or w.isdigit():
                        continue
                    # a rendering of the word beside it, or one half of it ("threshing" + "floor"
                    # = "threshingfloor")
                    if any(w in renders[(t, num)] or w in synonyms[kw]
                           or (w + kw) in renders_any[num] or (kw + w) in renders_any[num]
                           for kw, num in beside):
                        continue
                    if w.endswith("-in-law"):
                        num = IN_LAW[w.split("-")[0]]
                        if not num:
                            untraced += 1
                            continue
                    else:
                        scores = likely.get((t, w)) or any_likely.get(w)
                        if not scores:
                            untraced += 1
                            continue
                        num, score = scores.most_common(1)[0]
                        total = sum(scores.values())
                        if total <= 0 or score / total < LIKELY_SCORE or num in name_roots:
                            untraced += 1
                            continue
                    traced += 1
                    f = family_of.get(num)
                    if not f or f in hebrew:
                        continue
                    for r in verse_runs:
                        if r == f:
                            continue
                        k = tuple(sorted((r, f)))
                        if k in pairs[code]:
                            continue
                        entry = suggest[code][(k, r, f"{ch}:{vs}")]
                        entry["trans"].add(t)
                        entry["words"][w] += 1

    # ---- the table --------------------------------------------------------------------
    with open(args.tsv, "w", encoding="utf-8", newline="") as fh:
        out = csv.writer(fh, delimiter="\t")
        out.writerow(["book", "family_a", "word_a", "family_b", "word_b", "verse", "translation",
                      "side_a", "side_b", "result", "change_a", "change_b"])
        out.writerows(witness_rows)

    # ---- the report -------------------------------------------------------------------
    top = head.ReportHead(
        title="The word map's pairs held against the English translations",
        script=__file__,
        holds=["For every stored intersection of the books asked for, and every verse where its two "
               "families meet, how each English translation treats the two words: holds both, "
               "rewords, or drops one.  The Brenton Septuagint (BST) is among them, so its departures "
               "point to where the Greek reads otherwise; they are listed apart.  Then the words the "
               "translations add where the King James has none, traced to the Hebrew number they "
               "usually render, and the pairs with a strong run they would suggest (marked likely).",
               "Differences come from echo_forward_translation's variants_public.db, King James tags "
               "from its variants.db, the pairings from renderings_cache.db.  Every row is in "
               "variants_trial.tsv."],
        terms=["family", "strong run", "intersection", "meeting"],
        more_terms=[("holds", "Both words are there in the translation: unchanged, or reworded with a "
                              "rendering of the same word."),
                    ("unclear", "One word is inside a replacement that does not show it."),
                    ("loses", "One word is deleted in the translation."),
                    ("rewritten", "The translation replaces 80 in 100 of the verse's words: usually a "
                                  "different verse division, counted apart."),
                    ("untagged", "A King James word of one family has no Strong's tag in the verse, so "
                                 "it cannot be judged."),
                    ("likely family", "The family of the Hebrew number an added English word usually "
                                      "renders in that translation; a suggestion, not a Hebrew word.")],
        examples=[("variants_trial.py", "Ruth and Hosea"),
                  ("variants_trial.py --books Jol Jon", "other books")],
        switches=[("--books CODE ...", "the books (Rut Hos)"),
                  ("--echo DIR", "the echo_forward_translation folder"),
                  ("--show N", "lines printed in each list (12)"),
                  ("--out FILE, --tsv FILE", "where to write the report and the table")],
        built_from=["words.db; word_map.db (runs, intersections, meetings); renderings_cache.db; "
                    "echo_forward_translation variants_public.db and database/variants.db"])
    out = top.lines(args.out)
    out.append(f"position check: {checked - mismatched} of {checked} replacements and deletions match the "
               f"King James words at their positions ({mismatched} do not)")
    out.append(f"meetings left out because one word stands in the next book (the map's walk does not "
               f"stop at a book's end): {across_books}")
    out.append(f"added words traced to a likely number: {traced}; not traced (no pairing, or no clear "
               f"lead): {untraced}")

    for code in books:
        trans = translations_of(code)
        bn = wre.BOOK_NAME[code]
        total = Counter()
        for tally in pair_summary[code].values():
            total.update(tally)
        judged = sum(total[k] for k in ("holds", "unclear", "loses"))
        out.append(f"\n{'=' * 100}\n{bn.upper()}  ({len(pairs[code])} stored pairs; {len(trans)} translations: "
                   f"{' '.join(trans)})\n{'=' * 100}")
        out.append(f"judgements (pair x verse x translation): holds {total['holds']}, unclear "
                   f"{total['unclear']}, loses {total['loses']} of {judged} judged"
                   + (f" ({total['holds'] / judged:.0%} hold)" if judged else "")
                   + f"; rewritten {total['rewritten']}, untagged {total['untagged']}")

        def firm(key):
            t = pair_summary[code][key]
            n = t["holds"] + t["unclear"] + t["loses"]
            return (t["holds"] / n if n else 1.0), n

        ranked = sorted(pairs[code], key=lambda k: firm(k))
        out.append("\nThe least firm pairs (share of judgements that hold, lowest first)")
        for i, key in enumerate(ranked[:args.show], 1):
            share, n = firm(key)
            t = pair_summary[code][key]
            labels = sorted({r[5] for r in witness_rows if r[0] == code and r[1] == key[0] and r[3] == key[1]},
                            key=lambda x: [int(n) for n in re.split(r"[:-]", x)])
            verses = ", ".join(labels)
            out.append(f"{i:>3}  {name(key[0])} + {name(key[1])}   holds {share:.0%} of {n} "
                       f"(unclear {t['unclear']}, loses {t['loses']}; rewritten {t['rewritten']})")
            out.append(f"       verses: {verses}")
            # who departs, verse by verse
            for v in labels:
                bad = [r for r in witness_rows if r[0] == code and r[1] == key[0] and r[3] == key[1]
                       and r[5] == v and r[9] in ("loses", "unclear")]
                if bad:
                    out.append(f"       {v}: " + "; ".join(
                        f"{r[6]} {r[9]} ({r[10] or r[11]})" for r in bad[:6])
                               + (" ..." if len(bad) > 6 else ""))

        firm_all = [k for k in pairs[code] if firm(k)[1] and firm(k)[0] == 1.0]
        out.append(f"\nPairs held by every translation in every verse: {len(firm_all)} of {len(pairs[code])}")

        # the Septuagint apart
        out.append(f"\nWhere the Brenton Septuagint (BST) departs at a pair's words "
                   f"({len(bst_lines[code])} pair verses)")
        if SEPTUAGINT not in trans:
            out.append("   BST does not have this book")
        elif not bst_lines[code]:
            out.append("   none: BST keeps both words of every pair in every verse")
        seen_v = Counter()
        for key, v, result, ta, tb in bst_lines[code]:
            seen_v[result] += 1
        if bst_lines[code]:
            out.append("   " + ", ".join(f"{k} {n}" for k, n in seen_v.items()))
        for key, v, result, ta, tb in [x for x in bst_lines[code] if x[2] != "rewritten"][:args.show]:
            out.append(f"   {v}  {name(key[0])} + {name(key[1])}: {result}; {ta or tb}")

        # suggested pairs from added words
        sug = suggest[code]
        out.append(f"\nPairs suggested by added words (likely, from the pairings; not in the Hebrew, "
                   f"not in the map): {len(sug)}")
        ranked_s = sorted(sug.items(), key=lambda kv: (-len(kv[1]["trans"]), kv[0][2]))
        for i, ((k, r, v), e) in enumerate(ranked_s[:args.show], 1):
            f = k[1] if k[0] == r else k[0]
            out.append(f"{i:>3}  {v}  {name(r)} + likely {name(f)}  added as "
                       f"{', '.join(w for w, _ in e['words'].most_common(3))} by "
                       f"{len(e['trans'])}: {' '.join(sorted(e['trans']))}")
        bst_only = [(key, e) for key, e in sug.items() if e["trans"] == {SEPTUAGINT}]
        out.append(f"   of these, added by BST alone: {len(bst_only)}")
        for (k, r, v), e in sorted(bst_only, key=lambda kv: kv[0][2])[:args.show]:
            f = k[1] if k[0] == r else k[0]
            out.append(f"     {v}  {name(r)} + likely {name(f)} ({', '.join(e['words'])})")

    # ---- the known meetings of map_checks.tsv, translation by translation ---------------
    code_of = {name.lower(): c for c, name in wre.BOOKS}
    code_of.update({c.lower(): c for c, _ in wre.BOOKS})
    known = []
    if os.path.exists(CHECKS_PATH):
        with open(CHECKS_PATH, encoding="utf-8") as fh:
            for line in fh:
                cells = line.rstrip("\n").split("\t")
                if cells[0] != "meet" or len(cells) < 4:
                    continue
                m = re.match(r"(\w+) (\d+):(\d+)$", cells[3])
                if m and code_of.get(m.group(1).lower()) in books:
                    known.append((code_of[m.group(1).lower()], int(m.group(2)), int(m.group(3)),
                                  cells[1], cells[2], cells[-1]))
    if known:
        out.append(f"\n{'=' * 100}\nTHE KNOWN MEETINGS (map_checks.tsv), translation by translation\n{'=' * 100}")
    for code, ch, vs, ra, rb, note in known:
        fa, fb = family_of.get(ra, ra), family_of.get(rb, rb)
        # the meeting itself: the closest two words of the families, one of them in the verse
        # (the other may stand in the verse before or after)
        best = None
        for wa in fam_pos[(code, fa)]:
            for wb in fam_pos[(code, fb)]:
                if abs(wa - wb) <= 10 and (ch, vs) in (verse_of[wa], verse_of[wb]):
                    if best is None or abs(wa - wb) < abs(best[0] - best[1]):
                        best = (wa, wb)
        va, vb = (verse_of[best[0]], verse_of[best[1]]) if best else ((ch, vs), (ch, vs))
        where = f"{va[0]}:{va[1]}" + ("" if va == vb else f" and {vb[0]}:{vb[1]}")
        out.append(f"\n{wre.BOOK_NAME[code]} {ch}:{vs}  {name(fa)} + {name(fb)}  ({note}; the words "
                   f"stand in {where})")
        for v in dict.fromkeys((va, vb)):
            out.append(f"   King James {v[0]}:{v[1]}: {' '.join(base.get((code, *v), []))}")
        tally = Counter()
        for t in translations_of(code):
            if rewritten(code, *va, t) or rewritten(code, *vb, t):
                tally["rewritten"] += 1
                out.append(f"   {t:<4} rewritten")
                continue
            sa, ta = side(code, *va, fa, t)
            sb, tb = side(code, *vb, fb, t)
            result = ("untagged" if sa is None or sb is None else "loses" if "dropped" in (sa, sb)
                      else "unclear" if "replaced" in (sa, sb) else "holds")
            tally[result] += 1
            if result != "holds" or t == SEPTUAGINT:
                out.append(f"   {t:<4} {result}: {name(fa).split(' (')[0]} {sa}"
                           f"{' (' + ta + ')' if ta else ''}; {name(fb).split(' (')[0]} {sb}"
                           f"{' (' + tb + ')' if tb else ''}")
        out.append("   " + ", ".join(f"{k} {n}" for k, n in tally.most_common()))

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print(f"table written to {args.tsv}")
    print(f"report written to {args.out}")


if __name__ == "__main__":
    main()

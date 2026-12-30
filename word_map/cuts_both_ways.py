#!/usr/bin/env python3
"""
cuts_both_ways.py - the first 107 cuts, each tried kept and undone.

WHAT IT IS FOR
    The first 107 lines of family_overrides.tsv are the cuts Claude made on
    14 December 2026, where Strong's joins two roots spelled alike (see
    Review_of_the_first_107_cuts.odt).  Each cut stops one word from being
    counted with the word Strong's put above it.  This program tries every
    one of the 107 in both positions, the cut kept and the cut undone, and
    writes one row for each: the word's family and its size both ways, the
    words and uses that move, how often the two sides stand close together
    in the text, and the books most touched.  Andrew can then judge each cut
    by what it does to the counts.

    Only the one line is turned round; every other line stays as it is.  A
    line that is in force now is passed over for the trial; a line that is
    out of force now (its switch is off, or it has a # before it) is put in
    force.  The work is done in scratch folders: nothing in the word_map
    folder is changed.

HOW TO RUN IT
    cd ~/projects/word_atlas/word_map
    ../venv/bin/python cuts_both_ways.py
    ../venv/bin/python cuts_both_ways.py --only 9 14 58
    ../venv/bin/python cuts_both_ways.py --jobs 4

THE FILE IT WRITES
    reports/word_map/cuts_both_ways_report.csv, comma separated.  It opens
    with the standard report head, each of its lines begun with "# ", then
    one row of column names, then one row for each cut.  In a spreadsheet,
    start the import at the row of column names.
"""
import argparse
import bisect
import csv
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import atlas_report_head as head                     # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import family_impact as impact                       # noqa: E402  (the word table and the names)

OVERRIDES = os.path.join(HERE, "family_overrides.tsv")
SWITCHES = os.path.join(HERE, "family_switches.tsv")
REVIEW = os.path.join(HERE, "Review_of_the_first_107_cuts.odt")
FIRST_CUTS = 107
SECTION_MARK = "('two roots')"        # the heading line the 107 follow

COLUMNS = ["entry", "line", "word", "word_english", "cut_from", "cut_from_english", "decided",
           "in_force_now", "word_uses",
           "family_cut", "family_cut_words", "family_cut_uses",
           "family_undone", "family_undone_words", "family_undone_uses",
           "words_moved", "uses_moved", "other_side_words", "other_side_uses", "other_changes",
           "meetings_within_{w}_words", "first_meetings", "top_books",
           "later_line", "claude_view", "claude_view_text"]


# ---- the 107 lines ---------------------------------------------------------------

def read_cuts(path):
    """The first 107 override lines after the 'two roots' heading, # lines included."""
    lines = open(path, encoding="utf-8").read().split("\n")
    start = next(i for i, line in enumerate(lines) if line.startswith("# ----") and SECTION_MARK in line)
    cuts = []
    for i in range(start + 1, len(lines)):
        text = lines[i]
        bare = text.lstrip("#").strip()
        if not re.match(r"H\d+[A-Z]?\t", bare):
            if text.startswith("# ----") and cuts:
                break
            continue
        cells = bare.split("\t")
        cuts.append({"line_no": i, "commented": text.startswith("#"), "word": cells[0].strip(),
                     "family": cells[1].strip(), "note": cells[2].strip() if len(cells) > 2 else "",
                     "switch": cells[3].strip() if len(cells) > 3 else ""})
        if len(cuts) == FIRST_CUTS:
            break
    return lines, cuts


def read_switches(path):
    out = {}
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            cells = [c.strip() for c in line.rstrip("\n").split("\t")]
            if line.startswith("#") or len(cells) < 2:
                continue
            out[cells[0]] = cells[1].lower() in ("on", "yes", "1", "true")
    return out


def in_force(cut, switches):
    return not cut["commented"] and (not cut["switch"] or switches.get(cut["switch"], True))


def decided(note):
    """What Andrew decided, from the note: 'kept by Andrew ...', 'undone by Andrew ...', or not yet."""
    m = re.search(r"(kept|undone|moved|changed) by Andrew", note)
    return m.group(1) + " by Andrew" if m else "not yet read"


def later_line(lines, cut, switches):
    """The number of a later line in force that names the same word (it decides the family)."""
    for i in range(cut["line_no"] + 1, len(lines)):
        text = lines[i]
        if text.startswith("#") or not text.strip():
            continue
        cells = text.split("\t")
        if cells[0].strip() != cut["word"]:
            continue
        switch = cells[3].strip() if len(cells) > 3 else ""
        if not switch or switches.get(switch, True):
            return i + 1
    return ""


# ---- Claude's second look, from the review --------------------------------------

def read_review(path):
    """entry number -> (word, its English, cut from, its English, Claude's view in full)."""
    if not os.path.exists(path):
        return {}
    with zipfile.ZipFile(path) as z:
        xml = z.read("content.xml").decode("utf-8")
    paragraphs = [re.sub(r"<[^>]+>", "", p) for p in re.split(r"</text:p>|</text:h>", xml)]
    paragraphs = [re.sub(r"<text:s[^>]*/>", " ", p).replace("&quot;", '"').replace("&apos;", "'")
                  .replace("&amp;", "&").strip() for p in paragraphs]
    out, current = {}, None
    entry = re.compile(r'^(\d+)\.\s+(.+?)\s+"([^"]*)"\s+\S+\s+(H\d+[A-Z]?)\s+\([\d,]+ uses?\)\s+cut from\s+'
                       r'(.+?)\s+"([^"]*)"\s+\S+\s+(H\d+[A-Z]?)')
    for p in paragraphs:
        m = entry.match(p)
        if m:
            current = int(m.group(1))
            out[current] = {"word": m.group(4), "word_english": f"{m.group(2)} '{m.group(3)}'",
                            "cut_from": m.group(7), "cut_from_english": f"{m.group(5)} '{m.group(6)}'",
                            "view_text": ""}
        elif current and "Claude's view:" in p:
            out[current]["view_text"] = p.split("Claude's view:", 1)[1].strip()
            current = None
    return out


def short_view(text):
    """keep, undo, change, add a join or no effect, from the view's opening words."""
    t = text.lower()
    if t.startswith("no effect"):
        return "no effect"
    if t.startswith("undo"):
        return "undo"
    if t.startswith("change") or "belongs with" in t:
        return "move"
    if t.startswith("keep") and ("join" in t or "add" in t):
        return "keep and add a join"
    if t.startswith("keep"):
        return "keep"
    return t.split(".")[0][:30]


# ---- building the families -----------------------------------------------------

def build(lines, switches_text, toggle=None):
    """Run family_check.py on a scratch copy of the overrides, with one line turned round; its families."""
    text = list(lines)
    if toggle is not None:
        cut, now_in_force = toggle
        i = cut["line_no"]
        if now_in_force:
            text[i] = "# " + text[i]                                    # pass the line over
        else:
            cells = text[i].lstrip("#").strip().split("\t")
            text[i] = "\t".join(cells[:3])                              # in force, whatever its switch
    with tempfile.TemporaryDirectory() as folder:
        with open(os.path.join(folder, "family_overrides.tsv"), "w", encoding="utf-8") as f:
            f.write("\n".join(text))
        with open(os.path.join(folder, "family_switches.tsv"), "w", encoding="utf-8") as f:
            f.write(switches_text)
        done = subprocess.run([sys.executable, os.path.join(HERE, "family_check.py"), "--out", folder],
                              capture_output=True, text=True)
        if done.returncode != 0:
            raise RuntimeError("family_check.py failed:\n" + done.stderr)
        with open(os.path.join(folder, "families.tsv"), encoding="utf-8") as f:
            return {row["root"]: row for row in csv.DictReader(f, delimiter="\t")}


def sizes(table):
    total, members = Counter(), Counter()
    for row in table.values():
        total[row["family"]] += int(row["uses"])
        members[row["family"]] += 1
    return total, members


def compare(cut_table, undone_table, word, places, window):
    """The figures for one cut: the word's family both ways, what moves, the meetings, the books."""
    both = {**undone_table, **cut_table}
    fam_cut = cut_table.get(word, {}).get("family", word)
    fam_undone = undone_table.get(word, {}).get("family", word)
    c_total, c_members = sizes(cut_table)
    u_total, u_members = sizes(undone_table)
    out = {"family_cut": impact.name_of(both, fam_cut), "family_cut_words": c_members[fam_cut],
           "family_cut_uses": c_total[fam_cut],
           "family_undone": impact.name_of(both, fam_undone), "family_undone_words": u_members[fam_undone],
           "family_undone_uses": u_total[fam_undone],
           "word_uses": int(both[word]["uses"]) if word in both else 0}
    # A word moves when the company it keeps changes, not when only its family's head does:
    # the cut word's group (the words with it both ways) and the other side (with it in one
    # position only).  Kept apart, each place the two sides stand close is an intersection.
    def members(table, fam):
        return {n for n, row in table.items() if row["family"] == fam}
    in_cut, in_undone = members(cut_table, fam_cut), members(undone_table, fam_undone)
    mine = in_cut & in_undone
    other = (in_cut | in_undone) - mine

    def company(table):
        groups = defaultdict(set)
        for n, row in table.items():
            groups[row["family"]].add(n)
        frozen = {fam: frozenset(words) for fam, words in groups.items()}
        return {n: frozen[row["family"]] for n, row in table.items()}
    elsewhere = 0
    if other:
        c_company, u_company = company(cut_table), company(undone_table)
        elsewhere = sum(1 for n in set(cut_table) | set(undone_table)
                        if n not in mine | other and c_company.get(n) != u_company.get(n))
    moved = sorted(mine) if other else []
    out["words_moved"] = len(moved)
    out["uses_moved"] = sum(int(both[n]["uses"]) for n in moved if n in both)
    out["other_side_words"] = len(other)
    out["other_side_uses"] = sum(int(both[n]["uses"]) for n in other if n in both)
    out["other_changes"] = elsewhere
    out.update({f"meetings_within_{window}_words": 0, "first_meetings": "", "top_books": ""})
    if not moved or places is None:
        return out

    def where(n):
        return places.get(n) or places.get(n.rstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ"), [])
    out["top_books"] = ", ".join(f"{b} {c}" for b, c in
                                 Counter(book for n in moved for _, book, _, _ in where(n)).most_common(5))
    theirs = sorted(p[0] for n in other for p in where(n))
    met_total, first = 0, []
    for word_no, book, chapter, verse in sorted(p for n in moved for p in where(n)):
        i = bisect.bisect_left(theirs, word_no - window)
        if i < len(theirs) and theirs[i] <= word_no + window:
            met_total += 1
            first.append(f"{book} {chapter}:{verse}")
    out[f"meetings_within_{window}_words"] = met_total
    out["first_meetings"] = ", ".join(list(dict.fromkeys(first))[:6])
    return out


# ---- the report ------------------------------------------------------------------

def report_head(path):
    top = head.ReportHead(
        title="The first 107 cuts, each tried kept and undone",
        script=__file__,
        holds=["One row for each of the first 107 lines of family_overrides.tsv, the cuts made on "
               "14 December 2026 where Strong's joins two roots spelled alike "
               "(Review_of_the_first_107_cuts.odt).  The word families were built once as the file "
               "stands and once more for each cut with that one line turned round, and the two were "
               "compared.  Nothing was changed by the trial.",
               "Columns: entry is the number in the review and line the line of the file; decided is "
               "what the note on the line says Andrew chose; in_force_now says whether the line counts "
               "today (a switch that is off, or a #, passes it over).  family_cut and family_undone give "
               "the word's family, with its words and uses, in each position.  A word moves when the company it "
               "keeps changes, not when only its family's head does: words_moved and uses_moved are the "
               "cut word's group, other_side the words it is joined to or parted from, other_changes any "
               "further word whose family changes.  The meetings are the moved words' uses within the "
               "window of the other side: kept apart, each can be an intersection on the map; "
               "undone, it is one family's run.  later_line names a later line in force for the same "
               "word, which decides its family whatever this one says.  claude_view is Claude's second "
               "look, from the review.  To act on a row, tell Claude, or put a # before the line and "
               "run family_check.py and word_repeat_experiment.py."],
        terms=["family", "head", "correction", "switch", "uses", "window", "meeting", "intersection", "run"],
        more_terms=[("cut", "A line of family_overrides.tsv that gives a word a family of its own, apart "
                            "from the word Strong's put above it."),
                    ("kept, undone", "The two positions of a cut: in force, or passed over.")],
        examples=[("cuts_both_ways.py", "try all 107 and write this file"),
                  ("cuts_both_ways.py --only 9 14 58", "only these entries of the review")],
        switches=[("--only N ...", "only these entries (1 to 107)"),
                  ("--window N", "words apart that still count as standing together (10)"),
                  ("--jobs N", "families built at once (8)"),
                  ("--db FILE", "the word table (words.db)")],
        built_from=["family_overrides.tsv and family_switches.tsv, built by family_check.py in scratch folders",
                    "words.db (the word table)", "Review_of_the_first_107_cuts.odt (Claude's views)"])
    return ["# " + line if line else "#" for line in top.lines(path)]


def main():
    ap = argparse.ArgumentParser(description="Try each of the first 107 cuts kept and undone.")
    ap.add_argument("--only", type=int, nargs="*", help="only these entries of the review (1 to 107)")
    ap.add_argument("--window", type=int, default=10, help="words apart that still count as standing together")
    ap.add_argument("--jobs", type=int, default=8, help="families built at once")
    ap.add_argument("--db", default=os.path.join(HERE, "words.db"), help="the word table")
    ap.add_argument("--out", default=head.report_file("cuts_both_ways", ext=".csv", subfolder="word_map",
                                                      make=False))
    args = ap.parse_args()

    lines, cuts = read_cuts(OVERRIDES)
    if len(cuts) != FIRST_CUTS:
        sys.exit(f"found {len(cuts)} cut lines after the 'two roots' heading, not {FIRST_CUTS}")
    switches = read_switches(SWITCHES)
    switches_text = open(SWITCHES, encoding="utf-8").read() if os.path.exists(SWITCHES) else ""
    review = read_review(REVIEW)
    places = impact.load_places(args.db)
    wanted = [n for n in (args.only or range(1, FIRST_CUTS + 1)) if 1 <= n <= FIRST_CUTS]

    print("building the families as they stand ...", flush=True)
    now = build(lines, switches_text)
    trials = {}

    def one(n):
        cut = cuts[n - 1]
        return n, build(lines, switches_text, (cut, in_force(cut, switches)))
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        for n, table in pool.map(one, wanted):
            trials[n] = table
            print(f"  tried {len(trials)} of {len(wanted)}", end="\r", flush=True)
    print()

    rows = []
    mismatched = []
    for n in wanted:
        cut = cuts[n - 1]
        force = in_force(cut, switches)
        cut_table, undone_table = (now, trials[n]) if force else (trials[n], now)
        figures = compare(cut_table, undone_table, cut["word"], places, args.window)
        r = review.get(n, {})
        if r and r["word"] != cut["word"]:
            mismatched.append(f"entry {n}: review {r['word']}, file {cut['word']}")
        row = {"entry": n, "line": cut["line_no"] + 1, "word": cut["word"],
               "word_english": r.get("word_english", ""), "cut_from": r.get("cut_from", ""),
               "cut_from_english": r.get("cut_from_english", ""), "decided": decided(cut["note"]),
               "in_force_now": "yes" if force else "no", "later_line": later_line(lines, cut, switches),
               "claude_view": short_view(r.get("view_text", "")), "claude_view_text": r.get("view_text", "")}
        row.update(figures)
        rows.append(row)

    columns = [c.format(w=args.window) for c in COLUMNS]
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(report_head(args.out)) + "\n")
        w = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    moving = [r for r in rows if r["words_moved"]]
    print(f"{len(rows)} cuts tried: {len(moving)} move words when turned round, "
          f"{len(rows) - len(moving)} change nothing.")
    if mismatched:
        print("the review and the file disagree at: " + "; ".join(mismatched))
    print(f"written to {args.out}")


if __name__ == "__main__":
    main()

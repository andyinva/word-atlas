#!/usr/bin/env python3
"""
family_impact.py - try a switch the other way and see what moves.

WHAT IT IS FOR
    Some family decisions are worth trying both ways (is qerev "midst"
    counted with qarav "draw near" or apart from it?).  Each such choice is
    a switch in family_switches.tsv (see step 8 in family_check.py).  This
    program turns one or more switches the other way IN A SCRATCH FOLDER,
    builds the families both ways, and reports the difference.  Nothing in
    the word_map folder is changed except family_impact_report.txt, the
    report it writes.

HOW TO RUN IT
    cd ~/projects/word_atlas/word_map
    ~/projects/word_atlas/venv/bin/python family_impact.py qerev-apart
    ~/projects/word_atlas/venv/bin/python family_impact.py --list
    ~/projects/word_atlas/venv/bin/python family_impact.py adam-apart adamah-apart
    ~/projects/word_atlas/venv/bin/python family_impact.py --all

THE RECORD KEPT BESIDE THE SWITCHES
    --all tries every switch in turn and writes two files, so that the
    figures for each choice are kept next to it:
        family_switches_report.txt   one block for each switch: what it
                                     does, the lines it governs, and the
                                     four parts below
        family_switches_stats.tsv    one row for each switch, for sorting:
                                     words and uses moved, the family sizes
                                     both ways, the meetings, the top books
    Both are rebuilt on every --all run and should not be edited by hand.
    It takes about a minute, since the families are built once per switch.

WHAT THE REPORT SAYS
    1. Which words change family, and from which family to which.
    2. How large each family is with the switch as it stands now, and with
       it turned the other way.
    3. The books where the moved words are used most.
    4. How often the moved words stand within a few words of the family
       they leave or join.  Parted, each of those places is an
       intersection on the map; joined, it is one family's run.

    Part 3 and 4 read words.db, the word table that
    word_repeat_experiment.py builds.  If it is missing they are left out.

TO MAKE A CHANGE LAST
    Edit family_switches.tsv (on to off, or off to on), then run
    family_check.py and word_repeat_experiment.py as usual.
"""
import argparse
import bisect
import csv
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict

# the standard head every Word Atlas report carries; the module lives in the main folder
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import atlas_report_head as head

HERE = os.path.dirname(os.path.abspath(__file__))

# the glossary and switches both of this script's reports carry
IMPACT_TERMS = ["switch", "family", "head", "correction", "uses", "window", "meeting"]
IMPACT_MORE = [("now, tried", "Now is the state of the switch in family_switches.tsv; tried is the other state."),
               ("moved", "A word that belongs to a different family when the switch is turned."),
               ("the two sides", "The words that move, and the family they move to or from.")]
IMPACT_SWITCHES = [("NAME ...", "the switch or switches to try the other way, by name"),
                   ("--list", "list the switches and stop"),
                   ("--all", "try every switch in turn and write family_switches_report.txt "
                             "and family_switches_stats.tsv"),
                   ("--window N", "words apart that still count as standing together (10)"),
                   ("--db FILE", "the word table (words.db)")]


def read_switches(path):
    """name -> (on?, what it does), in the order of the file."""
    out = {}
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            if line.startswith("#") or not line.strip():
                continue
            cells = [c.strip() for c in line.rstrip("\n").split("\t")]
            if len(cells) >= 2:
                out[cells[0]] = (cells[1].lower() in ("on", "yes", "1", "true"), cells[2] if len(cells) > 2 else "")
    return out


def build(folder, flips):
    """Run family_check.py into a scratch folder; return its families.tsv as a dict."""
    for name in ("family_overrides.tsv", "family_switches.tsv"):
        if os.path.exists(os.path.join(HERE, name)):
            shutil.copy(os.path.join(HERE, name), folder)
    command = [sys.executable, os.path.join(HERE, "family_check.py"), "--out", folder]
    for name in flips:
        command += ["--flip", name]
    done = subprocess.run(command, capture_output=True, text=True)
    if done.returncode != 0:
        sys.exit("family_check.py failed:\n" + done.stderr)
    with open(os.path.join(folder, "families.tsv"), encoding="utf-8") as f:
        return {row["root"]: row for row in csv.DictReader(f, delimiter="\t")}


ENGLISH = {}     # number -> its commonest English in the text, filled from the word table


def name_of(table, number):
    """'H7130 קֶרֶב (midst)' for the report."""
    row = table.get(number)
    if not row:
        return number
    if number in ENGLISH:
        return f"{number} {row['lemma']} ({ENGLISH[number]})"
    english = re.sub(r"\[[^\]]*\]|[()+]", "", row["gloss"]).split(",")[0].strip(" .-")[:28]
    return f"{number} {row['lemma']} ({english})"


def governed_lines(path):
    """switch name -> the lines of family_overrides.tsv that carry it."""
    out = defaultdict(list)
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            if line.startswith("#") or not line.strip():
                continue
            cells = line.rstrip("\n").split("\t")
            if len(cells) > 3 and cells[3].strip():
                out[cells[3].strip()].append((cells[0].strip(), cells[1].strip(), cells[2].strip()))
    return out


def load_places(db_path):
    """number -> [(running word number, book, chapter, verse)], and each number's commonest English."""
    places = defaultdict(list)
    if not os.path.exists(db_path):
        return None
    seen = defaultdict(Counter)
    db = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    for word_no, book, chapter, verse, root, gloss in db.execute(
            "select word_no, book, chapter, verse, root, gloss from words order by word_no"):
        places[root].append((word_no, book, chapter, verse))
        plain = re.sub(r"\[[^\]]*\]|<[^>]*>|[()?!]", "", gloss or "").strip(" .,;:-").lower()
        if plain:
            seen[root][plain] += 1
    # The English shown beside each word: the commonest one the text gives it,
    # which reads better than the first word of Strong's list.
    for root, counts in seen.items():
        ENGLISH[root] = counts.most_common(1)[0][0][:28]
    return places


def compare(now, flipped, names, switches, lines, places, window):
    """The report for one trial, as lines of text, and its figures as a dict."""
    out, stats = [], {}
    for name in names:
        on, what = switches[name]
        out.append(f"SWITCH  {name}:  now {'ON' if on else 'OFF'}, tried {'OFF' if on else 'ON'}")
        if what:
            out.append(f"        {what}")
        for word, family, note in lines.get(name, []):
            out.append(f"        line: {word} -> {family}   {note}")
    out.append("")

    # ---- 1: the words that change family ------------------------------------
    numbers = sorted(set(now) | set(flipped))
    moved = [n for n in numbers if now.get(n, {}).get("family", n) != flipped.get(n, {}).get("family", n)]
    stats.update(words_moved=len(moved), uses_moved=0)
    if not moved:
        out.append("Nothing moves: the families are the same either way.")
        return out, stats
    groups = defaultdict(list)       # (family now, family when flipped) -> the words
    for n in moved:
        groups[(now.get(n, {}).get("family", n), flipped.get(n, {}).get("family", n))].append(n)
    both = {**flipped, **now}

    def uses(n):
        return int(both[n]["uses"]) if n in both else 0
    ordered = sorted(groups.items(), key=lambda kv: -sum(uses(n) for n in kv[1]))
    stats["uses_moved"] = sum(uses(n) for n in moved)
    out.append(f"1. WORDS THAT CHANGE FAMILY: {len(moved)} words, {stats['uses_moved']:,} uses")
    for (a, b), words in ordered:
        out.append(f"\n   now with     {name_of(both, a)}")
        out.append(f"   tried with   {name_of(both, b)}")
        for n in sorted(words, key=lambda n: -uses(n)):
            out.append(f"      {uses(n):>6}  {name_of(both, n)}")

    # ---- 2: the size of each family, both ways -------------------------------
    def sizes(table):
        total, members = Counter(), Counter()
        for n, row in table.items():
            total[row["family"]] += int(row["uses"])
            members[row["family"]] += 1
        return total, members
    now_total, now_members = sizes(now)
    flip_total, flip_members = sizes(flipped)
    involved = sorted({f for pair in groups for f in pair}, key=lambda f: -max(now_total[f], flip_total[f]))
    out += ["", "2. THE FAMILIES, BOTH WAYS (words, uses)", ""]
    for f in involved:
        out.append(f"   {name_of(both, f):<44} now {now_members[f]:>3} words {now_total[f]:>6,} uses"
                   f"    tried {flip_members[f]:>3} words {flip_total[f]:>6,} uses")
    stats["families"] = "; ".join(f"{name_of(both, f)}: now {now_total[f]}, tried {flip_total[f]}" for f in involved)

    # ---- 3 and 4 need the word table ----------------------------------------
    if places is None:
        out += ["", "(words.db is not there, so the books and the meetings are left out."
                    "  Run word_repeat_experiment.py once to build it.)"]
        return out, stats

    def where(n):
        # an extended form the word table does not know is looked up by its plain number
        return places.get(n) or places.get(n.rstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ"), [])

    out += ["", "3. THE BOOKS WHERE THE MOVED WORDS ARE USED MOST", ""]
    all_books = Counter()
    for (a, b), words in ordered:
        by_book = Counter(book for n in words for _, book, _, _ in where(n))
        all_books.update(by_book)
        if by_book:
            out.append(f"   {name_of(both, max(words, key=uses))}"
                       + (f" and {len(words) - 1} more" if len(words) > 1 else "") + ":  "
                       + ", ".join(f"{book} {count}" for book, count in by_book.most_common(8)))
    stats["top_books"] = ", ".join(f"{book} {count}" for book, count in all_books.most_common(5))

    out += ["", f"4. HOW OFTEN THE TWO SIDES STAND WITHIN {window} WORDS OF EACH OTHER",
            "   (parted, each is an intersection on the map; joined, it is one family's run)", ""]
    met_total, first_all = 0, []
    for (a, b), words in ordered:
        # the other side: whoever shares a family with these words in one state but not the other
        in_now = {n for n, row in now.items() if row["family"] == a} - set(words)
        in_flip = {n for n, row in flipped.items() if row["family"] == b} - set(words)
        other = in_now if len(in_now) >= len(in_flip) else in_flip
        if not other:
            continue
        mine = sorted(p for n in words for p in where(n))
        theirs = sorted(p[0] for n in other for p in where(n))
        met = []
        for word_no, book, chapter, verse in mine:
            i = bisect.bisect_left(theirs, word_no - window)
            if i < len(theirs) and theirs[i] <= word_no + window:
                met.append(f"{book} {chapter}:{verse}")
        first = list(dict.fromkeys(met))[:6]
        met_total += len(met)
        first_all += first
        side = a if other is in_now else b
        out.append(f"   {name_of(both, max(words, key=uses))}  with the family of  {name_of(both, side)}:")
        out.append(f"      {len(met)} of its {len(mine)} uses" + (f"; first at {', '.join(first)}" if first else ""))
    stats["meetings"] = met_total
    stats["first_meetings"] = ", ".join(first_all[:6])
    return out, stats


def main():
    ap = argparse.ArgumentParser(description="Try a switch the other way and report what moves.")
    ap.add_argument("switch", nargs="*", help="the switch or switches to turn the other way")
    ap.add_argument("--list", action="store_true", help="list the switches and stop")
    ap.add_argument("--all", action="store_true",
                    help="try every switch in turn and write family_switches_report.txt and family_switches_stats.tsv")
    ap.add_argument("--window", type=int, default=10, help="words apart that still count as standing together")
    ap.add_argument("--db", default=os.path.join(HERE, "words.db"), help="the word table")
    args = ap.parse_args()

    switches = read_switches(os.path.join(HERE, "family_switches.tsv"))
    lines = governed_lines(os.path.join(HERE, "family_overrides.tsv"))
    if args.list or not (args.switch or args.all):
        print("Switches in family_switches.tsv:\n")
        for name, (on, what) in switches.items():
            print(f"  {'on ' if on else 'off'}  {name:<28} {what}")
        print("\nTry one the other way:  family_impact.py NAME        every one, with a record:  family_impact.py --all")
        return
    unknown = [n for n in args.switch if n not in switches]
    if unknown:
        sys.exit("No such switch in family_switches.tsv: " + ", ".join(unknown))
    places = load_places(args.db)

    with tempfile.TemporaryDirectory() as now_dir:
        now = build(now_dir, [])                      # the families as they stand
        if not args.all:
            with tempfile.TemporaryDirectory() as flip_dir:
                flipped = build(flip_dir, args.switch)
            text = "\n".join(compare(now, flipped, args.switch, switches, lines, places, args.window)[0]) + "\n"
            top = head.ReportHead(
                title="Family impact: what turning a switch changes",
                script=__file__,
                holds=["One trial: the word families were built twice, once as they stand and once "
                       "with the named switch turned the other way, and the two were compared.  "
                       "Nothing was changed by the trial.",
                       "Four parts follow.  1: the words that change family.  2: the size of the "
                       "families both ways.  3: the books where the moved words are used most.  "
                       "4: how often the two sides stand close together in the text, which shows "
                       "how much the map would differ.  To keep a change, set the switch in "
                       "family_switches.tsv and build again."],
                terms=IMPACT_TERMS, more_terms=IMPACT_MORE,
                examples=[("family_impact.py --list", "the switches and their state"),
                          ("family_impact.py ish-isha-apart", "try one switch the other way"),
                          ("family_impact.py adam-apart adamah-apart", "try two together"),
                          ("family_impact.py --all", "try every switch, with a record of each")],
                switches=IMPACT_SWITCHES,
                built_from=["family_check.py, run twice in scratch folders", "words.db (the word table)"])
            path = head.report_file("family_impact", subfolder="word_map")
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(top.lines(path)) + "\n" + text)
            print(text)
            print(f"(also written to {path})")
            return

        # ---- --all: every switch in turn, and the record kept beside them -------
        import datetime
        today = datetime.date.today().isoformat()
        top = head.ReportHead(
            title="The switches and what each one moves",
            script=__file__,
            holds=["The record kept beside the switches.  Each block tries one switch the other "
                   "way, leaves the rest as they are, and sets out what would change: the words "
                   "that move, the family sizes both ways, the books most touched, and how often "
                   "the two sides stand close together.",
                   "Change a switch in family_switches.tsv, not here: this file is written afresh "
                   "each time.  The same figures, one line a switch, are in family_switches_stats.tsv."],
            terms=IMPACT_TERMS, more_terms=IMPACT_MORE,
            examples=[("family_impact.py --all", "try every switch and write this report"),
                      ("family_impact.py --list", "the switches and their state"),
                      ("family_impact.py ish-isha-apart", "one switch, written to family_impact_report.txt")],
            switches=IMPACT_SWITCHES,
            built_from=["family_check.py, run once for each switch in scratch folders",
                        "words.db (the word table)"])
        switches_path = head.report_file("family_switches", subfolder="word_map")
        report = top.lines(switches_path) + [f"built {today}", ""]
        rows = []
        for name, (on, what) in switches.items():
            print(f"trying {name} ...", flush=True)
            with tempfile.TemporaryDirectory() as flip_dir:
                flipped = build(flip_dir, [name])
            block, stats = compare(now, flipped, [name], switches, lines, places, args.window)
            report += ["=" * 100] + block + [""]
            rows.append([name, "on" if on else "off", len(lines.get(name, [])), stats.get("words_moved", 0),
                         stats.get("uses_moved", 0), stats.get("meetings", ""), stats.get("top_books", ""),
                         stats.get("families", ""), stats.get("first_meetings", ""), what])
    with open(switches_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report) + "\n")
    with open(os.path.join(HERE, "family_switches_stats.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["switch", "now", "lines", "words_moved", "uses_moved", f"meetings_within_{args.window}_words",
                    "top_books", "families_now_and_tried", "first_meetings", "what_it_does"])
        w.writerows(rows)
    print(f"\n{len(rows)} switches tried.  Written:\n  {switches_path}"
          f"\n  {os.path.join(HERE, 'family_switches_stats.tsv')}")


if __name__ == "__main__":
    main()

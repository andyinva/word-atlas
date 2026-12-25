#!/usr/bin/env python3
"""
family_check.py  -  rebuilds the Hebrew word families and checks every link.

The proximity experiment (word_repeat_experiment.py) counts a "family" of
words as one: ga'al "redeem" with ge'ullah "redemption", mut "die" with
mavet "death".  Those families came from lxx.db's root_families table,
which follows Strong's "from H...." links.  Two faults showed up in the
Ruth and Joel trial:

  * links Strong's gives in other words were missed.  Ge'ullah (H1353)
    is "feminine passive participle of H1350", and only "from" and
    "same as" were read, so ge'ullah stood alone.
  * some links Strong's does give join words that have drifted far apart
    in meaning: dor "generation" (H1755) is "from H1752", dur "to dwell".

This script does the work in an automated way and leaves the judgment
calls in a short list for reading:

  1. LINKS.  It reads every Hebrew entry of Strong's dictionary
     (strongs3-master/data_original/strongs-hebrew-dictionary.js) and
     takes the first H-number of the derivation as the parent when the
     words before it name a real derivation: "from", "same as",
     "feminine of", "participle of", "plural of", "form of", "variation
     of", "denominative from", "corresponding to" (an Aramaic word and
     its Hebrew twin) and the rest in LINK_WORDS below.  "Compare",
     "akin to", "formed like" and "multiple of" are not derivations and
     make no link.  A compound ("from H1121 and H3068", the usual shape
     of a name) makes no link.  "probably", "perhaps" and "apparently"
     keep the link but mark it as hedged.

  2. LETTERS.  Each link is checked against the Hebrew letters: the
     parent's strong consonants (vav and yod left out, a final he of a
     lamed-he verb left out, a doubled letter counted once) must appear
     in the child word, in order.  All present: 'yes'.  All but one of
     three or more: 'near' (kept; a nun that falls away, as in
     mappal from nafal, is the usual cause).  Otherwise 'no', and the
     link is BROKEN: the child starts a family of its own.  Aramaic
     links are not letter-checked, since the sounds shift (z to d, sh
     to t).

  3. SAME ROOT OR SAME MEANING.  Strong's etymologies can run a long way:
     Elohim "plural of" Eloah, "from" El, "from" ayil, "from" ul
     "strength"; ish "man" "contracted for" anash "to be sick".  So each
     further step up a chain must pass one of two tests against the word
     the chain started from:

     a. SAME LETTERS.  Both words, with their formative letters taken off
        (a leading mem or tav, an ending -ot, -it, -im, -on or -ah, vav
        and yod), come to the same three or more root letters: sefer and
        mispar to safar (s-p-r), mizbeach to zavach (z-b-ch).  Two-letter
        skeletons are too loose to count (alef-lamed fits El, ayil, ul
        and Elohim alike), so those words must pass b.

     b. SAME MEANING.  The English of Strong's definitions (definition and
        KJV renderings, words cut to five letters), each shared word
        weighted by how rare it is in the dictionary, so a shared "redeem"
        counts for much and a shared "make" for little:
            score = (rarity of the shared words) /
                    (rarity of all the words of the shorter definition)
        At MEANING_GATE (0.15) or over, the step passes.  Tested on known
        links: ge'ullah to ga'al 0.29, mavet to mut 0.30, Elohim to El
        0.29; Elohim to ul 0.13, ish to anash 0.00, even "stone" to banah
        "build" 0.00.

     The first step that passes neither stops the chain.  The stops are
     listed in family_review_report.txt, the near misses first worth a look.
     Words that pass on letters alone while sharing no meaning at all
     (na'ar "youth" and na'ar "yell", sheol and sha'al "ask") are listed
     too: the same letters can be two different roots, and only reading
     can tell.

  4. YOUR CORRECTIONS.  family_overrides.tsv (made empty the first time)
     holds lines of  root <tab> family <tab> note.  A line there always
     wins: put H1755 <tab> H1755 to give dor a family of its own, or
     H1353 <tab> H1350 to join a word the rules miss.  Nothing else
     ever writes to that file.

  5. NAMES keep their own number, as in atlas_morph.py: a number whose
     tokens in lxx.db are mostly tagged as names is not filed under its
     etymology (Naomi is not filed under "pleasant").

  6. ONE FAMILY, ONE HEAD.  Step 3 tests each chain against the word it
     started from, so two words can stop at different places on the same
     chain: Elohim stops at El (El to ul fails for Elohim), while El
     itself goes on to ul.  Left alone, El would be counted in ul's
     family and Elohim in El's, one family under two names, and the two
     standing near each other would look like two families meeting.  So
     after the chains are followed, every head is checked: a head must be
     its own head.  Where it is not, one of three things is done, and
     each is listed in section 6 of family_review_report.txt:

     a. A PAIR THAT NAME EACH OTHER.  Strong's often derives a verb from
        its noun and the noun from the verb (kohen "priest" and kahan
        "to serve as priest").  The two halves are one family; the word
        used more in the text becomes its head.
     b. THE HEAD STAYS.  Where the words that stop at a head are used
        more than the head itself (Elohim and the rest against El), the
        head is cut from its own parent and keeps its members.
     c. THE MEMBERS FOLLOW.  Where the head is used more than the words
        that stop at it, they follow it up into its family.

     b and c move the fewest uses, so they change today's counts least.
     A line in family_overrides.tsv turns any of them round: head <tab>
     head keeps a head where it is, head <tab> parent sends it and its
     members up.

  7. EXTENDED NUMBERS.  Strong gave one number to some words that the
     lexicons keep apart: yarah H3384 is "shoot" and "teach", ba'ar H1197
     is "burn" and "be brutish".  STEPBible's text tags every word with
     an extended number that tells them apart (H3384A "shoot", H3384B
     "teach"), kept in lxx.db in the tokens.strongs column.  A number is
     left whole unless a line in family_overrides.tsv names one of its
     extended forms:
         H3384B <tab> H3384B     "teach" becomes a family of its own
         H8451  <tab> H3384B     torah joins it
     The uses of that form are then counted as a word of their own, and
     the rest of the number stays as it was.  The letters are not all of
     one kind (A to F mostly mark different words, G onward shades of
     meaning or, for names, different people), so nothing is split
     without a line.  family_extended.tsv lists every number that has two
     or more A to F forms, for reading.

  8. SWITCHES.  Some decisions are worth trying both ways.  A line in
     family_overrides.tsv may carry a fourth column, the name of a switch:
         H7130 <tab> H7130 <tab> qerev apart from qarav <tab> qerev-apart
     family_switches.tsv lists the switches, one line each:
         qerev-apart <tab> on <tab> what it does
     A line whose switch is off is passed over, as if it had a # before
     it.  A line with no switch name always counts.  Where a word has two
     lines, the later one that is switched on wins.  A switch named on a
     line but missing from family_switches.tsv counts as on.
         family_check.py --flip qerev-apart
     runs once with that switch turned the other way and changes no file
     but the outputs; family_impact.py does that into a scratch folder and
     reports what moved, so the outputs stay as they are.

WHAT IT WRITES (in the word_map folder)
    families.tsv           root, family, steps, chain, link words, letters,
                           meaning overlap, flags, uses in the Old Testament
    family_review_report.txt      what changed against lxx.db's root_families,
                           the broken links, the stopped chains and the
                           letters-only joins and the heads settled by
                           step 6, most used first, for reading
    family_letters_only.tsv  every join made on the letters alone (section 5
                           of the review, in full)
    family_extended.tsv    every number with two or more extended forms A to F:
                           each form's uses and commonest English, and
                           whether a line has made it a word of its own
    family_overrides.tsv   only when it does not exist yet (an empty file
                           with a heading)

word_repeat_experiment.py reads families.tsv when it is there.

Usage:
    cd ~/projects/word_atlas/word_map
    ~/projects/word_atlas/venv/bin/python family_check.py
"""

import argparse
import json
import math
import os
import re
import sqlite3
import sys
from collections import Counter, defaultdict

# the standard head every Word Atlas report carries; the module lives in the main folder
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import atlas_report_head as head

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)

# The words that, standing just before an H-number, mean "derived from it".
# Longest first, so "feminine of" is found before "of" alone would be.
LINK_WORDS = [
    "denominative from", "patronymically from", "patronymic from", "patrial from",
    "intensive from", "reduplication from", "prolonged from", "contracted from",
    "contraction from", "feminine from", "plural from", "participle from",
    "variation from", "passive of", "participle of", "feminine of", "plural of",
    "dual of", "form of", "form for", "variation of", "variation for",
    "contracted for", "transposition for", "error for", "identical with",
    "corresponding to", "the same as", "same as", "root as", "root of", "from",
]
# Hedges: the link is kept but marked
HEDGES = ("probably", "perhaps", "apparently", "possibly", "uncertain", "doubtful")
# Not derivations: these never make a link even though an H-number follows
NOT_LINKS = ("compare", "akin to", "formed like", "multiple of", "that of")

NIQQUD = re.compile(r"[֑-ׇ]")
FINALS = str.maketrans("ךםןףץ", "כמנפצ")
# A chain stops before an ancestor that shares less meaning than this with
# the word it started from (see 3. MEANING above)
MEANING_GATE = 0.15
# The last number of Strong's Hebrew dictionary; the text's numbers above it
# (H9001 ...) mark prefixes and suffixes and are not words
LAST_STRONGS_HEBREW = 8674

STOP_ENGLISH = set("the a an of to in and or by be as is it its his her their on for with from "
                   "i.e. e.g. etc compare idiom especially properly figuratively literally "
                   "implication causatively also any which that this".split())


# ---------------------------------------------------------------------------
# Reading the dictionary
# ---------------------------------------------------------------------------

def extended_number(tag):
    """'H3384B' from the text's tag 'H3384B' or 'H0935G'; '' when it cannot be read."""
    m = re.match(r"H0*(\d+)([A-Za-z]?)", tag or "")
    return f"H{m.group(1)}{m.group(2)}" if m else ""


def is_extended(number):
    """True for a number with a letter after it: H3384B."""
    return re.fullmatch(r"H\d+[A-Za-z]", number) is not None


def is_number(number):
    """True for a Strong's number, plain or extended: H3384, H3384B."""
    return re.fullmatch(r"H\d+[A-Za-z]?", number) is not None


def num(number):
    """The number itself, for putting numbers in order: 3384 for H3384B."""
    return int(re.match(r"H(\d+)", number).group(1))


def plain_number(number):
    """H3384 for H3384B."""
    return re.match(r"H\d+", number).group(0)


def load_strongs(path):
    """The Hebrew dictionary as {number: entry}; the file is a JavaScript variable."""
    text = open(path, encoding="utf-8").read()
    return json.loads(text[text.index("{"): text.rindex("}") + 1])


def find_parent(derivation):
    """(parent, link words, hedged, aramaic) from a derivation, or None.

    The parent is the first H-number with a link phrase right before it;
    numbers inside a side remark ("Psalm 56:8 (H9 ...)") have none and are
    passed over.  No link when "and H..." follows it (a compound), or when
    the phrase is one of NOT_LINKS.
    """
    d = (derivation or "").replace("\n", " ")
    for m in re.finditer(r"H(\d+)", d):
        before = d[:m.start()].lower().rstrip()
        after = d[m.end():]
        if any(before.endswith(w) for w in NOT_LINKS):
            return None                  # "compare H....": the first real number is no derivation
        words = next((w for w in LINK_WORDS if before.endswith(w)), None)
        if words is None:
            continue                     # a number in a side remark: look further on
        # "from H1121 (...) and H3068 (...)": a compound, such as a name
        if re.match(r"\s*(\([^)]*\))?\s*[,;]?\s*(and|\+)\s+H\d+", after):
            return None
        hedged = any(h in before[-40:] for h in HEDGES)
        aramaic = "aramaic" in before
        return f"H{int(m.group(1))}", words, hedged, aramaic
    return None


# ---------------------------------------------------------------------------
# The letter test and the meaning test
# ---------------------------------------------------------------------------

def consonants(lemma):
    """The Hebrew letters of a lemma with the points removed and finals made ordinary."""
    return NIQQUD.sub("", lemma or "").translate(FINALS).replace(" ", "").replace("־", "")


def strong_letters(lemma):
    """The parent's letters that should survive in a derived word."""
    letters = consonants(lemma)
    if len(letters) >= 3 and letters.endswith("ה"):
        letters = letters[:-1]                       # lamed-he: banah, ra'ah
    letters = [c for c in letters if c not in "וי"]  # weak letters come and go
    collapsed = []
    for c in letters:                                # sabab: a doubled letter once
        if not collapsed or collapsed[-1] != c:
            collapsed.append(c)
    return collapsed


def skeleton(lemma):
    """The root letters of a word: formative letters taken off while three remain."""
    letters = consonants(lemma)

    def core(x):
        return [ch for ch in x if ch not in "וי"]

    for ending in ("ות", "ית", "ים", "ון", "ה"):
        if letters.endswith(ending) and len(core(letters[:-len(ending)])) >= 3:
            letters = letters[:-len(ending)]
            break
    for start in ("מ", "ת"):
        if letters.startswith(start) and len(core(letters[1:])) >= 3:
            letters = letters[1:]
            break
    out = []
    for ch in core(letters):
        if not out or out[-1] != ch:          # a doubled letter once
            out.append(ch)
    return out


def same_root(lemma_a, lemma_b):
    """True when two words come to the same three or more root letters."""
    a = skeleton(lemma_a)
    return len(a) >= 3 and (a == skeleton(lemma_b) or a == strong_letters(lemma_b))


def in_order(needle, hay):
    """How many letters of needle are found in hay, keeping their order."""
    i = 0
    found = 0
    for c in needle:
        j = hay.find(c, i)
        if j >= 0:
            found += 1
            i = j + 1
    return found


def letter_test(child_lemma, parent_lemma):
    need = strong_letters(parent_lemma)
    have = consonants(child_lemma)
    if not need:
        return "yes"
    found = in_order(need, have)
    if found == len(need):
        return "yes"
    if len(need) >= 3 and found == len(need) - 1:
        return "near"
    return "no"


def english_words(entry):
    """The English of a definition, cut to five letters, common words left out."""
    text = f"{entry.get('strongs_def', '')} {entry.get('kjv_def', '')}".lower()
    words = re.findall(r"[a-z]+", text)
    return {w[:5] for w in words if w not in STOP_ENGLISH and len(w) > 2}


class Meaning:
    """Rarity-weighted share of English between two dictionary entries."""

    def __init__(self, strongs):
        self.words = {n: english_words(e) for n, e in strongs.items()}
        df = Counter(w for ws in self.words.values() for w in ws)
        total = len(self.words)
        self.idf = {w: math.log(total / c) for w, c in df.items()}   # rare words weigh more

    def score(self, a, b):
        wa, wb = self.words.get(a, set()), self.words.get(b, set())
        if not wa or not wb:
            return None
        shared = sum(self.idf[w] for w in wa & wb)
        return shared / min(sum(self.idf[w] for w in wa), sum(self.idf[w] for w in wb))


# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description="Rebuild and check the Hebrew word families.")
    ap.add_argument("--strongs", default=os.path.join(
        PROJECT, "strongs3-master", "data_original", "strongs-hebrew-dictionary.js"))
    ap.add_argument("--lxx", default=os.path.join(PROJECT, "lxx.db"))
    ap.add_argument("--out", default=HERE)
    ap.add_argument("--flip", action="append", default=[],
                    help="a switch to turn the other way for this run only (may be given more than once)")
    args = ap.parse_args()

    strongs = load_strongs(args.strongs)

    # ---- 4: your corrections ----------------------------------------------
    overrides_path = os.path.join(args.out, "family_overrides.tsv")
    if not os.path.exists(overrides_path):
        with open(overrides_path, "w", encoding="utf-8") as f:
            f.write("# Your corrections to the word families.  One line each:\n"
                    "#   root<TAB>family<TAB>note\n"
                    "# A line here always wins over the rules in family_check.py.\n"
                    "# Example (remove the # to use it): give dor 'generation' a family of its own\n"
                    "# H1755\tH1755\tdor generation is not dur dwell\n")
    # ---- 8: the switches ---------------------------------------------------
    # family_switches.tsv: name <tab> on or off <tab> what it does.  It is
    # hand-kept like the corrections, and is never written by this program.
    switches = {}
    switches_path = os.path.join(args.out, "family_switches.tsv")
    if os.path.exists(switches_path):
        for line in open(switches_path, encoding="utf-8"):
            if line.startswith("#") or not line.strip():
                continue
            cells = [c.strip() for c in line.rstrip("\n").split("\t")]
            if len(cells) >= 2:
                switches[cells[0]] = cells[1].lower() in ("on", "yes", "1", "true")
    for name in args.flip:
        switches[name] = not switches.get(name, True)      # the other way, for this run only

    overrides = {}
    used_switches = Counter()         # switch name -> lines that carry it
    lines_passed_over = 0             # lines whose switch is off
    for line in open(overrides_path, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        cells = line.rstrip("\n").split("\t")
        if len(cells) >= 2:
            switch = cells[3].strip() if len(cells) > 3 else ""
            if switch:
                used_switches[switch] += 1
                if not switches.get(switch, True):
                    lines_passed_over += 1
                    continue                               # switched off: as if it were not there
            overrides[cells[0].strip()] = (cells[1].strip(), cells[2].strip() if len(cells) > 2 else "")

    # ---- 7: extended numbers named in the corrections ------------------------
    # An extended form (H3384B) named in a line, on either side, is counted as
    # a word of its own; every other form stays under its plain number.
    split_forms = {n for word, (fam, _) in overrides.items() for n in (word, fam) if is_extended(n)}

    lxx = sqlite3.connect(f"file:{args.lxx}?mode=ro", uri=True)
    tahot = ("select t.root, t.strongs, t.name_kind, t.lemma, t.gloss "
             "from tokens t join verses v using(verse_id) where v.corpus = 'TAHOT'")
    uses = Counter()
    name_uses = Counter()
    form_uses = defaultdict(Counter)      # plain number -> its extended forms and their uses
    form_names = Counter()                # extended form -> uses tagged as a name
    form_gloss = defaultdict(Counter)     # extended form -> the English it is given
    form_lemma = defaultdict(Counter)     # extended form -> its Hebrew
    for root, tag, name_kind, token_lemma, token_gloss in lxx.execute(tahot):
        # H9001 and up are the TAHOT codes for prefixes and suffixes, not words.
        # Strong's Hebrew ends at H8674, so only numbers above that are left
        # out.  (The test used to be "starts with H9", which also dropped the
        # real words H9 to H999: bo "come" H935, bachar "choose" H977 ...)
        if root[1:].isdigit() and int(root[1:]) > LAST_STRONGS_HEBREW:
            continue
        form = extended_number(tag)
        if form and plain_number(form) == root:
            form_uses[root][form] += 1
            form_lemma[form][token_lemma] += 1
            if token_gloss:
                form_gloss[form][token_gloss.replace("[", "").replace("]", "").replace("<", "")
                                 .replace(">", "").strip("?!.,;: ").lower()] += 1
            if name_kind:
                form_names[form] += 1
        # the word this use is counted under: its extended form if a line names it
        root = form if form in split_forms else root
        uses[root] += 1
        if name_kind:
            name_uses[root] += 1
    names = {r for r in uses if name_uses[r] * 2 > uses[r]}
    old_family = dict(lxx.execute("select root, family from root_families where root like 'H%'"))
    lxx.close()

    # ---- 1 to 3: a checked parent for every number ------------------------
    parent = {}       # number -> parent number, only for links that are kept
    link_info = {}    # number -> (words, hedged, aramaic, letters)
    broken = []       # (number, parent, words, letters)
    for number, entry in strongs.items():
        found = find_parent(entry.get("derivation"))
        if not found:
            continue
        up, words, hedged, aramaic = found
        if up not in strongs or up == number:
            continue
        letters = "aramaic" if aramaic else letter_test(entry.get("lemma"), strongs[up].get("lemma"))
        if letters == "no":
            broken.append((number, up, words, hedged))
            continue
        parent[number] = up
        link_info[number] = (words, hedged, aramaic, letters)

    # A split form has no entry of its own in Strong's dictionary: it shows its
    # plain number's lemma and English, and has no link upward but your lines.
    for form in split_forms:
        base = plain_number(form)
        if base in strongs and form not in strongs:
            strongs[form] = dict(strongs[base])
            if form_lemma[form]:
                strongs[form]["lemma"] = form_lemma[form].most_common(1)[0][0]
            if form_gloss[form]:
                strongs[form]["kjv_def"] = form_gloss[form].most_common(1)[0][0]

    # ---- follow the chains -------------------------------------------------
    meaning = Meaning(strongs)
    lemma = {n: e.get("lemma", "") for n, e in strongs.items()}

    def follow_all(parent_now):
        """Every used number's chain under one set of parent links.

        Returns the chains, the stops and the letters-only joins (both for
        the review), and the chain function itself so that a head which is
        not in the text can be followed too.
        """
        stopped = []      # (number, the ancestor it stopped before, score) for the review
        letters_only = [] # (number, ancestor) joined on letters with no meaning in common

        def chain_of(number):
            """The links from a number up to its family head, gate by gate."""
            if number in names and number not in overrides:
                return [number]                   # a name keeps its own number
            chain = [number]
            while len(chain) <= 8:
                here = chain[-1]
                if here in overrides:
                    fam = overrides[here][0]
                    if fam == here or fam in chain:
                        break                     # an override ends the chain where it says
                    chain.append(fam)
                    if fam not in overrides:
                        break
                    continue                      # the family named has a line of its own: follow it
                up = parent_now.get(here)
                if not up or up in chain or up in names:
                    break                         # a word is never filed under a name
                sc = meaning.score(number, up)
                by_letters = same_root(lemma.get(number), lemma.get(up))
                by_meaning = sc is not None and sc >= MEANING_GATE
                if not (by_letters or by_meaning):
                    stopped.append((number, up, sc or 0.0))
                    break                         # neither the letters nor the meaning hold: stop here
                if by_letters and not sc:
                    letters_only.append((number, up))
                chain.append(up)
            return chain

        chains = {n: chain_of(n) for n in uses if is_number(n)}
        return chains, stopped, letters_only, chain_of

    # ---- 6: one family, one head -------------------------------------------
    # The chains are followed, the heads are checked, and where a head is not
    # its own head one thing is settled; then the chains are followed again,
    # until every head is its own head.  Each pass only removes a link or
    # sends members up, so it always comes to an end.
    parent_now = dict(parent)   # the links as settled so far (parent itself is not changed)
    follows = set()             # heads whose members follow them up (6c)
    pairs_joined = []           # (head kept, the other word)               6a
    heads_kept = []             # (head, parent cut away, uses stopping, own uses)  6b
    members_sent_up = []        # (head, family they now go to, uses carried, own uses)  6c
    for _ in range(40):
        chains, stopped, letters_only, chain_of = follow_all(parent_now)
        raw = {n: c[-1] for n, c in chains.items()}

        def head_of(h):
            """Where a head's own chain ends (the head may not be in the text)."""
            return raw[h] if h in raw else chain_of(h)[-1]

        def settled_family(n):
            """A number's family once the heads that 'follow' are passed through."""
            f, seen = head_of(n), {n}
            while f in follows and f not in seen:
                seen.add(f)
                f = head_of(f)
            return f

        final = {n: settled_family(n) for n in raw}
        heads = {f for n, f in final.items() if f != n}
        loose = {h: head_of(h) for h in heads if head_of(h) != h and h not in follows}
        if not loose:
            break
        done = set()
        for h in sorted(loose, key=num):
            g = loose[h]
            if h in done:
                continue
            if h in overrides:
                continue        # your line put it there; its target is settled as a head itself
            if head_of(g) == h:
                # 6a. two words that name each other: one family, the more used word is head
                keep, other = (h, g) if (uses[h], -num(h)) >= (uses[g], -num(g)) else (g, h)
                parent_now.pop(keep, None)
                pairs_joined.append((keep, other))
                done.update((h, g))
                continue
            stopping = sum(uses[n] for n, f in final.items() if f == h and n != h)
            if stopping > uses[h]:
                # 6b. the words that stop here outweigh the head: the head stays
                heads_kept.append((h, parent_now.get(h), stopping, uses[h]))
                parent_now.pop(h, None)
            else:
                # 6c. the head outweighs them: they follow it up
                follows.add(h)
                members_sent_up.append((h, stopping, uses[h]))
            done.add(h)

    def full_chain(number):
        """A number's chain, carried on through any head that follows its own."""
        chain = list(chains[number])
        while chain[-1] in follows:
            more = chains[chain[-1]] if chain[-1] in chains else chain_of(chain[-1])
            if len(more) < 2 or more[1] in chain:
                break
            chain += more[1:]
        return chain

    rows = []
    for number in sorted((n for n in uses if is_number(n)), key=lambda n: (num(n), n)):
        chain = full_chain(number)
        family = chain[-1]
        info = link_info.get(number)
        ov = meaning.score(number, family) if family != number else None
        flags = []
        if number in overrides:
            flags.append("override")
        if info and info[1]:
            flags.append("hedged")
        if info and info[3] == "near":
            flags.append("near letters")
        if number in names:
            flags.append("name")
        rows.append({
            "root": number, "family": family, "steps": len(chain) - 1,
            "chain": " > ".join(chain),
            "link": info[0] if info else "",
            "letters": info[3] if info else "",
            "meaning": "" if ov is None else f"{ov:.2f}",
            "flags": ", ".join(flags),
            "uses": uses[number],
            "lemma": strongs.get(number, {}).get("lemma", ""),
            "gloss": (strongs.get(number, {}).get("kjv_def", "") or "")[:60],
        })

    with open(os.path.join(args.out, "families.tsv"), "w", encoding="utf-8") as f:
        cols = list(rows[0].keys())
        f.write("\t".join(cols) + "\n")
        for r in rows:
            f.write("\t".join(str(r[c]) for c in cols) + "\n")

    # ---- the review ----------------------------------------------------------
    fam_of = {r["root"]: r["family"] for r in rows}
    gloss = {n: (e.get("kjv_def", "") or "")[:50] for n, e in strongs.items()}

    def show(n):
        return f"{n} {lemma.get(n, '')} ({gloss.get(n, '')})"

    joined = [r for r in rows if fam_of[r["root"]] != old_family.get(r["root"], r["root"])]
    gained = [r for r in joined if r["family"] != r["root"]]
    lost = [r for r in joined if r["family"] == r["root"]]
    broken_used = sorted([b for b in broken if b[0] in uses], key=lambda b: -uses[b[0]])

    top = head.ReportHead(
        title="Family check: what the word families are built from, and what to look at",
        script=__file__,
        holds=["The record of one building of the Hebrew word families.  It says how many families "
               "there are and then lists, in six numbered sections, the words whose family was "
               "decided in a way worth a second look, the most used first.  It is the place to "
               "find a word that has been joined to the wrong family or left out of the right one.",
               "1: words joined or moved against the older families of lxx.db.  2: words taken out "
               "of a family.  3: links broken because the letters do not agree.  4: chains that "
               "stop part way.  5: words joined on their letters alone.  6: what the rule of one "
               "family, one head changed.",
               "A fault found here is mended by a line in family_overrides.tsv, never by changing "
               "this file, which is written afresh each time.  The families themselves are in "
               "families.tsv."],
        terms=["family", "head", "member", "Strong's number", "extended number", "chain",
               "correction", "switch", "uses", "TAHOT"],
        more_terms=[("root letters", "The consonants of a Hebrew word.  A word is kept in a family only "
                                     "if its letters agree with the head's, or its meaning is close."),
                    ("near miss", "A link the meaning test all but accepted: worth a look."),
                    ("one family, one head", "No family head may itself be filed under another family. "
                                             " Where it was, the two are joined or the head is cut loose.")],
        examples=[("family_check.py", "build the families and write this report"),
                  ("family_check.py --flip ish-isha-apart --out /tmp/trial",
                   "try one switch the other way, in another folder"),
                  ("family_impact.py ish-isha-apart", "the same trial, with what it changes set out")],
        switches=[("--flip NAME", "turn one switch of family_switches.tsv the other way for this run; "
                                  "may be given more than once"),
                  ("--out FOLDER", "where to write the files (this folder unless given)"),
                  ("--lxx FILE", "the database with the TAHOT Hebrew text"),
                  ("--strongs FILE", "Strong's Hebrew dictionary (Open Scriptures)")],
        built_from=["Strong's Hebrew dictionary (strongs3-master)", "lxx.db (TAHOT, the Hebrew text)",
                    "family_overrides.tsv (your corrections) and family_switches.tsv (your switches)"])
    # A real build (written to this folder) sends its report to the one reports folder;
    # a trial build (--out a scratch folder) keeps its report with the trial
    review_path = (head.report_file("family_review", subfolder="word_map")
                   if os.path.abspath(args.out) == HERE else os.path.join(args.out, "family_review_report.txt"))
    out = top.lines(review_path) + [
           f"Hebrew numbers used in the TAHOT text: {len(rows)}",
           f"in a family with another number: {sum(1 for r in rows if r['steps'] > 0)}",
           f"families: {len({r['family'] for r in rows})}",
           f"your corrections applied: {len(overrides)}",
           "",
           f"1. JOINED OR MOVED AGAINST lxx.db root_families ({len(gained)}), most used first",
           "   (mostly links Strong's words as 'feminine of', 'participle of', 'plural of' ...)", ""]
    for r in sorted(gained, key=lambda r: -r["uses"])[:150]:
        was = old_family.get(r["root"], r["root"])
        out.append(f"   {r['uses']:>5}  {show(r['root'])}\n          now in {show(r['family'])}"
                   f"   [was {was}; by '{r['link']}'; letters {r['letters']}]")
    if len(gained) > 150:
        out.append(f"   ... and {len(gained) - 150} more in families.tsv")
    out += ["", f"2. TAKEN OUT OF A FAMILY ({len(lost)}): the tests above now keep them apart", ""]
    for r in sorted(lost, key=lambda r: -r["uses"])[:80]:
        out.append(f"   {r['uses']:>5}  {show(r['root'])}   [was in {show(old_family.get(r['root']))}]")
    out += ["", f"3. LINKS BROKEN BY THE LETTER TEST ({len(broken_used)} used in the text): Strong's says"
            " derived, but the parent's letters are not in the word", ""]
    for n, up, words, hedged in broken_used[:80]:
        out.append(f"   {uses[n]:>5}  {show(n)}\n          '{words}' {show(up)}{'  (hedged)' if hedged else ''}")
    stopped_used = sorted([x for x in stopped if x[0] in uses], key=lambda x: (-x[2], -uses[x[0]]))
    out += ["", f"4. CHAINS STOPPED ({len(stopped_used)}): Strong's goes on, but the next word has",
            f"   other root letters and a meaning score under {MEANING_GATE}.  Near misses first",
            "   (the higher scores are the ones most worth a look); any that should join,",
            "   put in family_overrides.tsv.", ""]
    for n, up, sc in stopped_used[:150]:
        out.append(f"   {uses[n]:>5}  {show(n)}\n          stopped before {show(up)}   score {sc:.2f}")
    lo = sorted({x for x in letters_only if x[0] in uses}, key=lambda x: -uses[x[0]])
    out += ["", f"5. JOINED ON THE LETTERS ALONE, NO MEANING IN COMMON ({len(lo)}), most used first.",
            "   The same letters can be two roots (na'ar youth, na'ar yell).  Any that should",
            "   stand alone, put in family_overrides.tsv as  root<TAB>root.", ""]
    for n, up in lo[:150]:
        out.append(f"   {uses[n]:>5}  {show(n)}\n          joined to {show(up)}")
    if len(lo) > 150:
        out.append(f"   ... and {len(lo) - 150} more in family_letters_only.tsv")
    # section 6: what step 6 settled, so that each can be read and turned round
    def fam_uses(h):
        return sum(r["uses"] for r in rows if r["family"] == h)

    out += ["", f"6. ONE FAMILY, ONE HEAD ({len(pairs_joined) + len(heads_kept) + len(members_sent_up)} settled).",
            "   Before this step these families were counted under two names.", "",
            f"   6a. PAIRS THAT NAME EACH OTHER, now one family ({len(pairs_joined)}).  If the two are",
            "       really two roots spelled alike, part them with a line for each:",
            "       word<TAB>word.", ""]
    for keep, other in sorted(pairs_joined, key=lambda x: -fam_uses(x[0])):
        out.append(f"   {fam_uses(keep):>5}  {show(keep)}  [{uses[keep]} uses]\n"
                   f"          with {show(other)}  [{uses[other]} uses]")
    out += ["", f"   6b. HEADS KEPT WITH THEIR MEMBERS, cut from their own parent ({len(heads_kept)}).",
            "       To send a head and its members up after all:  head<TAB>parent.", ""]
    for h, up, stopping, own in sorted(heads_kept, key=lambda x: -(x[2] + x[3])):
        out.append(f"   {stopping + own:>5}  {show(h)}  [{own} uses, {stopping} more stop here]\n"
                   f"          cut from {show(up)}")
    out += ["", f"   6c. MEMBERS THAT FOLLOW THEIR HEAD UP ({len(members_sent_up)}).",
            "       To keep a head where it is, apart from its parent:  head<TAB>head.", ""]
    for h, stopping, own in sorted(members_sent_up, key=lambda x: -x[1]):
        out.append(f"   {stopping:>5}  uses follow {show(h)}  [{own} uses]\n"
                   f"          up into {show(fam_of.get(h, h))}")
    # the whole list, for sorting and reading (family_sort.py reads it)
    with open(os.path.join(args.out, "family_letters_only.tsv"), "w", encoding="utf-8") as f:
        f.write("uses\troot\tlemma\tgloss\tjoined_to\tparent_lemma\tparent_gloss\n")
        for n, up in lo:
            f.write(f"{uses[n]}\t{n}\t{lemma.get(n, '')}\t{gloss.get(n, '')}\t"
                    f"{up}\t{lemma.get(up, '')}\t{gloss.get(up, '')}\n")
    # every number with two or more forms A to F, for reading (step 7)
    with open(os.path.join(args.out, "family_extended.tsv"), "w", encoding="utf-8") as f:
        f.write("number\tform\tuses\tname_uses\tlemma\tenglish\tits_own_word\tfamily\n")
        for base in sorted(form_uses, key=num):
            forms = form_uses[base]
            if sum(1 for x in forms if "A" <= x[-1] <= "F") < 2:
                continue
            for form in sorted(forms):
                unit = form if form in split_forms else base
                english = "; ".join(g for g, _ in form_gloss[form].most_common(3))
                hebrew = form_lemma[form].most_common(1)[0][0] if form_lemma[form] else ""
                f.write(f"{base}\t{form}\t{forms[form]}\t{form_names[form]}\t{hebrew}\t{english}\t"
                        f"{'yes' if form in split_forms else ''}\t{fam_of.get(unit, unit)}\n")
    with open(review_path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")

    print(f"families.tsv written to {args.out}")
    print(f"report written to {review_path}")
    print(f"joined or moved {len(gained)}, taken out {len(lost)}, broken by letters {len(broken_used)}, "
          f"chains stopped {len(stopped_used)}, letters alone {len(lo)}, corrections {len(overrides)}")
    print(f"one family, one head: {len(pairs_joined)} pairs joined, {len(heads_kept)} heads kept, "
          f"{len(members_sent_up)} sets of members sent up")
    print(f"extended forms counted as words of their own: {len(split_forms)}")
    if used_switches:
        off = sorted(n for n in used_switches if not switches.get(n, True))
        print(f"switches: {len(used_switches) - len(off)} on, {len(off)} off"
              + (f" ({', '.join(off)})" if off else "")
              + (f"; flipped for this run: {', '.join(args.flip)}" if args.flip else ""))


if __name__ == "__main__":
    main()

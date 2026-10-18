#!/usr/bin/env python3
"""title.py - lint a YouTube title and thumbnail pairing before you publish it.

    python3 title.py --title "..." --thumb "AI RAN IT"
    python3 title.py titles.txt            # one per line, ranked
    python3 title.py --title "..." --json

The pairing is the unit, not the title. A title that repeats the thumbnail text wastes half the
click surface, and that is the single most common mistake this checks for.

Length: YouTube truncates around 60 characters on desktop search and around 40 on a mobile home
feed. Both limits are reported because they are different failures - a desktop truncation loses the
tail, a mobile one can lose the subject.
"""
import json, re, sys, os

DESKTOP, MOBILE, HARD = 60, 40, 100
VAGUE = {"amazing","incredible","insane","crazy","huge","massive","ultimate","best","powerful",
         "secret","revolutionary","mindblowing","epic","perfect","complete","everything"}
STOP = {"the","a","an","of","for","to","in","on","and","or","is","are","with","your","you","my","i",
        "this","that","it","how","what","why"}

def words(t): return re.findall(r"[a-z0-9']+", t.lower())

MONTHS = {"january","february","march","april","may","june","july","august","september","october",
          "november","december","jan","feb","mar","apr","jun","jul","aug","sep","sept","oct","nov","dec"}

def proper_nouns(t):
    """Names the title carries. 'sure' = an acronym (HDFC, SEBI) or a capitalised word mid-sentence in a
    title that is not Title Case. 'maybe' = capitalised words in a Title Case title, where every word
    is capitalised and a name cannot be told apart from the rest."""
    toks = t.split()
    caps = [i for i, w in enumerate(toks) if w[:1].isupper()]
    title_case = len(toks) > 2 and len(caps) / len(toks) >= 0.6
    sure, maybe = [], []
    for i, w in enumerate(toks):
        bare = re.sub(r"[^A-Za-z']", "", w)
        lw = bare.lower()
        if not bare or lw in STOP or lw in VAGUE: continue
        if lw in MONTHS: sure.append(bare); continue
        if 2 <= len(bare) <= 5 and bare.isupper() and len(caps) < len(toks): sure.append(bare); continue
        if not bare[:1].isupper() or i == 0 or toks[i - 1][-1:] in ".?!:": continue
        (maybe if title_case else sure).append(bare)
    return {"sure": sure, "maybe": maybe}

def check(title, thumb=None):
    t = title.strip()
    n = len(t)
    issues, good, checks = [], [], []
    if n > HARD: issues.append(("length", f"{n} characters - YouTube's hard limit is {HARD}"))
    elif n > DESKTOP: issues.append(("length", f"{n} characters - desktop search cuts near {DESKTOP}"))
    else: good.append(f"{n} characters, inside the {DESKTOP}-character desktop cut")
    if n > MOBILE:
        head = t[:MOBILE].rsplit(" ", 1)[0]
        issues.append(("mobile", f'a mobile feed shows about "{head}..." - check the subject survives'))
    caps = [w for w in t.split() if len(w) > 2 and w.isupper()]
    if len(caps) > 2: issues.append(("shouting", f"{len(caps)} all-caps words - two is the ceiling before it reads as spam"))
    elif caps: good.append(f"{len(caps)} all-caps word for emphasis")
    v = [w for w in words(t) if w in VAGUE]
    if v: issues.append(("vague", f"{', '.join(sorted(set(v)))} - swap for a number, a name or a date"))
    nums = re.findall(r"\d[\d,.]*%?", t)
    names = proper_nouns(t)
    if nums: good.append(f"carries a concrete figure ({', '.join(nums[:3])})")
    elif names["sure"]: good.append(f"names something specific ({', '.join(names['sure'][:3])})")
    elif names["maybe"]:
        # Title Case hides names - every word is capitalised - so this is a prompt to look, not a fail.
        checks.append(("name?", f"no number or date; if {', '.join(names['maybe'][:3])} is a real name, that counts"))
    else: issues.append(("no-number", "no number, date or name - the most reliable single fix"))
    if t.endswith("?"): good.append("open question in the title")
    front = [w for w in words(t)[:3] if w not in STOP]
    if not front: issues.append(("front-load", "the first three words are all filler - move the subject forward"))
    if thumb:
        tw, hw = set(words(t)) - STOP, set(words(thumb)) - STOP
        shared = tw & hw
        if shared:
            issues.append(("duplicate", f"thumbnail repeats the title on {', '.join(sorted(shared))} - "
                                        "the thumbnail should say what the title does not"))
        else:
            good.append("thumbnail and title carry different words")
        if len(words(thumb)) > 3:
            issues.append(("thumb-length", f"{len(words(thumb))} words on the thumbnail - three is the ceiling at feed size"))
    score = max(0, min(100, 100 - 14 * len(issues) - 5 * len(checks) + 4 * len(good)))
    return {"title": t, "chars": n, "score": score, "issues": issues, "checks": checks, "good": good}

def show(r):
    print(f'\n  "{r["title"]}"')
    print(f"  {r['chars']} chars   score {r['score']}/100")
    for k, m in r["issues"]: print(f"    x  {k:<12} {m}")
    for k, m in r["checks"]: print(f"    ?  {k:<12} {m}")
    for m in r["good"]:      print(f"    ok              {m}")

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    thumb = a[a.index("--thumb") + 1] if "--thumb" in a else None
    if "--title" in a:
        rows = [check(a[a.index("--title") + 1], thumb)]
    elif a and os.path.exists(a[0]):
        rows = [check(l, thumb) for l in open(a[0]).read().splitlines() if l.strip()]
    else:
        print(__doc__); sys.exit(1)
    rows.sort(key=lambda r: -r["score"])
    if as_json: print(json.dumps(rows, indent=1)); return
    for r in rows: show(r)
    print()

if __name__ == "__main__":
    main()

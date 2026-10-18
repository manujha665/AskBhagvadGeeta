#!/usr/bin/env python3
"""claims.py - the gate a finance newsletter passes before it becomes a video.

    python3 claims.py post.md                 # markdown or plain text
    python3 claims.py post.md --wpm 140       # your own speaking pace
    python3 claims.py post.md --json

On a page a reader can check your footnote. On camera nobody can, so every number has to be
sourced before it is said out loud, and anything that sounds like a tip has to be caught before
a regulator or a commenter catches it. This prints four things:

  CLAIMS      every sentence carrying a number (%, Rs/₹, crore, lakh, bps, x, years), marked
              SOURCED (link or attribution in the sentence), PARA (a source somewhere in the same
              paragraph) or UNSOURCED
  SECURITIES  names that look like stocks or tickers, and any sentence pairing one with a
              buy/sell/target verb - the sentences that read as a recommendation
  RED FLAGS   phrases that read as promises: "guaranteed returns", "multibagger", "sure shot"...
  SHAPE       word count, spoken runtime, and the sections by heading with how long each runs -
              the chapter plan, and the 100-150 word sections that are Shorts already

WHAT IT CANNOT DO. It does not know whether a number is TRUE, only whether you said where it came
from. It does not know the rules that apply to you. It is a tripwire, not a compliance review.
"""
import json, os, re, sys

NUM = re.compile(r"(₹\s?\d|\brs\.?\s?\d|\binr\s?\d|\d[\d,.]*\s?(%|percent|per cent|bps|x\b|cr\b|crore|lakh|"
                 r"lac\b|bn\b|billion|million|mn\b|trillion|k\b)|\b(19|20)\d{2}\b|\b\d+(\.\d+)?\s?(years?|"
                 r"months?|quarters?|times)\b|\$\s?\d)", re.I)
SOURCE = re.compile(r"(\]\(https?://|https?://|\bsource[sd]?\b|according to|\bper (the )?(rbi|sebi|amfi|nse|bse|"
                    r"annual report|filing)|\bdata (from|by)\b|\breported by\b|as of\b|\[\^?\d+\]|\bfiled\b|"
                    r"\b(annual|quarterly) report\b|\bscreener\b|\bdrhp\b|\bcon[- ]?call\b|\binvestor presentation\b)", re.I)
RED = ["guaranteed return", "guaranteed returns", "assured return", "sure shot", "sure-shot", "multibagger",
       "multi-bagger", "risk free", "risk-free", "can't lose", "cannot lose", "double your money",
       "jackpot", "must buy", "buy now", "don't miss", "next big", "100% safe", "no risk", "zero risk",
       "get rich", "easy money", "insider", "tip of the day", "stock tip", "target price", "will go up",
       "will definitely", "never fall", "rocket"]
RECO = re.compile(r"\b(buy|buying|sell|selling|accumulate|add(ing)? (more|on dips)|exit|book profits?|target|"
                  r"stop[- ]?loss|entry (point|price)|avoid|switch (to|into)|invest in)\b", re.I)
# common capitalised finance words that are not securities
NOT_SEC = set("""SIP SIPS EMI GDP RBI SEBI AMFI CAGR XIRR PE PB EV EBITDA ROE ROCE ROA EPS NAV AMC ETF ETFS IPO FD
FDS PPF NPS EPF ELSS US USA UK EU AI CEO CFO COO MD FII FIIS DII DIIS FPI FPIS MF MFS LTCG STCG GST TDS ITR
HUF NRI KYC UPI NBFC NBFCS PSU PSUS FMCG IT GOI CPI WPI MPC YOY QOQ FY TTM NIM NPA NPAS GNPA NNPA CASA
CAPEX OPEX FCF DCF WACC IRR ROI NSE BSE MCX OK TV PDF FAQ CTA USD INR TL DR PS NB AND THE FOR NOT BUT""".split())
TICKER = re.compile(r"\b(?:NSE|BSE)\s?:\s?([A-Z][A-Z0-9&-]{1,15})\b|\b([A-Z][A-Z&]{1,9})\b")
DISCLAIMER = re.compile(r"(not (investment|financial) advice|for (educational|information(al)?) purposes|"
                        r"educational only|do your own research|consult (a|your) (sebi[- ]registered|financial)|"
                        r"not a (buy|sell) recommendation|not a recommendation)", re.I)

def strip_md(t):
    t = re.sub(r"```.*?```", " ", t, flags=re.S)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
    return t

def paragraphs(t):
    return [p.strip() for p in re.split(r"\n\s*\n", t) if p.strip()]

def sentences(p):
    flat = re.sub(r"\s+", " ", p)
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"“(₹*#\-])", flat) if s.strip()]

def visible(s):
    """The sentence as it would be read aloud: link text kept, urls and markdown syntax dropped."""
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"https?://\S+", "", s)
    return re.sub(r"[*_`#>]+", "", s).strip()

def words(t): return re.findall(r"[A-Za-z0-9₹'%.,-]+|[^\x00-\x7F]+", visible(t))

def sections(text, wpm):
    out, cur = [], {"heading": "(opening)", "words": 0}
    for line in text.splitlines():
        m = re.match(r"^\s{0,3}#{1,4}\s+(.*)", line)
        if m:
            if cur["words"]: out.append(cur)
            cur = {"heading": visible(m.group(1)), "words": 0}
        else:
            cur["words"] += len(words(line))
    if cur["words"]: out.append(cur)
    for s in out:
        s["seconds"] = round(s["words"] / wpm * 60)
        s["short"] = 100 <= s["words"] <= 150
    return out

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    wpm = float(a[a.index("--wpm") + 1]) if "--wpm" in a else 150.0
    vals = {a[i + 1] for i, x in enumerate(a[:-1]) if x == "--wpm"}
    files = [x for x in a if not x.startswith("--") and x not in vals]
    if not files or not os.path.exists(files[0]): print(__doc__); sys.exit(1)
    raw = open(files[0], encoding="utf-8", errors="replace").read()
    text = strip_md(raw)

    claims, recos, secs = [], [], {}
    for p in paragraphs(text):
        para_sourced = bool(SOURCE.search(p))
        for s in sentences(p):
            v = visible(s)
            if re.match(r"^\s*#", s) or not v: continue
            found = []
            for m in TICKER.finditer(v):
                name = m.group(1) or m.group(2)
                if name and name.upper() not in NOT_SEC and not (m.group(2) and len(name) < 3):
                    found.append(name); secs[name] = secs.get(name, 0) + 1
            if NUM.search(v):
                status = "SOURCED" if SOURCE.search(s) else "PARA" if para_sourced else "UNSOURCED"
                claims.append({"status": status, "text": v[:220]})
            if found and RECO.search(v):
                recos.append({"names": sorted(set(found)), "verb": RECO.search(v).group(0), "text": v[:220]})
    low = raw.lower()
    hits = {r for r in RED if r in low}
    red = sorted(r for r in hits if not any(r != o and r in o for o in hits))
    shape = sections(text, wpm)
    total = sum(len(words(l)) for l in text.splitlines() if not re.match(r"^\s{0,3}#{1,4}\s", l))
    out = {"source": files[0], "words": total, "wpm": wpm, "spoken_minutes": round(total / wpm, 1),
           "claims": claims, "unsourced": sum(1 for c in claims if c["status"] == "UNSOURCED"),
           "securities": dict(sorted(secs.items(), key=lambda kv: -kv[1])), "recommendation_like": recos,
           "red_flags": red, "disclaimer": bool(DISCLAIMER.search(raw)), "sections": shape}
    out["gate"] = "STOP" if (out["unsourced"] or recos or red) else "GO"
    if as_json: print(json.dumps(out, indent=1, ensure_ascii=False)); return

    print(f"\n  {files[0]}   {total} words   ~{out['spoken_minutes']} min spoken at {wpm:.0f} wpm")
    if out["spoken_minutes"] > 14:
        print(f"  that is long for one video - cut to ~{int(12 * wpm)} words for 12 minutes, or split it in two")
    print(f"\n  CLAIMS      {len(claims)} sentences with a number, {out['unsourced']} unsourced")
    for c in claims:
        mark = {"SOURCED": "ok  ", "PARA": "para", "UNSOURCED": "x   "}[c["status"]]
        print(f"    {mark}  {c['text'][:110]}")
    print(f"\n  SECURITIES  {', '.join(f'{k} ({v})' for k, v in list(secs.items())[:12]) or 'none named'}")
    for r in recos:
        print(f"    reads as a recommendation ({r['verb']!r} + {', '.join(r['names'])}):")
        print(f"      {r['text'][:140]}")
    print(f"\n  RED FLAGS   {', '.join(red) if red else 'none'}")
    print(f"  DISCLAIMER  {'present' if out['disclaimer'] else 'MISSING - the video and the page both need one'}")
    print("\n  SHAPE       sections by heading (S = 100-150 words, a Short already)")
    for s in shape:
        print(f"    {'S' if s['short'] else ' '}  {s['seconds']:4d}s  {s['words']:4d}w  {s['heading'][:60]}")
    print(f"\n  GATE        {out['gate']}" + ("" if out["gate"] == "GO" else
          " - source every x line, rewrite every recommendation-like line as analysis, drop the red flags"))
    print()

if __name__ == "__main__":
    main()

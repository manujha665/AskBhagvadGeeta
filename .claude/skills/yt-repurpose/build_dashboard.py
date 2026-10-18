#!/usr/bin/env python3
"""build_dashboard.py - collect every study's 05-data.csv into one data library page.

    python3 build_dashboard.py                         # content/*/ -> site/data-library/index.html
    python3 build_dashboard.py --content content --out site/data-library/index.html
    python3 build_dashboard.py --demo                  # build from the demo studies beside this file
    python3 build_dashboard.py --fragment preview.html # also write a page fragment for an artifact preview

Each study folder holds 05-data.csv (entity,sector,metric,value,unit,period,source,source_url,as_of)
and 05-website.md, whose front matter gives the title, date, slug and links. A row only gets into
the library if it has an entity, a metric, a numeric value and a source - the same rule as the
claims gate. Rejected rows are printed with the reason, not dropped quietly.

When the content folder has no studies yet, it falls back to the demo studies and the page says
so in a banner. Nothing is uploaded anywhere: the output is one self-contained HTML file.
"""
import csv, datetime, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "dashboard.template.html")
COLS = ["entity", "sector", "metric", "value", "unit", "period", "source", "source_url", "as_of"]

def front_matter(path):
    meta = {}
    if not os.path.exists(path): return meta
    m = re.match(r"^---\s*\n(.*?)\n---", open(path, encoding="utf-8").read(), re.S)
    for line in (m.group(1).splitlines() if m else []):
        if ":" in line:
            k, v = line.split(":", 1)
            v = v.strip()
            if v.startswith("[") and v.endswith("]"):
                v = [x.strip() for x in v[1:-1].split(",") if x.strip()]
            meta[k.strip()] = v
    return meta

def number(v):
    v = (v or "").strip().replace(",", "").replace("₹", "").replace("%", "")
    try: return float(v)
    except ValueError: return None

def collect(root):
    studies, rows, rejected = [], [], []
    for folder in sorted(glob.glob(os.path.join(root, "*", ""))):
        data = os.path.join(folder, "05-data.csv")
        if not os.path.exists(data): continue
        name = os.path.basename(os.path.normpath(folder))
        meta = front_matter(os.path.join(folder, "05-website.md"))
        slug = meta.get("slug") or re.sub(r"^\d{4}-\d{2}-\d{2}-", "", name)
        date = meta.get("date") or (name[:10] if re.match(r"\d{4}-\d{2}-\d{2}", name) else "")
        link = lambda k: meta.get(k) if meta.get(k) and meta.get(k) != "TODO" else ""
        studies.append({"slug": slug, "title": meta.get("title") or slug.replace("-", " ").capitalize(),
                        "description": meta.get("description", ""), "date": date,
                        "tags": meta.get("tags", []), "video": link("video"), "newsletter": link("newsletter")})
        with open(data, newline="", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            missing = [c for c in COLS if c not in (reader.fieldnames or [])]
            if missing:
                rejected.append((name, 1, f"header is missing {', '.join(missing)}")); continue
            for n, r in enumerate(reader, start=2):
                r = {k: (r.get(k) or "").strip() for k in COLS}
                val = number(r["value"])
                why = ("no entity" if not r["entity"] else "no metric" if not r["metric"] else
                       "value is not a number" if val is None else "no source" if not r["source"] else "")
                if why: rejected.append((name, n, why)); continue
                r["value"] = val
                r["study"] = slug
                rows.append(r)
    return studies, rows, rejected

def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    repo = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
    content = opt("--content", os.path.join(repo, "content"))
    out = opt("--out", os.path.join(repo, "site", "data-library", "index.html"))
    demo = "--demo" in a
    studies, rows, rejected = ([], [], []) if demo else collect(content)
    if not studies:
        demo = True
        studies, rows, rejected = collect(os.path.join(HERE, "demo"))
    payload = {"generated": datetime.date.today().isoformat(), "demo": demo, "studies": studies, "rows": rows}
    blob = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    page = open(TEMPLATE, encoding="utf-8").read()
    page = re.sub(r'(<script id="vl-data" type="application/json">).*?(</script>)',
                  lambda m: m.group(1) + blob + m.group(2), page, count=1, flags=re.S)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
                 '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
                 + page + "\n</html>\n")
    frag = opt("--fragment")
    if frag:
        with open(frag, "w", encoding="utf-8") as fh: fh.write(page)
    print(f"\n  {'DEMO DATA - ' if demo else ''}{len(studies)} studies, {len(rows)} rows in, {len(rejected)} rejected")
    for name, n, why in rejected: print(f"    x  {name} line {n}: {why}")
    print(f"  wrote {out}" + (f" and {frag}" if frag else "") + "\n")

if __name__ == "__main__":
    main()

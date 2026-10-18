---
name: yt-repurpose
description: >-
  Turn one finance newsletter or Substack post into a full content pack - a
  sourced claims check, a YouTube script, title and thumbnail, three Shorts,
  the description, a data page for vatayanlabs.com, and a LinkedIn/Instagram
  carousel. Use for "repurpose this post", "turn my newsletter into a video",
  "make a video from this issue", a pasted Substack link or draft, or any
  request to take written research onto YouTube.
---

# yt-repurpose

One piece of research, seven outputs, and the numbers checked before any of them are said out
loud. A newsletter is written to be read slowly and a reader can check your footnote. A viewer can't,
so the order here does not change: **gate first, then the spine, then everything else.**

```bash
python3 claims.py post.md            # the gate: claims, securities, red flags, shape
python3 claims.py post.md --json
```

## Before you write

1. Read `.claude/youtube/voice.md` at the repo root (fall back to `~/.claude/youtube/voice.md`). If
   it does not exist, build it from three of the user's own newsletter intros or videos and write it
   there. The blank template is `.claude/youtube/voice.template.md`.
2. The voice file records **regulatory status** and **language**. If either is missing, ask once and
   write the answer into the file so the next run does not ask again:
   - Is the user a SEBI-registered Research Analyst or Investment Adviser? If not, every output is
     **education, not advice**: frameworks, how to read the numbers, what to watch. No buy, sell or
     hold calls, no target prices, no return promises. SEBI's rules for finfluencers have tightened
     since 2024 (including limits on using recent market prices in "educational" content), so tell
     the user to check the current circulars when a piece leans on live prices. This skill flags; it
     does not clear anything.
   - English, Hinglish (Roman script) or Hindi? `hookscore.py` only reads English and Roman-script
     Hinglish. For Hindi, score a Roman-script draft of the hook and write the final in Devanagari.
3. Never invent a number, a source or a date. Every figure in every output traces back to a line in
   the post, or to a source the user gives you during the gate.

## 1. The gate

Get the post as a file (save a pasted draft or a fetched Substack page to `content/<slug>/post.md`)
and run `claims.py`. Show the user the CLAIMS, SECURITIES, RED FLAGS and DISCLAIMER blocks as they
come out.

If the gate says **STOP**, do not start writing. For each:
- `x` UNSOURCED: ask where the number came from. If they cannot say, the line is cut or rewritten
  without the figure. `para` lines are acceptable, but put the source on screen next to the number.
- Reads as a recommendation: rewrite it as analysis. "You should buy HDFCBANK below 1,500" becomes
  "here is what would have to be true for the current price to look cheap". Show the before and after.
- Red flags: cut them. "Multibagger" and "guaranteed" have no educational version.

Re-run until the gate says GO, and save the final output to `00-gate.txt`.

## 2. The spine

A newsletter can carry four ideas, but a video carries one. Before the script, write one sentence:
**the question this video answers**, in the words a viewer would type into search. Every section of
the post either serves that question or stays in the newsletter. Say what you cut and why.

Use the SHAPE block: a post over about 14 spoken minutes is two videos, not one long one.

## 3. The outputs

Write each one to `content/<yyyy-mm-dd>-<slug>/`:

| file | what | method |
| --- | --- | --- |
| `01-script.md` | the spoken script | `/yt-script`: five hooks, `../yt-script/hookscore.py`, the top two shown with scores, the beats with `[ON SCREEN: ...]` |
| `02-package.md` | title and thumbnail | `/yt-package`: ten titles through `../yt-package/title.py`, the top three, the thumbnail brief |
| `03-shorts.md` | three Shorts (also the Instagram Reels) | `/yt-shorts`. Start from the sections SHAPE marked `S`, which are 100-150 words and nearly a Short already |
| `04-description.md` | the YouTube description | `/yt-seo`. First two lines, then the vatayanlabs.com link, the Substack link, chapters, and the disclaimer |
| `05-website.md` + `05-data.csv` | the data page for vatayanlabs.com | below |
| `06-carousel.md` | LinkedIn carousel, reused for Instagram | below |
| `README.md` | the checklist and release order | below |

### Script rules that are specific to finance

- Say numbers the way people hear them. Write "about four lakh crore" in the script and keep the
  exact "₹4.1 lakh crore" on screen. Two numbers in one spoken sentence is one too many.
- Every number that is said gets an `[ON SCREEN: figure, source, as-of date]`.
- Sentences of 20 words or fewer. Read the hook out loud before scoring it.
- The disclaimer is spoken once, briefly, after the hook rather than before it ("this is how I read a
  bank, not a tip"), and it is written in full in the description.

### The vatayanlabs.com page

This page is where the video's data lives, and the reason the description links out. It earns
search traffic and newsletter sign-ups long after the video's first week.

`05-website.md`, framework-neutral markdown with front matter:

```markdown
---
title: <search-shaped title, not the YouTube title>
description: <the one-sentence spine, under 155 characters>
slug: <slug>
date: <yyyy-mm-dd>
tags: [<company or sector>, <metric>, ...]
video: <YouTube URL - leave as TODO until it is live>
newsletter: <Substack URL>
---
```

Then: the spine as an H1, a 3-line summary, the data table (every figure from the gate with its
source and as-of date), one chart described precisely enough to build (type, x, y, series, source
line), "what to watch next quarter", the embedded video, a newsletter sign-up line, and the
disclaimer.

`05-data.csv`: `entity,sector,metric,value,unit,period,source,source_url,as_of`. Only GATE-passed
numbers. One row per figure: `HDFC Bank,Banking,Loan-to-deposit ratio,110,%,FY25,Annual report FY25,
https://...,2025-06-30`. Keep metric names identical across posts ("CASA ratio", never "CASA %" in one
and "CASA ratio" in the next), because that is what lets the data library compare companies.

After writing it, rebuild the data library and say how many rows went in or were rejected:

```bash
python3 build_dashboard.py            # content/*/05-data.csv -> site/data-library/index.html
```

The data library is a local file. Nothing is uploaded; the user decides if and when it goes on the site.

### The carousel

8-10 slides at 1080x1350, so the same file works on LinkedIn and Instagram. Slide 1 is the hook as
a statement of six words or fewer. Then one idea per slide, a number per slide at most, the source
in small type on every slide that has one, and a last slide pointing to the video and the
vatayanlabs.com page. Under it, the LinkedIn post text: a first line that works without "see more",
then 3-5 short lines, then the link in the first comment rather than the post.

### README.md - the release order

A checklist the user ticks, in this order:
1. Website page live (so the description link works on day one)
2. YouTube video, with the description from `04-description.md`
3. The next newsletter issue embeds the video and links the page
4. LinkedIn carousel on day 1, the Instagram carousel on day 2
5. Shorts on days 2, 4 and 6, each pointing to the full video

End the README with the honest line: how many hours the pack costs to produce, and which output to
drop first if the week runs short (the carousel, before the Shorts).

## The gate

Nothing here publishes. This skill writes and the user publishes. Every output ends in a block the
user copies, and the last line of every run is the question: **ship it, or change it?**

# YouTube skills

Twelve project skills for running a finance YouTube channel alongside the newsletter. They load
automatically in any Claude Code session opened in this repo. Type `/yt-` to see them.

Start with `/yt-repurpose` on a newsletter post. It runs the claims gate, then calls on the others.

| command | what it does |
| --- | --- |
| `/yt-repurpose` | **New.** One newsletter post → claims gate, script, title and thumbnail, 3 Shorts, description, vatayanlabs.com data page, carousel, release checklist |
| `/yt-script` | an idea into a script with scored hooks |
| `/yt-package` | title and thumbnail, linted as one pairing |
| `/yt-shorts` | the Shorts inside a long video |
| `/yt-seo` | description, tags, the queries to win |
| `/yt-chapters` | chapters from a transcript, validated |
| `/yt-edit` | an edit decision list from a transcript |
| `/yt-retention` | a Studio retention export, read properly |
| `/yt-viral` | outliers in your niche by own-channel multiple |
| `/yt-comment` | comment triage and replies |
| `/yt-plan` | a week that fits the hours you have |
| `/yt-audit` | the whole channel, ending in one fix |

Your voice file goes in `.claude/youtube/voice.md` (template: `.claude/youtube/voice.template.md`).
It records who you talk to, how you sound, your SEBI registration status and the language you
publish in. Every skill reads it.

## Where these came from

Eleven of these are from [Jakeschincariol/youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill)
at commit `a2feb21`, under the MIT licence below. Local changes:

- **`yt-script/hookscore.py`**: keyword properties count distinct matches, and repeating a content
  word three or more times costs 25 points. Before this change "you you you lose lose why why…" outscored every real
  hook. ADDRESS ("you") no longer counts as the weakest link, so third-person hooks aren't sunk.
  Non-English-script hooks are marked UNSCORED rather than scored low. The upstream calibration
  note predates these changes.
- **`yt-package/title.py`**: names now count as specific (acronyms like HDFC or SEBI, mid-sentence
  capitals, months). In Title Case titles a possible name is flagged as a check instead of a fail.
  The thumbnail word limit is 3, matching the skill text (the code allowed 4).
- **`yt-retention/retention.py`**: refuses percentage-axis exports without `--duration` instead of
  measuring the "hook" over the first 10% of the video. Drops inside the hook window are no longer
  listed as cliffs. Argument parsing no longer mistakes a `--duration` value for the file.
- **All skills**: the voice file is read from `.claude/youtube/voice.md` in the repo first, because
  `~/.claude` does not survive a cloud session.

`yt-repurpose` and `claims.py` are new and not from upstream.

## Upstream licence

MIT License

Copyright (c) 2026 Jake Schincariol

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
